"""Why one engine leaves the sibilants more even than another (development voices F05 M05 F08 M08): for every sibilant its level
against the vowels around it before and after, and what the engine did as a function of that level.

    ZYGOTE_RENDER=... .venv/Scripts/python.exe Research/Python/neural_evenness.py --set engine=1 threshold=-8.26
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
import validate_leveler as V  # noqa: E402
from zd import corpus as C  # noqa: E402
from zd.render import render  # noqa: E402

VOICES = ("F05", "M05", "F08", "M08")


def job(args):
    spk, count, sets = args
    x, phones, labels = B.material((spk,), count)
    r = render(x, B.FS, sets, decimation=48)
    y = r.output[0]
    hx, hy = (np.cumsum(np.append(0, signal.sosfilt(B.HP2K, v) ** 2)) for v in (x, y))
    vow = labels == C.VOWEL
    vp, vn = np.cumsum(np.append(0, np.where(vow, x * x, 0))), np.cumsum(np.append(0, vow))
    col = lambda n: r.telemetry[:, r.columns.index(n)]
    p, e, hf, voice = col("p_aligned"), col("expected_db"), col("hf"), col("voice")
    lag = int(round((r.latency - 48) / 48))
    out = []
    for u, t, s, i, j in phones:
        if u not in B.SIB or t or j - i < 1920:
            continue
        a, b = max(0, i - 72000), min(x.size, j + 72000)
        if vn[b] - vn[a] < 7200:
            continue
        v = 10 * np.log10((vp[b] - vp[a]) / (vn[b] - vn[a]))
        lx = 10 * np.log10((hx[j] - hx[i]) / (j - i) + 1e-14)
        ly = 10 * np.log10((hy[j] - hy[i]) / (j - i) + 1e-14)
        m0, m1 = i // 48 + lag, j // 48 + lag
        mid = slice(m0 + 15, max(m0 + 16, m1 - 5))
        w = 10 ** (hf[i // 48: j // 48] / 10)
        true = 10 * np.log10(w.mean() + 1e-14)
        out.append((lx - v, ly - v, float(np.median(e[mid]) - true), float(np.mean(p[mid])), float(np.median(voice[i // 48: j // 48]) - v), float(e[min(m0 + 1, e.size - 1)] - true), (j - i) / 48))
    return spk, np.array(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=16)
    ap.add_argument("--set", nargs="*", default=[])
    a = ap.parse_args()
    sets = {k: float(v) for k, v in (s.split("=") for s in a.set)}
    with ProcessPoolExecutor(4) as pool:
        res = dict(pool.map(job, [(s, a.count, sets) for s in VOICES]))
    q = np.concatenate(list(res.values()))
    g = q[:, 0] - q[:, 1]
    sp = lambda k: np.mean([V.spread(v[:, k]) for v in res.values()])
    print(f"{len(q)} sibilants; spread in a voice {sp(0):.1f} -> {sp(1):.1f} dB; mean reduction {g.mean():.2f} dB")
    edges = np.percentile(q[:, 0], [0, 20, 40, 60, 80, 100])
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (q[:, 0] >= lo) & (q[:, 0] <= hi)
        print(f"   level {lo:+5.1f}..{hi:+5.1f} dB: reduction {g[m].mean():.2f} dB (from {np.percentile(g[m], 10):.1f} to {np.percentile(g[m], 90):.1f}), presence {q[m, 3].mean():.2f}, expected level off by {q[m, 2].mean():+.1f} dB (rms {np.sqrt(np.mean(q[m, 2] ** 2)):.1f}), at 1 ms {q[m, 5].mean():+.1f}")
    print(f"correlation of the reduction with the level: {np.corrcoef(q[:, 0], g)[0, 1]:.2f}; voice reference against the vowels around: rms {np.std(q[:, 4]):.1f} dB")


if __name__ == "__main__":
    main()
