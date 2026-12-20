"""Processing benchmark at equal work (docs/validation/benchmark_strategy.md, sections 2 and 4).

Every processor is calibrated (threshold bisection) to the SAME mean sibilant reduction on
category A, then measured on the three categories of the spec (12.7):
  A  simple sibilants (ordinary voices)
  B  problematic sibilants (harsh, bright, compressed, saturated)
  C  high-frequency consonants that must NOT be attenuated (sentences with /f v th dh h t k p/,
     no sibilants)
Processors: ZYDA (Natural Vocal, Intelligent Hybrid, guard-off ablation) through the production
engine, and three classic reference de-essers implemented here (split-band and wide-band
compressor with a high-passed sidechain, and a level-independent high-band / full-band ratio
detector in the dbx 902 tradition). Plus the lookahead study (onset capture, burst preservation).

    .venv\\Scripts\\python.exe Research\\Python\\benchmark_processing.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import corpus as C  # noqa: E402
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


def zyda(settings):
    def run(x, thr):
        return render(x, FS, dict(settings, threshold=thr), telemetry=False).output[0]
    return run


def classic_runner(kind):
    return lambda x, thr: classic(x, thr, kind)


def calibrate(run, x, labels, lo, hi):
    best = None
    for _ in range(10):
        mid = 0.5 * (lo + hi)
        m = changes(x, run(x, mid), labels)
        if best is None or abs(-m["sib"] - TARGET) < abs(-best[1]["sib"] - TARGET):
            best = (mid, m)
        if -m["sib"] < TARGET:
            hi = mid
        else:
            lo = mid
    return best[0]


def main():
    A = make_corpus("A", 10, 70000)
    B = make_corpus("B", 10, 71000)
    Cc = make_corpus("C", 8, 72000)
    base = {"performance": 2, "lookahead": 3}
    processors = [
        ("ZYDA Natural Vocal", zyda(dict(base, mode=0, range=12)), (-45.0, 15.0)),
        ("ZYDA Intelligent Hybrid", zyda(dict(base, mode=5, range=12)), (-45.0, 15.0)),
        ("ZYDA Intelligent Hybrid, guardia spenta", zyda(dict(base, mode=5, range=12, intelligibilityGuard=0, consonantProtection=0,
                                                          fricativeProtection=0, transientProtection=0, harmonicPreservation=0,
                                                          vocalBrightness=0, selectivity=0)), (-45.0, 15.0)),
        ("Classico split-band (HP 4,5 kHz, 4:1)", classic_runner("split"), (-80.0, 0.0)),
        ("Classico wide-band (HP 4,5 kHz, 4:1)", classic_runner("wide"), (-80.0, 0.0)),
        ("Rapporto alta/piena (split-band, 4:1)", classic_runner("ratio"), (-40.0, 10.0)),
    ]
    rows = []
    for name, run, (lo, hi) in processors:
        thr = calibrate(run, A[0], A[1], lo, hi)
        res = {k: changes(c[0], run(c[0], thr), c[1]) for k, c in (("A", A), ("B", B), ("C", Cc))}
        rows.append((name, thr, res))
        print(name, thr, res["A"], res["C"])

    L = ["# Benchmark di elaborazione a parità di lavoro\n",
         f"Ogni processore è calibrato (bisezione sulla soglia) a **{TARGET:.0f} dB di riduzione media delle sibilanti sulla categoria A**, "
         "poi misurato sulle tre categorie della specifica. Materiale sintetico ed etichettato (`zd/corpus.py`): A = 10 enunciati di "
         "voci ordinarie (parlato e canto); B = 10 enunciati con sibilanti dure, voce brillante, compressione 6-12 dB, saturazione; "
         "C = 8 enunciati senza sibilanti, ricchi di /f v θ ð h t k p d b g/. Valori in dB di variazione d'energia (negativo = "
         "attenuato); 'vocali HF' = banda sopra 3 kHz delle vocali. ZYDA: modo Balanced, lookahead 5 ms, Range 12 dB. I processori "
         "classici sono implementazioni di riferimento in questo script, non prodotti commerciali.\n",
         "| Processore | Soglia | A sibilanti | A fricative | A occlusive | A vocali HF | B sibilanti | B fricative | B occlusive | B vocali HF | C fricative | C occlusive | C vocali HF |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, thr, r in rows:
        L.append(f"| {name} | {thr:+.1f} | " + " | ".join(f"{r['A'][k]:+.2f}" for k in ("sib", "nonsib", "plosive", "vowel_hf")) + " | "
                 + " | ".join(f"{r['B'][k]:+.2f}" for k in ("sib", "nonsib", "plosive", "vowel_hf")) + " | "
                 + " | ".join(f"{r['C'][k]:+.2f}" for k in ("nonsib", "plosive", "vowel_hf")) + " |")
    L.append("")

    # Lookahead study: onset capture and burst preservation, ZYDA Intelligent Hybrid at a fixed threshold.
    L.append("## Lookahead: cattura dell'onset\n")
    L.append("ZYDA Intelligent Hybrid, soglia fissa (quella della calibrazione sopra), modo Balanced o High Quality. *Onset* = riduzione "
             "nei primi 10 ms di ogni sibilante; *intera* = riduzione sull'intera sibilante; *occlusive* = variazione sui burst e "
             "sulle aspirazioni (categoria A).\n")
    L.append("| Lookahead | Performance | Latenza (campioni) | Onset (dB) | Intera (dB) | Occlusive (dB) |")
    L.append("|---|---|---|---|---|---|")
    thr = rows[1][1]
    x, lab = A
    onset = np.zeros(lab.size, bool)
    starts = np.flatnonzero(np.diff(np.concatenate([[0], (lab == C.SIB).astype(int)])) == 1)
    for s in starts:
        onset[s:s + int(0.010 * FS)] = True
    onset &= lab == C.SIB
    for look, perf in ((0, 0), (1, 1), (2, 1), (3, 2), (4, 2), (6, 3), (7, 3)):
        settings = dict(mode=5, performance=perf, lookahead=look, range=12, threshold=thr)
        r = render(x, FS, settings, telemetry=False)
        y = r.output[0]
        def ch(mask):
            return 10 * np.log10((np.sum(y[mask] ** 2) + 1e-20) / (np.sum(x[mask] ** 2) + 1e-20))
        names = ["Off", "1 ms", "2 ms", "5 ms", "10 ms", "15 ms", "20 ms", "30 ms"]
        perf_names = ["Zero Latency", "Low Latency", "Balanced", "High Quality", "Ultra"]
        L.append(f"| {names[look]} | {perf_names[perf]} | {r.latency} | {ch(onset):+.2f} | {ch(lab == C.SIB):+.2f} | {ch(lab == C.PLOSIVE):+.2f} |")
    out = ROOT / "Research" / "Reports" / "processing_benchmark.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
