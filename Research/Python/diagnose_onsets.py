"""Where the first milliseconds of a sibilant are lost: the engine's view of each /s z sh/ onset.

Development material only (training speakers). For every sibilant longer than 40 ms, from 5 ms before the
labelled start to 40 ms after it, in 1 ms bins (input time):
  reduction   change of the energy above 3 kHz, output against input, pooled over all onsets
  confidence  event confidence (ZTPE), p_sibilant (ZSCE), request_s (dB the guard allows), c_trans
              (transient protection) and event_active, averaged over the onsets
The gain applied to an input sample uses the confidence known up to L - A samples later
(GainShaper), so the columns explain the reduction row.

    .venv\\Scripts\\python.exe Research\\Python\\diagnose_onsets.py [--set id=value ...] [--speakers 6] [--count 10]
"""
from __future__ import annotations

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy import signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import corpus as C, ptdb as R  # noqa: E402
from zd.render import render  # noqa: E402

FS = 48000.0
HP3K = signal.butter(4, 3000.0, "high", fs=FS, output="sos")
COLS = ("confidence", "p_sibilant", "p_plosive", "request_s", "demand_s", "hf", "rel_hf", "c_trans", "c_intell", "gr_s")
PRE, POST = 5, 40


def job(args):
    spk, count, sets, program, units, minlen = args
    st = R.stream(spk, R.pick_sentences(spk, count, seed=41))
    x = 0.1 * st.audio / np.sqrt(np.mean(st.audio[st.labels == C.VOWEL] ** 2))
    r = render(x, FS, sets, decimation=48, program=program)
    y = r.output[0]
    ex, ey = (signal.sosfilt(HP3K, v) ** 2 for v in (x, y))
    n = PRE + POST
    acc = {"ex": np.zeros(n), "ey": np.zeros(n), "count": 0, "body_x": 0.0, "body_y": 0.0}
    for c in COLS:
        acc[c] = np.zeros(n)
    for u, t, w, i, j in st.phones:
        if u not in units or t or j - i < minlen or i < PRE * 48 + 48:
            continue
        for k in range(n):
            a = i + (k - PRE) * 48
            acc["ex"][k] += ex[a: a + 48].sum()
            acc["ey"][k] += ey[a: a + 48].sum()
            row = a // 48
            for c in COLS:
                acc[c][k] += r.telemetry[row, r.columns.index(c)]
        acc["body_x"] += ex[i + min(960, (j - i) // 2): max(i + min(960, (j - i) // 2) + 48, j - 240)].sum()
        acc["body_y"] += ey[i + min(960, (j - i) // 2): max(i + min(960, (j - i) // 2) + 48, j - 240)].sum()
        acc["count"] += 1
    return acc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", nargs="*", default=[], help="id=value")
    ap.add_argument("--speakers", type=int, default=6)
    ap.add_argument("--count", type=int, default=10)
    ap.add_argument("--program", default=None, help="another zygote_render.exe (for example a baseline)")
    ap.add_argument("--units", default="S,Z,SH", help="phone labels, comma separated")
    ap.add_argument("--min-ms", type=float, default=40.0)
    a = ap.parse_args()
    sets = {k: float(v) for k, v in (s.split("=") for s in a.set)}
    with ProcessPoolExecutor(max_workers=6) as ex:
        res = list(ex.map(job, [(s, a.count, sets, a.program, set(a.units.split(",")), int(a.min_ms * 48)) for s in R.TRAIN_SPEAKERS[: a.speakers]]))
    tot = {k: sum(r[k] for r in res) for k in res[0]}
    nS = tot["count"]
    red = 10 * np.log10(tot["ey"] / tot["ex"])
    body = 10 * np.log10(tot["body_y"] / tot["body_x"])
    print(f"{nS} segments of {a.units}; body (from 20 ms, or the middle, to 5 ms before the end): {body:+.2f} dB")
    print("| ms | reduction | " + " | ".join(COLS) + " |")
    print("|---" * (2 + len(COLS)) + "|")
    for k in range(PRE + POST):
        t = k - PRE
        if t in (-5, -2, 0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 39):
            print(f"| {t} | {red[k]:+.2f} | " + " | ".join(f"{tot[c][k] / nS:.2f}" for c in COLS) + " |")
    first10 = 10 * np.log10(tot["ey"][PRE: PRE + 10].sum() / tot["ex"][PRE: PRE + 10].sum())
    print(f"first 10 ms: {first10:+.2f} dB = {100 * first10 / body:.0f} % of the body")


if __name__ == "__main__":
    main()
