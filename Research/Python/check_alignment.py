"""How good are the automatic phone labels of PTDB-TUG? Three checks that do not trust the aligner.

  1. Laryngograph. The larynx signal is recorded beside the microphone and the aligner never sees
     it. Vowels must be voiced, /s sh f th/ and pauses must not, and voicing must start where a
     voiceless fricative ends. Two readings: the decision shipped with the dataset (REF files, 10 ms
     step; prudent, it misses part of the voiced frames) and the larynx signal itself (periodic and
     clearly above its own noise; 5 ms step).
  2. Stability. Two aligners trained on disjoint halves of the sentences must place the same
     boundary at the same time (needs align_ptdb.py train/align with --half 0 and --half 1).
  3. Eyes. Contact sheets of random sibilants, stop releases and weak fricatives with their
     labelled limits: Research/Generated/ptdb_align/sheet_*.png.

    .venv\\Scripts\\python.exe Research\\Python\\check_alignment.py [--sheets]

Report: Research/Reports/alignment_check.md
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from align_ptdb import OUT, SPEAKERS, mic_path  # noqa: E402
from zd import lexicon as LX  # noqa: E402
from zd.audio import read_wav  # noqa: E402

REPORT = LX.ROOT / "Research" / "Reports" / "alignment_check.md"
# Result of looking at two sheets of 48 random sibilants (seeds 11 and 2026); update it when the
# labels change.
REVIEW = ("96 sibilanti a caso, due fogli da 48, spettrogrammi da 0 a 16 kHz con i limiti sovrapposti (esame visivo, non d'ascolto): il "
          "suono indicato è al posto giusto in 95 casi, uno è incerto. I limiti cadono sul rumore in 87; negli altri 9, quasi tutti /z/ "
          "deboli o affricate deboli, l'inizio è troppo presto di 20-60 ms. Quegli istanti sono esclusi dagli esempi e dalle misure "
          "del rilevatore (`zd/ptdb.py`).")
INSIDE_S = 0.015            # frames this far from the limits of a segment are judged
GROUPS = {
    "vocali": LX.VOWELS, "sonoranti (l r m n w y)": LX.SONORANTS, "/s sh ch/": {"S", "SH", "CH"}, "/z zh jh/": {"Z", "ZH", "JH"},
    "/f th/": {"F", "TH"}, "/v dh/": {"V", "DH"}, "/h/": {"HH"}, "chiusura sorda": {"cl"}, "rilascio /p t k/": {"P", "T", "K"},
    "pausa, silenzio": {"SIL"}, "pausa, respiro o rumore di bocca": {"BR"},
}


def labels(spk, suffix=""):
    return json.loads((OUT / f"labels{suffix}_{spk}.json").read_text(encoding="utf-8"))


def voicing(spk, sentence):
    """Voicing decision of the dataset (REF file): one row every 10 ms, 32 ms windows."""
    p = mic_path(spk, sentence, "ref").with_suffix(".f0")
    v = np.loadtxt(p, usecols=1, ndmin=1) > 0.5
    return v, 0.016 + 0.010 * np.arange(v.size)


def larynx(spk, sentence):
    """Larynx signal: (periodicity 0..1 and its times, 5 ms level in dB and its times)."""
    fs, x = read_wav(mic_path(spk, sentence, "lar"))
    x = signal.sosfiltfilt(signal.butter(4, [70.0, 1000.0], "band", fs=fs, output="sos"), x)[::6]
    f = fs / 6
    W, H, L0, L1, N = int(0.025 * f), int(0.005 * f), int(f / 450), int(f / 70), 512
    n = 1 + (x.size - W - L1) // H
    seg = x[np.arange(W + L1)[None] + H * np.arange(n)[:, None]]
    r = np.fft.irfft(np.conj(np.fft.rfft(seg[:, :W], N)) * np.fft.rfft(seg, N), N)[:, L0: L1 + 1]
    c = np.cumsum(np.concatenate([np.zeros((n, 1)), seg ** 2], 1), 1)
    e = c[:, L0 + W: L1 + W + 1] - c[:, L0: L1 + 1]
    per = (r / np.sqrt(c[:, W, None] * e + 1e-20)).max(1)
    w = int(0.010 * f)      # at least one glottal cycle above 100 Hz
    lev = 10 * np.log10(np.convolve(x * x, np.ones(w) / w, "same")[::4] + 1e-14)
    return per, 0.5 * (W + L1) / f + H / f * np.arange(n), lev, np.arange(lev.size) * 4 / f


def speaker_check(spk):
    lab = labels(spk)
    names = [s for s in lab][:: max(1, len(lab) // 40)]
    counts = {g: [0, 0, 0, 0] for g in GROUPS}
    onset, offset = [], []
    larynges = {s: larynx(spk, s) for s in names}
    quiet = np.median(np.concatenate([q[2][: 300] for q in larynges.values()]))        # start of the files
    loud = np.percentile(np.concatenate([q[2] for q in larynges.values()]), 90)
    limit = quiet + 0.4 * (loud - quiet)
    for sentence in names:
        v, tv = voicing(spk, sentence)
        per, tp, lev, tl = larynges[sentence]
        on = (per > 0.5) & (np.interp(tp, tl, lev) > limit)
        ph = lab[sentence]["phones"]
        for i, (u, tag, w, a, b) in enumerate(ph):
            ref = v[(tv > a + INSIDE_S) & (tv < b - INSIDE_S)]
            own = on[(tp > a + INSIDE_S) & (tp < b - INSIDE_S)]
            for g, members in GROUPS.items():
                if u in members:
                    counts[g] = [x + y for x, y in zip(counts[g], (int(ref.sum()), ref.size, int(own.sum()), own.size))]
            # larynx level crossing its threshold, at the limits between a voiceless fricative and a vowel
            if u in {"S", "SH", "F", "TH"} and b - a > 0.05:
                mid = 0.5 * (a + b)
                if i + 1 < len(ph) and ph[i + 1][0] in LX.VOWELS and ph[i + 1][4] - ph[i + 1][3] > 0.05:
                    k = np.flatnonzero((tl > mid) & (tl < ph[i + 1][4]) & (lev > limit))
                    if k.size:
                        onset.append(tl[k[0]] - b)
                if i > 0 and ph[i - 1][0] in LX.VOWELS and ph[i - 1][4] - ph[i - 1][3] > 0.05:
                    k = np.flatnonzero((tl < mid) & (tl > ph[i - 1][3]) & (lev > limit))
                    if k.size:
                        offset.append(tl[k[-1]] - a)
    return counts, onset, offset


def stability(spk):
    a, b = labels(spk, "_half0"), labels(spk, "_half1")
    d = {"start": [], "end": []}
    same = total = 0
    for s in a:
        pa = [p for p in a[s]["phones"] if p[0] in LX.SIBILANTS]
        pb = [p for p in b.get(s, {"phones": []})["phones"] if p[0] in LX.SIBILANTS]
        total += 1
        if len(pa) != len(pb):
            continue
        same += 1
        d["start"] += [x[3] - y[3] for x, y in zip(pa, pb)]
        d["end"] += [x[4] - y[4] for x, y in zip(pa, pb)]
    return d, same, total


def sheet(name, units, seed, columns=8, rows=6, context=0.12):
    """Random examples: spectrogram 0-16 kHz with the labelled limits (white) and phone names."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rng = np.random.default_rng(seed)
    pool = [(spk, s, i) for spk in SPEAKERS for s, lab in labels(spk).items() for i, p in enumerate(lab["phones"]) if p[0] in units]
    pick = [pool[k] for k in rng.choice(len(pool), columns * rows, replace=False)]
    fig, ax = plt.subplots(rows, columns, figsize=(2.5 * columns, 2.1 * rows))
    for n, (a, (spk, s, i)) in enumerate(zip(ax.ravel(), pick)):
        ph = labels(spk)[s]["phones"]
        u, tag, w, t0, t1 = ph[i]
        fs, x = read_wav(mic_path(spk, s))
        i0, i1 = max(0, int((t0 - context) * fs)), min(x.size, int((t1 + context) * fs))
        f, t, S = signal.spectrogram(x[i0:i1], fs, nperseg=384, noverlap=336)
        S = 10 * np.log10(S + 1e-14)
        a.pcolormesh(t + i0 / fs, f / 1000, S, shading="auto", cmap="magma", vmin=S.max() - 65, vmax=S.max() - 5)
        a.set_ylim(0, 16)
        for q in ph:
            if q[4] > i0 / fs and q[3] < i1 / fs:
                a.axvline(q[3], color="white" if q is not ph[i] else "cyan", lw=0.7)
                a.text(max(q[3], i0 / fs) + 0.002, 14.6, q[0], color="cyan" if q is ph[i] else "white", fontsize=7)
        a.axvline(t1, color="cyan", lw=0.9)
        a.set_xlim(i0 / fs, i1 / fs)
        a.set_xticks([])
        a.set_yticks([])
        a.set_title(f"{n + 1}. {u} '{w}' {spk} {s} {1000 * (t1 - t0):.0f}ms", fontsize=7)
    fig.tight_layout(pad=0.4)
    fig.savefig(OUT / f"sheet_{name}.png", dpi=75)
    plt.close(fig)


def quantiles(x):
    x = 1000 * np.asarray(x)
    return f"{np.median(x):+.0f} ms", f"{np.percentile(x, 25):+.0f} … {np.percentile(x, 75):+.0f} ms", f"{100 * np.mean(np.abs(x - np.median(x)) <= 20):.0f} %"


def main():
    if "--sheets" in sys.argv:
        with ProcessPoolExecutor(3) as pool:
            jobs = [pool.submit(sheet, n, u, 11) for n, u in (("sibilanti", {"S", "Z", "SH", "ZH", "CH", "JH"}), ("rilasci", {"T", "K", "P"}),
                                                               ("fricative", {"F", "TH", "V", "HH"}))]
            [j.result() for j in jobs]
        return
    with ProcessPoolExecutor(5) as pool:
        res = list(pool.map(speaker_check, SPEAKERS))
        half = (OUT / "labels_half0_F01.json").exists() and (OUT / "labels_half1_M10.json").exists()
        stab = list(pool.map(stability, SPEAKERS)) if half else []
    lab = {s: labels(s) for s in SPEAKERS}
    phones = [p for s in lab.values() for u in s.values() for p in u["phones"]]
    L = ["# Controllo delle etichette di fono (PTDB-TUG, allineamento forzato)\n",
         f"{sum(len(s) for s in lab.values())} frasi, 20 parlanti, {sum(p[0] not in ('SIL', 'BR') for p in phones)} segmenti di fono, "
         f"{sum(p[0] in LX.SIBILANTS for p in phones)} sibilanti. Etichette automatiche (`align_ptdb.py`), non riviste a mano.\n",
         "## 1. Laringografo (mai usato dall'allineatore)\n",
         f"Quota di istanti sonori a più di {1000 * INSIDE_S:.0f} ms dai limiti di ogni segmento, su circa 40 frasi per parlante. "
         "Due letture: la decisione distribuita con il dataset (prudente) e il segnale del laringografo stesso.\n",
         "| Classe | Istanti | Sonori (dataset) | Sonori (segnale) |", "|---|---|---|---|"]
    for g in GROUPS:
        a, b, c, d = (sum(r[0][g][k] for r in res) for k in range(4))
        L.append(f"| {g} | {d} | {100 * a / max(b, 1):.1f} % | {100 * c / max(d, 1):.1f} % |")
    on, off = np.concatenate([r[1] for r in res]), np.concatenate([r[2] for r in res])
    L += ["", "Distanza tra il punto in cui il segnale del laringografo passa la soglia e il limite etichettato, fricativa sorda "
          "accanto a vocale:\n",
          "| Limite | Casi | Mediana | Metà centrale | Entro 20 ms dalla mediana |", "|---|---|---|---|---|",
          "| fine fricativa, la voce riparte | {} | {} | {} | {} |".format(on.size, *quantiles(on)),
          "| inizio fricativa, la voce si ferma | {} | {} | {} | {} |".format(off.size, *quantiles(off)), ""]
    if stab:
        st = np.concatenate([r[0]["start"] for r in stab])
        en = np.concatenate([r[0]["end"] for r in stab])
        L += ["## 2. Stabilità (due allineatori addestrati su metà diverse delle frasi)\n",
              f"Stesso numero di sibilanti in {sum(r[1] for r in stab)}/{sum(r[2] for r in stab)} frasi.\n",
              "| Limite della sibilante | Casi | Differenza mediana assoluta | Entro 10 ms | Entro 20 ms |", "|---|---|---|---|---|"]
        for n, x in (("inizio", st), ("fine", en)):
            x = 1000 * np.abs(x)
            L.append(f"| {n} | {x.size} | {np.median(x):.0f} ms | {100 * np.mean(x <= 10.1):.1f} % | {100 * np.mean(x <= 20.1):.1f} % |")
        L.append("")
    L += ["## 3. A occhio\n", REVIEW, ""]
    dur = {g: 1000 * np.array([p[4] - p[3] for p in phones if p[0] in m]) for g, m in GROUPS.items()}
    L += ["## Durate\n", "| Classe | Segmenti | Mediana | 5° – 95° percentile |", "|---|---|---|---|"]
    L += [f"| {g} | {d.size} | {np.median(d):.0f} ms | {np.percentile(d, 5):.0f} – {np.percentile(d, 95):.0f} ms |" for g, d in dur.items() if d.size]
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
