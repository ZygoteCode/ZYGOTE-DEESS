"""Caution, attack doubt and start margin of the Neural engine for the networks now in the plug-in, chosen on audio.

For every choice (SibilanceEstimate::kCaution, kAttackDoubt of ZydaProcessor.cpp, NeuralEstimator::kStartMarginDb): the threshold
at which the sibilants of the four voices no network is trained on lose 3 dB, and what the first 10 ms, the stops, the soft
fricatives and the vowels lose then. "start" is how far the first 10 ms of a sibilant are from the rest of it, sibilant by sibilant
(rms, dB): the mean of the first 10 ms alone rewards a margin that crushes the starts of soft sibilants. The choice to take has the
smallest one among those that harm nothing more than Classic does. zn/judge.py --tune gives the shape of the table in seconds; the
long breathy /t/ that decide it are judged here. A minute or two.

    ZYGOTE_RENDER=build/neural_exp/Tools/zygote_render.exe .venv/Scripts/python.exe Research/Python/neural_tune.py
    (a renderer built with -Define ZYGOTE_EXPERIMENTS=ON: it reads the three values from the environment)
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
from zd.render import render  # noqa: E402

VOICES = ("F05", "M05", "F08", "M08")
MODES = {"5 ms": {}, "Zero Latency": {"performance": 0}, "S Leveler + De-Whistle": {"leveler": 1, "whistle": 1}, "Studio": {"engine": 2}}
HARM = ("/t/", "/k p/", "/f th/", "vowels")
INFO = ("/ch j/",)      # affricates: sibilants that begin like a stop, the first to be left out by too much caution


def job(args):
    mode, engine, caution, doubt, margin, count = args
    os.environ.update(ZD_CAUTION=str(caution), ZD_ATTACK=str(doubt), ZD_STUDIO=str(caution), ZD_START=str(margin))
    sets = {"engine": engine, **MODES[mode]} if engine else {**MODES[mode], "engine": 0}
    knob = "levelerTarget" if sets.get("leveler") else "threshold"
    data = [B.material((s,), count) for s in VOICES]
    weight = [sum(q[0] in B.SIB for q in p) for _, p, _ in data]
    t, seen = -10.0, []
    for _ in range(7):
        ys = [render(x, B.FS, dict(sets, **{knob: t}), telemetry=False).output[0] for x, _, _ in data]
        d = float(np.average([B.sibilant_change(x, y, p) for (x, p, _), y in zip(data, ys)], weights=weight))
        seen.append((abs(d - B.TARGET), t, d, ys))
        if seen[-1][0] < 0.04:
            break
        slope = (seen[-1][2] - seen[-2][2]) / (seen[-1][1] - seen[-2][1]) if len(seen) > 1 and seen[-1][1] != seen[-2][1] else 0.5
        t = float(np.clip(t + (B.TARGET - d) / np.clip(slope, 0.25, 1.5), -19.9 if knob == "levelerTarget" else -50.0, -0.1 if knob == "levelerTarget" else 10.0))
    _, t, d, ys = min(seen, key=lambda q: q[0])
    ms = [B.measure(x, y, p, l) for (x, p, l), y in zip(data, ys)]
    return mode, engine, caution, doubt, margin, t, d, {k: float(np.mean([m[k] for m in ms])) for k in ("onset", "start", "spread", *HARM, *INFO)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cautions", type=float, nargs="*", default=[-1.6, -2.4, -3.2])
    ap.add_argument("--doubts", type=float, nargs="*", default=[0.0, 3.0, 6.0])
    ap.add_argument("--margins", type=float, nargs="*", default=[1.0, 2.0, 3.0])
    ap.add_argument("--modes", nargs="*", default=["5 ms", "Zero Latency"])
    ap.add_argument("--count", type=int, default=12)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    t0 = time.time()
    jobs = [(m, 0, 0.0, 0.0, 0.0, a.count) for m in a.modes]
    jobs += [(m, 1, c, d, g, a.count) for m in a.modes for c in a.cautions for d in (a.doubts if m != "Studio" else a.doubts[:1]) for g in (a.margins if m != "Studio" else a.margins[:1])]
    with ProcessPoolExecutor(a.workers) as pool:
        rows = list(pool.map(job, jobs))
    for m in a.modes:
        classic = next(r for r in rows if r[0] == m and r[1] == 0)[-1]
        print(f"\n{m}: Classic first 10 ms {classic['onset']:+.2f}, start {classic['start']:.2f}, spread {classic['spread']:.1f}, " + ", ".join(f"{k} {classic[k]:+.3f}" for k in HARM + INFO))
        good = []
        for _, _, c, d, g, t, reached, o in [r for r in rows if r[0] == m and r[1]]:
            worse = [k for k in HARM if abs(o[k]) - abs(classic[k]) > 0.02]
            if not worse:
                good.append((o["start"], c, d, g, o["onset"]))
            print(f"   caution {c:+.1f} doubt {d:.0f} margin {g:.1f}: threshold {t:6.2f} ({reached:+.2f}) first 10 ms {o['onset']:+.2f} start {o['start']:.2f} spread {o['spread']:.2f} " + " ".join(f"{k} {o[k]:+.3f}" for k in HARM + INFO)
                  + (f"   worse than Classic: {', '.join(worse)}" if worse else ""))
        print("   take: " + ("caution {1:+.1f}, doubt {2:.0f}, margin {3:.1f} (start {0:.2f}, first 10 ms {4:+.2f})".format(*min(good)) if good else "none of these harms as little as Classic"))
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
