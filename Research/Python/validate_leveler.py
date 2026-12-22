"""S Leveler and De-Whistle on real voices: do they do what they promise, and what do they cost?

Material: PTDB-TUG as recorded, automatic phone labels (zd/ptdb.py), 25 sentences per voice; by
default the 6 test speakers, never used to train the detector or to design these two stages.
Every setting is the same for all the voices.

  evenness   level of each /s z sh/ above 2 kHz against the vowels within 1.5 s of it (a 3 s window,
             the short-term window of EBU R128): spread inside a voice (10th to 90th percentile),
             and how different the medians of the voices are
  whistles   narrow peak between 2.5 and 12 kHz above the spectrum smoothed over 2/3 octave, on
             sibilants longer than 54 ms; "whistling" = 3 dB more than plain noise of the same
             length reaches in 99 % of the cases
  cost       change above 2 kHz of the other sounds
  singing    VocalSet, vowels only (scales, arpeggios, long tones; by default the 6 test singers):
             every change is a false alarm

    .venv\\Scripts\\python.exe Research\\Python\\validate_leveler.py [--train]

Report (test speakers only): Research/Reports/leveler_whistle.md
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import singing_rows as SG  # noqa: E402
from zd import corpus as C, lexicon as LX, ptdb as R  # noqa: E402
from zd.audio import read_wav  # noqa: E402
from zd.render import ROOT, render  # noqa: E402

FS = 48000.0
HP = signal.butter(4, 2000.0, "high", fs=FS, output="sos")
SIB = {"S", "Z", "SH"}
OTHERS = [("/t/", {"T"}), ("/k p/", {"K", "P"}), ("/f th/", {"F", "TH"}), ("/ch j/", {"CH", "JH"}), ("vocali", LX.VOWELS)]
BASE = {"mode": 0, "performance": 2}
TEST_SINGERS = ["female7", "female8", "female9", "male9", "male10", "male11"]
SETTINGS = {
    "originale": None,
    "soglia (predefinito)": {},
    "S Leveler": {"leveler": 1},
    "De-Whistle": {"whistle": 1},
    "S Leveler + De-Whistle": {"leveler": 1, "whistle": 1},
    "soglia, 10 ms": {"lookahead": 4},
    "S Leveler + De-Whistle, 10 ms": {"leveler": 1, "whistle": 1, "lookahead": 4},
    "S Leveler + De-Whistle, Zero Latency": {"leveler": 1, "whistle": 1, "performance": 0},
    "S Leveler + De-Whistle, High Quality 10 ms": {"leveler": 1, "whistle": 1, "performance": 3, "mode": 5, "lookahead": 4},
    "S Leveler, Evenness 50 %": {"leveler": 1, "levelerEvenness": 50},
    "S Leveler, Listen Ahead": {"leveler": 1, "levelerLookahead": 1},
    "S Leveler + De-Whistle, Listen Ahead": {"leveler": 1, "whistle": 1, "levelerLookahead": 1},
}


def noise_limit():
    """99th percentile of prominence() on noise with a smooth spectrum, by length."""
    rng = np.random.default_rng(0)
    sos = signal.butter(1, [4000, 9000], "band", fs=FS, output="sos")
    n = (2000, 2400, 3600, 5000, 8000)
    return n, [np.percentile([prominence(signal.sosfilt(sos, rng.normal(size=k + 2000))[2000:]) for _ in range(300)], 99) for k in n]


def prominence(x):
    f, p = signal.welch(x, FS, nperseg=1024, noverlap=768)
    q = 10 * np.log10(p + 1e-16)
    idx = np.flatnonzero((f >= 2500) & (f <= 12000))
    around = [np.median(q[(f >= f[k] * 2 ** (-1 / 3)) & (f <= f[k] * 2 ** (1 / 3))]) for k in idx]
    return float((q[idx] - around).max())


def voice(args):
    spk, count, settings = args
    st = R.stream(spk, R.pick_sentences(spk, count, seed=12))
    x = st.audio
    vowel = st.labels == C.VOWEL
    power, frames = np.cumsum(np.append(0, np.where(vowel, x * x, 0))), np.cumsum(np.append(0, vowel))
    sib, other = [], []
    for u, tag, w, i, j in st.phones:
        if u in SIB and j - i > 1900:
            a, b = max(0, i - 72000), min(x.size, j + 72000)
            if frames[b] - frames[a] > 7200:
                sib.append((i, j, 10 * np.log10((power[b] - power[a]) / (frames[b] - frames[a]))))
        elif not tag and j - i > 480:
            for k, (_, units) in enumerate(OTHERS):
                if u in units:
                    other.append((i, j, k))
    out = {}
    hx = np.cumsum(np.append(0, signal.sosfilt(HP, x) ** 2))
    for name, s in settings.items():
        y = x if s is None else render(x, FS, {**BASE, **s}, telemetry=False).output[0]
        hy = np.cumsum(np.append(0, signal.sosfilt(HP, y) ** 2))
        level = [10 * np.log10((hy[j] - hy[i]) / (j - i) + 1e-14) - v for i, j, v in sib]
        cost = [[10 * np.log10((hy[j] - hy[i] + 1e-12) / (hx[j] - hx[i] + 1e-12)) for i, j, k in other if k == n] for n in range(len(OTHERS))]
        whistle = [prominence(y[i + 300: j - 300]) if j - i > 2600 else np.nan for i, j, _ in sib]
        out[name] = (np.array(level), [np.array(c) for c in cost], np.array(whistle))
    return spk, np.array([j - i for i, j, _ in sib]), out


def singer(args):
    """Change above 2 kHz (dB) of every audible 10 ms of singing without consonants, per setting."""
    name, count, settings = args
    audio, rate = [], None
    for p in SG.files(name, count):
        fs, x = read_wav(p)
        x = x if x.ndim == 1 else x[0]
        rate = rate or fs
        if fs == rate:
            audio.append(x[: int(15 * fs)] / (np.max(np.abs(x)) + 1e-9) * 0.5)
    x = np.concatenate(audio)
    hp = signal.butter(4, 2000.0, "high", fs=rate, output="sos")
    n = int(0.010 * rate)
    frames = lambda v: np.mean(signal.sosfilt(hp, v)[: v.size // n * n].reshape(-1, n) ** 2, 1)
    ref = frames(x)
    heard = ref > 1e-7  # -70 dBFS
    return {k: 10 * np.log10((frames(render(x, rate, {**BASE, **s}, telemetry=False).output[0])[heard] + 1e-14) / (ref[heard] + 1e-14))
            for k, s in settings.items() if s is not None}


def spread(v):
    return np.percentile(v, 90) - np.percentile(v, 10)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", action="store_true", help="the 14 training voices (design), no report")
    ap.add_argument("--count", type=int, default=25)
    ap.add_argument("--only", nargs="*", help="subset of the settings")
    ap.add_argument("--set", action="append", default=[], help="name:id=value,... adds a setting")
    a = ap.parse_args()
    t0 = time.time()
    settings = {k: v for k, v in SETTINGS.items() if not a.only or k in a.only or k == "originale"}
    for s in a.set:
        name, rest = s.split(":")
        settings[name] = {k: float(v) for k, v in (q.split("=") for q in rest.split(","))}
    speakers = R.TRAIN_SPEAKERS if a.train else R.TEST_SPEAKERS
    with ProcessPoolExecutor(6) as pool:
        limit = pool.submit(noise_limit)
        sung = [pool.submit(singer, (s, 5, settings)) for s in ([s for s in SG.SINGERS if s not in TEST_SINGERS] if a.train else TEST_SINGERS)]
        res = list(pool.map(voice, [(s, a.count, settings) for s in speakers]))
        lx, ly = limit.result()
        sung = [f.result() for f in sung]
    n = sum(len(r[1]) for r in res)
    head = ["| Impostazione | Dentro una voce (10°–90°) | Tra voci: mediane | Livello mediano | Variazione media delle S | " + " | ".join(k for k, _ in OTHERS) + " |", "|---" * (5 + len(OTHERS)) + "|"]
    L = [f"# S Leveler e De-Whistle su voci reali\n",
         f"{'Voci di addestramento' if a.train else '6 parlanti di prova'} ({', '.join(speakers)}), {a.count} frasi ciascuno, come registrate; {n} sibilanti /s z sh/. "
         "Stesse impostazioni per tutte le voci: dove non è scritto altro, Natural Vocal, Balanced, lookahead 5 ms, S Level −12 dB, Evenness 100 %, "
         "Lift 3 dB. Livelli sopra 2 kHz, rispetto alle vocali entro 1,5 s da ogni sibilante. *Soglia* = i due stadi spenti, cioè il de-esser a soglia di questa versione "
         "([no_regression.md](no_regression.md)).\n",
         "## Livello delle sibilanti e costo sugli altri suoni (dB)\n"] + head
    for name in settings:
        lev = [r[2][name][0] for r in res]
        med = np.array([np.median(v) for v in lev])
        change = np.concatenate([r[2][name][0] - r[2]["originale"][0] for r in res]).mean()
        cost = [np.concatenate([r[2][name][1][k] for r in res]).mean() for k in range(len(OTHERS))]
        L.append(f"| {name} | {np.mean([spread(v) for v in lev]):.1f} | da {med.min():.1f} a {med.max():.1f} (dev. std {med.std():.1f}) | {np.median(med):.1f} | {change:+.1f} | "
                 + " | ".join(f"{c:+.2f}" for c in cost) + " |")
    L += ["", "## Fischi\n", "Sibilanti più lunghe di 54 ms. *Sporgenza*: picco stretto sopra lo spettro circostante, mediana sulle sibilanti che fischiano nell'originale.\n",
          "| Impostazione | Sibilanti che fischiano | Sporgenza (dB) | Sibilanti senza fischio peggiorate di oltre 1 dB |", "|---|---|---|---|"]
    length = np.concatenate([r[1] for r in res])
    ref = np.concatenate([r[2]["originale"][2] for r in res])
    ok = np.isfinite(ref)
    lim = np.interp(length - 600, lx, ly) + 3.0
    wh = ok & (ref > lim)
    for name in settings:
        p = np.concatenate([r[2][name][2] for r in res])
        L.append(f"| {name} | {100 * np.mean(p[ok] > lim[ok]):.0f} % | {np.median(p[wh]):.1f} | {100 * np.mean(p[ok & ~wh] > ref[ok & ~wh] + 1):.0f} % |")
    L.append(f"\n{ok.sum()} sibilanti lunghe; il rumore semplice della stessa durata arriva a {min(ly):.1f}–{max(ly):.1f} dB nel 99 % dei casi, e la sua sporgenza "
             "tipica non è zero: il traguardo non è 0 dB ma l'ordine di grandezza del rumore.")
    L += ["", "## Canto senza consonanti\n", f"{len(sung)} cantanti ({'di addestramento' if a.train else 'di prova'}), VocalSet: scale, arpeggi e note lunghe su vocali. "
          f"Ogni intervento è un falso allarme. {sum(len(next(iter(s.values()))) for s in sung) / 100:.0f} s di suono udibile sopra 2 kHz, a finestre di 10 ms.\n",
          "| Impostazione | Variazione media (dB) | Tempo con più di 1 dB in meno | Tempo con più di 1 dB in più | Estremi, 0,1 % del tempo (dB) |", "|---|---|---|---|---|"]
    for name in settings:
        if settings[name] is not None:
            d = np.concatenate([s[name] for s in sung])
            L.append(f"| {name} | {d.mean():+.3f} | {100 * np.mean(d < -1):.2f} % | {100 * np.mean(d > 1):.2f} % | {np.percentile(d, 0.1):+.1f} … {np.percentile(d, 99.9):+.1f} |")
    if not a.train and not a.only and not a.set:
        (ROOT / "Research" / "Reports" / "leveler_whistle.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[3:]))
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
