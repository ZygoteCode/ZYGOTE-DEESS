"""Processing benchmark at equal work (docs/validation/benchmark_strategy.md, sections 2 and 4).

Every processor is calibrated (threshold bisection) to the SAME mean sibilant reduction on
category A, then measured on the three categories of the spec (12.7):
  A  simple sibilants (ordinary voices)
  B  problematic sibilants (harsh, bright, compressed, saturated)
  C  high-frequency consonants that must NOT be attenuated (sentences with /f v th dh h t k p/,
     no sibilants)
and, with its own calibration to the same work, on R: 6 real voices the detector never saw
(PTDB-TUG test speakers, automatic phone labels, zd/ptdb.py).
Processors: ZYDA (Natural Vocal, Intelligent Hybrid, guard-off ablation) through the production
engine, and three classic reference de-essers implemented here (split-band and wide-band
compressor with a high-passed sidechain, and a level-independent high-band / full-band ratio
detector in the dbx 902 tradition). Plus the lookahead study (onset capture, burst preservation).

    .venv\\Scripts\\python.exe Research\\Python\\benchmark_processing.py
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from functools import lru_cache  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import corpus as C, ptdb as R  # noqa: E402
from zd.render import ROOT, render  # noqa: E402

FS = 48000.0
TARGET = 3.0  # dB of mean sibilant reduction on category A (equal work; 3-6 dB is the range engineers report before lisping)
HP3K = signal.butter(4, 3000.0, "high", fs=FS, output="sos")


def make_corpus(kind, n, seed0):
    audio, labels = [], []
    for k in range(n):
        rng = np.random.default_rng(seed0 + k)
        if kind == "A":
            spk = C.make_speaker(rng, harsh=float(rng.uniform(0.3, 0.6)), brightness=float(rng.uniform(-0.5, 0.5)))
            chain = C.Chain(mic="flat", noise_dbfs=-72.0, level_dbfs=-20.0)
            words = None
        elif kind == "B":
            spk = C.make_speaker(rng, harsh=float(rng.uniform(0.85, 1.0)), brightness=float(rng.uniform(0.3, 1.0)))
            chain = C.Chain(mic=str(rng.choice(["condenser_bright", "flat"])), compress_db=float(rng.choice([6.0, 12.0])),
                            saturation=float(rng.choice([0.0, 0.4])), noise_dbfs=-70.0, level_dbfs=-18.0)
            words = None
        else:
            spk = C.make_speaker(rng, harsh=0.5)
            chain = C.Chain(mic="flat", noise_dbfs=-72.0, level_dbfs=-20.0)
            onsets = ["f", "v", "th", "dh", "h", "t", "k", "p", "d", "b", "g"]
            words = []
            for _ in range(60):
                w = []
                for _ in range(int(rng.integers(1, 3))):
                    w += [str(rng.choice(onsets)), str(rng.choice(list(C.VOWEL_FORMANTS)))]
                    if rng.random() < 0.5:
                        w.append(str(rng.choice(["f", "th", "t", "k", "p"])))
                words.append(w)
        u = C.synthesize(seed0 + k, seconds=5.0, fs=FS, singing=(kind != "C" and rng.random() < 0.3), speaker=spk, chain=chain,
                         word_list=words)
        audio.append(u.audio)
        labels.append(u.labels)
    return np.concatenate(audio), np.concatenate(labels)


def real_voices():
    """5 sentences from each test speaker, vowels at -20 dBFS."""
    st = [R.stream(s, R.pick_sentences(s, 5, seed=9)) for s in R.TEST_SPEAKERS]
    return (np.concatenate([0.1 * c.audio / np.sqrt(np.mean(c.audio[c.labels == C.VOWEL] ** 2)) for c in st]),
            np.concatenate([c.labels for c in st]))


@lru_cache(maxsize=1)
def material(group):
    if group == "R":
        return {"R": real_voices()}
    return {"A": make_corpus("A", 10, 70000), "B": make_corpus("B", 10, 71000), "C": make_corpus("C", 8, 72000)}


# ------------------------------------------------------------------ classic reference de-essers
def classic(x, threshold_db, kind, ratio=4.0, attack=0.001, release=0.06, split_hz=4500.0):
    """kind: 'split' / 'wide' (sidechain = 2nd-order high-pass at split_hz, RMS 5 ms, level re
    full scale) or 'ratio' (sidechain = high-band level minus full-band level, dB; split-band)."""
    hp = signal.butter(2, split_hz, "high", fs=FS, output="sos")
    xh = signal.sosfilt(hp, x)
    a = np.exp(-1 / (0.005 * FS))
    eh = signal.lfilter([1 - a], [1, -a], xh * xh)
    lh = 10 * np.log10(eh + 1e-14)
    if kind == "ratio":
        ef = signal.lfilter([1 - a], [1, -a], x * x)
        level = lh - 10 * np.log10(ef + 1e-14)
    else:
        level = lh
    over = level - threshold_db
    gr = np.maximum(0.0, over) * (1 - 1 / ratio)
    # attack/release on the reduction at a 3 kHz control rate
    step = 16
    g = gr[::step]
    out = np.empty_like(g)
    aa, ar = np.exp(-step / (attack * FS)), np.exp(-step / (release * FS))
    s = 0.0
    for i, v in enumerate(g):
        s = v + (aa if v > s else ar) * (s - v)
        out[i] = s
    grs = np.repeat(out, step)[: x.size]
    gain = 10 ** (-grs / 20)
    if kind == "wide":
        return x * gain
    # Linkwitz-Riley 4th-order crossover (two cascaded 2nd-order Butterworth): low + high sum to an
    # all-pass, so attenuating the high band is a shelf times that all-pass, with no boost or hole.
    lp2 = signal.butter(2, split_hz, "low", fs=FS, output="sos")
    hp2 = signal.butter(2, split_hz, "high", fs=FS, output="sos")
    low = signal.sosfilt(lp2, signal.sosfilt(lp2, x))
    high = signal.sosfilt(hp2, signal.sosfilt(hp2, x))
    return low + gain * high


# ------------------------------------------------------------------ measurement
def changes(x, y, labels):
    def ch(mask, hf=False):
        a, b = (signal.sosfilt(HP3K, x), signal.sosfilt(HP3K, y)) if hf else (x, y)
        ein, eout = np.sum(a[mask] ** 2), np.sum(b[mask] ** 2)
        return 10 * np.log10((eout + 1e-20) / (ein + 1e-20)) if ein > 0 else float("nan")
    return {"sib": ch(labels == C.SIB), "nonsib": ch(labels == C.NONSIB), "plosive": ch(labels == C.PLOSIVE),
            "vowel_hf": ch(labels == C.VOWEL, hf=True)}


BASE = {"performance": 2, "lookahead": 3, "range": 12}
OFF = dict(intelligibilityGuard=0, consonantProtection=0, fricativeProtection=0, transientProtection=0, harmonicPreservation=0,
           vocalBrightness=0, selectivity=0)
PROCESSORS = {   # name: (settings or classic kind, threshold range searched)
    "ZYDA Natural Vocal": (dict(BASE, mode=0), (-45.0, 10.0)),
    "ZYDA Intelligent Hybrid": (dict(BASE, mode=5), (-45.0, 10.0)),
    "ZYDA Intelligent Hybrid, guardia spenta": (dict(BASE, mode=5, **OFF), (-45.0, 10.0)),
    "Classico split-band (HP 4,5 kHz, 4:1)": ("split", (-70.0, -10.0)),
    "Classico wide-band (HP 4,5 kHz, 4:1)": ("wide", (-70.0, -10.0)),
    "Rapporto alta/piena (split-band, 4:1)": ("ratio", (-40.0, 5.0)),
}


def run(name, x, thr):
    kind = PROCESSORS[name][0]
    if isinstance(kind, str):
        return classic(x, thr, kind)
    return render(x, FS, dict(kind, threshold=thr), telemetry=False).output[0]


def equal_work(args):
    """Calibrates one processor on A (or on R) and measures it on A, B, C (or on R)."""
    name, group = args
    m = material(group)
    x, labels = m["R" if group == "R" else "A"]
    lo, hi = PROCESSORS[name][1]
    best = None
    for _ in range(9):
        mid = 0.5 * (lo + hi)
        done = -changes(x, run(name, x, mid), labels)["sib"]
        if best is None or abs(done - TARGET) < abs(best[1] - TARGET):
            best = (mid, done)
        lo, hi = (lo, mid) if done < TARGET else (mid, hi)
    return best[0], {k: changes(c[0], run(name, c[0], best[0]), c[1]) for k, c in m.items()}


LOOK = ["Off", "1 ms", "2 ms", "5 ms", "10 ms", "15 ms", "20 ms", "30 ms"]
PERF = ["Zero Latency", "Low Latency", "Balanced", "High Quality", "Ultra"]


def onset(args):
    """Reduction above 3 kHz (where the sibilant is; below there is still the vowel) in the first
    10 ms of every sibilant, on the whole sibilant, on the bursts."""
    group, look, perf, thr = args
    x, lab = material(group)["R" if group == "R" else "A"]
    first = np.zeros(lab.size, bool)
    for s in np.flatnonzero(np.diff(np.concatenate([[0], (lab == C.SIB).astype(int)])) == 1):
        first[s: s + int(0.010 * FS)] = True
    r = render(x, FS, dict(mode=5, performance=perf, lookahead=look, range=12, threshold=thr), telemetry=False)
    a, b = signal.sosfilt(HP3K, x), signal.sosfilt(HP3K, r.output[0])
    ch = lambda m: 10 * np.log10((np.sum(b[m] ** 2) + 1e-20) / (np.sum(a[m] ** 2) + 1e-20))
    return r.latency, ch(first & (lab == C.SIB)), ch(lab == C.SIB), ch(lab == C.PLOSIVE)


def main():
    t0 = time.time()
    with ProcessPoolExecutor(6) as pool:
        jobs = [(n, g) for g in ("R", "S") for n in PROCESSORS]
        res = dict(zip(jobs, pool.map(equal_work, jobs)))
        study = [(0, 0), (1, 1), (2, 1), (3, 2), (4, 2), (6, 3), (7, 3)]
        looks = {g: list(pool.map(onset, [(g, a, b, res[("ZYDA Intelligent Hybrid", g)][0]) for a, b in study])) for g in ("R", "S")}
    f = lambda v: f"{v:+.2f}"
    L = ["# Benchmark di elaborazione a parità di lavoro\n",
         f"Ogni processore è calibrato (bisezione sulla soglia) a **{TARGET:.0f} dB di riduzione media delle sibilanti**, poi si misura che cosa "
         "succede a tutto il resto. Valori in dB di variazione d'energia (negativo = attenuato); *vocali HF* = banda sopra 3 kHz delle "
         "vocali. ZYDA: Balanced, lookahead 5 ms, Range 12 dB. I processori classici sono implementazioni di riferimento in questo "
         "script, **non prodotti commerciali**.\n",
         "## Voci reali mai viste\n",
         f"PTDB-TUG, 6 parlanti di prova ({', '.join(R.TEST_SPEAKERS)}), 5 frasi ciascuno, etichette di fono automatiche "
         "([controllo](alignment_check.md)); calibrazione e misura sulle stesse voci.\n",
         "| Processore | Soglia | Sibilanti | Fricative /f v th dh h/ | Occlusive | Vocali HF |", "|---|---|---|---|---|---|"]
    for n in PROCESSORS:
        thr, r = res[(n, "R")]
        L.append(f"| {n} | {thr:+.1f} | " + " | ".join(f(r["R"][k]) for k in ("sib", "nonsib", "plosive", "vowel_hf")) + " |")
    L += ["", "## Voci sintetiche\n",
          "Etichette esatte (`zd/corpus.py`), calibrazione sulla categoria A. A = 10 enunciati di voci ordinarie (parlato e canto); B = 10 "
          "enunciati con sibilanti dure, voce brillante, compressione 6-12 dB, saturazione; C = 8 enunciati senza sibilanti, ricchi di "
          "/f v θ ð h t k p d b g/.\n",
          "| Processore | Soglia | A sibilanti | A fricative | A occlusive | A vocali HF | B sibilanti | B fricative | B occlusive | B vocali HF | C fricative | C occlusive | C vocali HF |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n in PROCESSORS:
        thr, r = res[(n, "S")]
        L.append(f"| {n} | {thr:+.1f} | " + " | ".join(f(r[c][k]) for c, ks in (("A", ("sib", "nonsib", "plosive", "vowel_hf")), ("B", ("sib", "nonsib", "plosive", "vowel_hf")),
                                                                                    ("C", ("nonsib", "plosive", "vowel_hf"))) for k in ks) + " |")
    L += ["", "## Lookahead: cattura dell'onset\n",
          "ZYDA Intelligent Hybrid, soglia fissa (quella della calibrazione sopra); variazione sopra 3 kHz. *Onset* = primi 10 ms di ogni sibilante; "
          "*intera* = sull'intera sibilante; *occlusive* = su burst e aspirazioni.\n",
          "| Lookahead | Performance | Latenza (campioni) | Reali: onset | intera | occlusive | Sintetiche A: onset | intera | occlusive |",
          "|---|---|---|---|---|---|---|---|---|"]
    for (a, b), x, y in zip(study, looks["R"], looks["S"]):
        L.append(f"| {LOOK[a]} | {PERF[b]} | {x[0]:.0f} | " + " | ".join(f(v) for v in x[1:] + y[1:]) + " |")
    (ROOT / "Research" / "Reports" / "processing_benchmark.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
