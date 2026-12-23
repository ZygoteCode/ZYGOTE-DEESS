"""Where the vowels lose brightness: energy above 3 kHz taken from vowels and sonorants, by distance from the nearest sibilant.

    ZYGOTE_RENDER=... .venv/Scripts/python.exe Research/Python/neural_vowels.py
"""
from __future__ import annotations

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy import signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchmark_rivals as B  # noqa: E402
from zd import corpus as C  # noqa: E402
from zd.render import render  # noqa: E402

CASES = {"Classic": {"engine": 0, "threshold": -8.46}, "Neural": {"engine": 1, "threshold": -4.75}}
ZONES = [("last 3 ms before a sibilant", -3, 0), ("3-10 ms before", -10, -3), ("10-30 ms before", -30, -10), ("first 3 ms after", 0, 3), ("3-10 ms after", 3, 10), ("10-30 ms after", 10, 30)]


def job(args):
    spk, count, name, sets = args
    x, phones, labels = B.material((spk,), count)
    y = render(x, B.FS, sets, telemetry=False).output[0]
    ex, ey = signal.sosfilt(B.HP3K, x) ** 2, signal.sosfilt(B.HP3K, y) ** 2
    vow = labels == C.VOWEL
    zone = np.zeros(x.size, int)
    for u, t, s, i, j in phones:
        if u in ("S", "Z", "SH", "ZH", "CH", "JH"):
            for k, (_, a, b) in enumerate(ZONES):
                p = i if b <= 0 else j
                zone[max(0, p + a * 48): p + b * 48] = k + 1
    out = [(ex[vow & (zone == k)].sum(), ey[vow & (zone == k)].sum(), (vow & (zone == k)).sum()) for k in range(len(ZONES) + 1)]
    return name, np.array(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=12)
    ap.add_argument("--set", nargs="*", default=[])
    a = ap.parse_args()
    extra = {k: float(v) for k, v in (s.split("=") for s in a.set)}
    with ProcessPoolExecutor(5) as pool:
        res = list(pool.map(job, [(s, a.count, n, dict(c, **(extra if n == "Neural" else {}))) for n, c in CASES.items() for s in ("F05", "M05", "F08", "M08")]))
    for name in CASES:
        t = sum(r for n, r in res if n == name)
        whole = t[:, 0].sum()
        print(f"{name}: {10 * np.log10(t[:, 1].sum() / whole):+.3f} dB in all")
        for k, z in enumerate(["far from any"] + [q[0] for q in ZONES]):
            print(f"   {z:28s} holds {100 * t[k, 0] / whole:5.1f} % of the energy; loses {10 * np.log10(t[k, 1] / t[k, 0]):+.3f} dB; makes {100 * (t[k, 0] - t[k, 1]) / (whole - t[:, 1].sum()):3.0f} % of the loss")


if __name__ == "__main__":
    main()
