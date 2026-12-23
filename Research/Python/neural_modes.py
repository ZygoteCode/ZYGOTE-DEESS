"""Neural against Classic in every mode, at exactly equal work, on the four voices no network is trained on.

One voice per track, as the plug-in is used. The main control (Threshold, or S Level with the S Leveler) is searched until the
very sibilants that are measured lose 3 dB; the measures are those of benchmark_rivals.py. Verdict per measure, with the noise
margins of quality_gate.py. A minute or two.

    ZYGOTE_RENDER=build/neural/Tools/zygote_render.exe .venv/Scripts/python.exe Research/Python/neural_modes.py [--count 12]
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
from zd.render import render  # noqa: E402

VOICES = ("F05", "M05", "F08", "M08")
EASY = {"leveler": 1, "whistle": 1}
MODES = {
    "5 ms (default)": {}, "Zero Latency": {"performance": 0}, "15 ms": {"lookahead": 5}, "High Quality": {"performance": 3, "mode": 5},
    "S Leveler + De-Whistle": EASY, "S Leveler + De-Whistle, Zero Latency": dict(EASY, performance=0), "Listen Ahead": dict(EASY, levelerLookahead=1),
    "Studio": {"lookahead": 5}, "Studio, S Leveler + De-Whistle": dict(EASY, lookahead=5),
}
# "Studio" compares the Studio engine with Classic at its longest usual lookahead (15 ms).
# key, title, direction (+1: higher is better), noise margin
MEASURES = [("onset", "first 10 ms", -1, 0.03), ("/t/", "/t/", 0, 0.02), ("/k p/", "/k p/", 0, 0.02), ("/f th/", "/f th/", 0, 0.02), ("vowels", "vowels", 0, 0.02),
            ("spread", "spread", -1, 0.1), ("voices", "voices", -1, 0.3), ("lisp", "lisp %", -1, 0.6), ("whistle", "whistle %", -1, 3.0)]


def job(args):
    mode, engine, count = args
    sets = dict(MODES[mode], engine=2 if engine and mode.startswith("Studio") else engine)
    knob = "levelerTarget" if sets.get("leveler") else "threshold"
    data = [B.material((s,), count) for s in VOICES]
    weight = [sum(q[0] in B.SIB for q in p) for _, p, _ in data]
    t, best = -11.0, None
    for _ in range(8):
        ys = [render(x, B.FS, dict(sets, **{knob: t}), telemetry=False).output[0] for x, _, _ in data]
        d = float(np.average([B.sibilant_change(x, y, p) for (x, p, _), y in zip(data, ys)], weights=weight))
        if best is None or abs(d - B.TARGET) < abs(best[0] - B.TARGET):
            best = (d, t, ys)
        if abs(d - B.TARGET) < 0.03:
            break
        t = float(np.clip(t + 1.2 * (B.TARGET - d), -19.9 if knob == "levelerTarget" else -50.0, -0.1 if knob == "levelerTarget" else 10.0))
    d, t, ys = best
    ms = [B.measure(x, y, p, l) for (x, p, l), y in zip(data, ys)]
    out = {k: float(np.mean([m[k] for m in ms])) for k in ("onset", "/t/", "/k p/", "/f th/", "/ch j/", "vowels", "spread", "lisp")}
    med = [v for m in ms for v in m["medians"]]
    out["voices"] = max(med) - min(med)
    w = np.array(sum((m["whistle_raw"] for m in ms), []))
    lx, ly = V.noise_limit()
    out["whistle"] = 100 * float(np.mean(w[:, 0] > np.interp(w[:, 2] - 600, lx, ly) + 3.0))
    return mode, engine, d, t, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=12)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--skip", nargs="*", default=[])
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    t0 = time.time()
    modes = [m for m in MODES if not a.only or any(o.lower() in m.lower() for o in a.only) and not any(o.lower() in m.lower() for o in a.skip)]
    with ProcessPoolExecutor(a.workers) as pool:
        res = {(m, e): (d, t, o) for m, e, d, t, o in pool.map(job, [(m, e, a.count) for m in modes for e in (0, 1)])}
    print("| | sibilants | " + " | ".join(t for _, t, _, _ in MEASURES) + " |")
    count = {"better": 0, "same": 0, "WORSE": 0}
    for m in modes:
        for e in (0, 1):
            d, t, o = res[m, e]
            print(f"| {'Neural' if e else 'Classic'}, {m} | {d:+.2f} | " + " | ".join(f"{o[k]:+.3f}" if abs(o[k]) < 1 and s != 0.6 else f"{o[k]:.2f}" for k, _, _, s in MEASURES) + " |")
        verdict = []
        for k, title, way, margin in MEASURES:
            c, n = res[m, 0][2][k], res[m, 1][2][k]
            gain = (abs(c) - abs(n)) if way == 0 else (c - n)       # 0: what should not move at all
            v = "same" if abs(gain) <= margin else "better" if gain > 0 else "WORSE"
            count[v] += 1
            if v != "same":
                verdict.append(f"{title} {v}")
        print("|   -> " + (", ".join(verdict) or "all the same") + " |")
    print(f"{sum(count.values())} measures: {count['better']} better, {count['same']} same, {count['WORSE']} worse. {time.time() - t0:.0f} s")
    sys.exit(1 if count["WORSE"] else 0)


if __name__ == "__main__":
    main()
