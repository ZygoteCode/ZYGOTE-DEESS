"""The Neural engine against Classic at equal work, on audio, while networks are being chosen.

Threshold searched until the sibilants of the calibration voices lose 3 dB (as benchmark_rivals.py), then the measures of
that comparison on the four voices that no network is trained on (F05 M05 F08 M08). About a minute.

    ZYGOTE_RENDER=build/neural/Tools/zygote_render.exe .venv/Scripts/python.exe Research/Python/neural_check.py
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchmark_rivals as B  # noqa: E402
import validate_leveler as V  # noqa: E402
from onset_profile import BINS, profile  # noqa: E402
from zd.render import render  # noqa: E402

VOICES = ("F05", "M05", "F08", "M08")
CASES = {
    "Classic, 5 ms": {"engine": 0},
    "Neural, 5 ms": {"engine": 1},
    "Neural, Zero Latency": {"engine": 1, "performance": 0},
    "Neural, 15 ms": {"engine": 1, "lookahead": 5},
    "Neural, High Quality": {"engine": 1, "performance": 3, "mode": 5},
    "Studio": {"engine": 2},
    "Classic, Listen Ahead": {"engine": 0, "levelerLookahead": 1},
    "Neural, Listen Ahead": {"engine": 1, "levelerLookahead": 1},
    "Classic, Zero Latency": {"engine": 0, "performance": 0},
    "Classic, 15 ms": {"engine": 0, "lookahead": 5},
}


def job(args):
    name, sets, knob, count, equal = args
    x, phones, _ = B.material(VOICES, 6) if equal else B.material(tuple(B.CALIBRATION), 3)
    f = lambda v, x: render(x, B.FS, dict(sets, **{knob: v}), telemetry=False).output[0]
    lo, hi = (-40.0, 10.0) if knob == "threshold" else (-20.0, 0.0)
    for _ in range(9):
        t = 0.5 * (lo + hi)
        lo, hi = (t, hi) if B.sibilant_change(x, f(t, x), phones) < B.TARGET else (lo, t)
    x, phones, labels = B.material(VOICES, count)
    y = f(t, x)
    if equal:   # the last correction on the very sentences that are measured
        for _ in range(4):
            d = B.sibilant_change(x, y, phones)
            if abs(d - B.TARGET) < 0.02:
                break
            t += 1.3 * (B.TARGET - d)
            y = f(t, x)
    m = B.measure(x, y, phones, labels)
    p, _ = profile(x, y, phones)
    return name, t, m, p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--count", type=int, default=8)
    ap.add_argument("--leveler", action="store_true", help="S Leveler and De-Whistle on, their S Level searched")
    ap.add_argument("--set", nargs="*", default=[])
    ap.add_argument("--equal", action="store_true", help="3 dB on the very sibilants that are measured, not on other voices")
    a = ap.parse_args()
    extra = {k: float(v) for k, v in (s.split("=") for s in a.set)}
    if a.leveler:
        extra.update(leveler=1, whistle=1)
    t0 = time.time()
    if not a.leveler:
        for n in [n for n in CASES if "Listen Ahead" in n]:
            del CASES[n]
    names = [n for n in CASES if not a.only or any(o.lower() in n.lower() for o in a.only)]
    with ProcessPoolExecutor(5) as pool:
        res = list(pool.map(job, [(n, dict(CASES[n], **extra), "levelerTarget" if a.leveler else "threshold", a.count, a.equal) for n in names]))
    lx, ly = V.noise_limit()
    print("| | knob | S | first 10 | /t/ | /k p/ | /f th/ | vowels | /ch j/ | spread | medians | lisp | whistle |")
    for n, t, m, p in res:
        w = np.array(m["whistle_raw"])
        wh = 100 * np.mean(w[:, 0] > np.interp(w[:, 2] - 600, lx, ly) + 3.0)
        print(f"| {n} | {t:.2f} | {m['sibilants']:+.2f} | {m['onset']:+.2f} | {m['/t/']:+.2f} | {m['/k p/']:+.2f} | {m['/f th/']:+.2f} | {m['vowels']:+.3f} | {m['/ch j/']:+.2f} | "
              f"{m['spread']:.1f} | {m['medians'][0]:.1f}..{m['medians'][1]:.1f} | {m['lisp']:.1f} | {wh:.0f} |")
    for edge in ("start", "end"):
        print(f"\n{edge} | " + " | ".join(f"{p}..{q}" for p, q in BINS))
        for n, t, m, p in res:
            print(f"{n[:24]} | " + " | ".join(f"{v:+.1f}" for v, _ in p[edge]))
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
