"""How each de-esser moves through the start of a sibilant, at equal work (development voices only).

Change of the energy above 3 kHz, output against input, in 1 ms bins around the labelled start of every
/s z sh/ longer than 40 ms, pooled over all of them; the same around the end. The controls are those that take 3 dB
off the sibilants of the calibration voices (Research/Generated/rivals_test.json).

    .venv\\Scripts\\python.exe Research\\Python\\onset_profile.py [--only NAME ...]     (rivals open no window only
    when the script itself runs on a hidden desktop)
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchmark_rivals as B  # noqa: E402
from zd.render import ROOT  # noqa: E402

PRE, POST = 30, 60
BINS = [(-30, -20), (-20, -10), (-10, -5), (-5, -2), (-2, 0), (0, 2), (2, 4), (4, 6), (6, 8), (8, 10), (10, 15), (15, 20), (20, 30), (30, 40), (40, 60)]


def profile(x, y, phones, fs=48):
    ex, ey = (np.cumsum(np.append(0, signal.sosfilt(B.HP3K, v) ** 2)) for v in (x, y))
    seg = [(i, j) for u, t, s, i, j in phones if u in B.SIB and not t and j - i > 1920 and i > PRE * fs and j + PRE * fs < x.size]
    out = {}
    for name, at in (("start", [i for i, j in seg]), ("end", [j for i, j in seg])):
        at = np.array(at)
        sign = 1 if name == "start" else -1
        row = []
        for a, b in BINS:
            p, q = (at + a * fs, at + b * fs) if sign > 0 else (at - b * fs, at - a * fs)
            q = np.minimum(q, x.size)
            # mean over the sibilants of the change in dB, as in the published table, and pooled energy
            dx, dy = ex[q] - ex[p] + 1e-14, ey[q] - ey[p] + 1e-14
            row.append((float(np.mean(10 * np.log10(dy / dx))), float(10 * np.log10(dy.sum() / dx.sum()))))
        out[name] = row
    first = [10 * np.log10((ey[i + 480] - ey[i] + 1e-14) / (ex[i + 480] - ex[i] + 1e-14)) for i, j in seg]
    out["first10"] = float(np.mean(first))
    return out, len(seg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--count", type=int, default=8)
    a = ap.parse_args()
    cal = json.loads((ROOT / "Research/Generated/rivals_test.json").read_text())
    names = [n for n in B.RIVALS if n in cal and (not a.only or any(o.lower() in n.lower() for o in a.only))]
    x, phones, labels = B.material(tuple(B.DEV), a.count)
    with ThreadPoolExecutor(4) as pool:
        ys = list(pool.map(lambda n: B.run(n, x, cal[n]["cal"]["value"]).output[0], names))
    res = {}
    for n, y in zip(names, ys):
        res[n], count = profile(x, y, phones)
    for edge in ("start", "end"):
        print(f"\n{count} sibilants, ms {'after the start' if edge == 'start' else 'before the end'}: mean change above 3 kHz (dB)")
        print("| | " + " | ".join(f"{p}..{q}" for p, q in BINS) + (" | first 10 |" if edge == "start" else " |"))
        for n in names:
            print(f"| {n[:44]} | " + " | ".join(f"{m:+.1f}" for m, e in res[n][edge]) + (f" | {res[n]['first10']:+.2f} |" if edge == "start" else " |"))
    (ROOT / "Research/Generated/onset_profile.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
