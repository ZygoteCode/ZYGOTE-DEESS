"""Which stop bursts the engines touch, and why (development voices only: F05 M05 F08 M08).

For every /t/: change above 2 kHz, the highest presence the network gave, what sounds before and after it, how long its noise
lasts and how steeply it starts. Then the same for the starts of the sibilants, to see what separates the two.

    ZYGOTE_RENDER=... .venv/Scripts/python.exe Research/Python/neural_bursts.py [--set id=value ...]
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
from zd.render import render  # noqa: E402

VOICES = ("F05", "M05", "F08", "M08")


def job(args):
    spk, count, sets = args
    x, phones, _ = B.material((spk,), count)
    r = render(x, B.FS, sets, decimation=48)
    y = r.output[0]
    hx, hy = (np.cumsum(np.append(0, signal.sosfilt(B.HP2K, v) ** 2)) for v in (x, y))
    env = 10 * np.log10(np.convolve(signal.sosfilt(B.HP2K, x) ** 2, np.ones(48) / 48, "same") + 1e-12)
    p = r.telemetry[:, r.columns.index("p_aligned")]
    lag = int(round((r.latency - 48) / 48)) if sets.get("engine", 1) else 0   # row m speaks about m - lag
    ph = [q for q in phones]
    out = []
    for n, (u, t, s, i, j) in enumerate(ph):
        if u not in ("T", "S", "Z", "SH", "CH") or t or j - i < 480:
            continue
        a, b = i // 48, j // 48
        q = p[min(a + lag, p.size - 1): min(b + lag + 1, p.size)]
        peak = env[i: j].max()
        above = env[i: j] > peak - 10
        out.append(dict(unit=u, spk=spk, change=10 * np.log10((hy[j] - hy[i] + 1e-14) / (hx[j] - hx[i] + 1e-14)), p=float(q.max()) if q.size else 0.0, pm=float(q.mean()) if q.size else 0.0,
                        before=ph[n - 1][0] if n else "", after=ph[n + 1][0] if n + 1 < len(ph) else "", ms=(j - i) / 48, noise=above.sum() / 48, rise=int(np.argmax(above)) / 48,
                        jump=float(env[min(i + 96, j - 1)] - env[max(i - 144, 0)]), level=10 * np.log10((hx[j] - hx[i]) / (j - i) + 1e-14) + 20))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=12)
    ap.add_argument("--set", nargs="*", default=["engine=1", "threshold=-8.26"])
    a = ap.parse_args()
    sets = {k: float(v) for k, v in (s.split("=") for s in a.set)}
    with ProcessPoolExecutor(4) as pool:
        rows = [q for part in pool.map(job, [(s, a.count, sets) for s in VOICES]) for q in part]
    t = [q for q in rows if q["unit"] == "T"]
    c = np.array([q["change"] for q in t])
    print(f"{len(t)} /t/: mean {c.mean():+.3f} dB; untouched (< 0.05 dB) {100 * np.mean(c > -0.05):.0f} %, 0.05-0.5 {100 * np.mean((c <= -0.05) & (c > -0.5)):.0f} %, "
          f"0.5-2 {100 * np.mean((c <= -0.5) & (c > -2)):.0f} %, more {100 * np.mean(c <= -2):.0f} %; share of the total from the worst tenth {100 * np.sort(c)[: len(c) // 10].sum() / c.sum():.0f} %")
    print("worst:")
    for q in sorted(t, key=lambda q: q["change"])[:22]:
        print(f"  {q['spk']} {q['before']:>4s} T {q['after']:<4s} change {q['change']:+.2f}  p max {q['p']:.2f} mean {q['pm']:.2f}  lasts {q['ms']:.0f} ms, noise {q['noise']:.0f} ms, to its top {q['rise']:.0f} ms, jump {q['jump']:.0f} dB, level {q['level']:.0f} dB")
    for name, sel in (("followed by S/Z/SH", lambda q: q["after"] in ("S", "Z", "SH")), ("before a vowel", lambda q: q["after"] in B.LX.VOWELS), ("before a pause", lambda q: q["after"] in ("SIL", "BR")),
                      ("longer than 40 ms", lambda q: q["ms"] > 40), ("20 ms or less", lambda q: q["ms"] <= 20)):
        v = [q["change"] for q in t if sel(q)]
        if v:
            print(f"  {name}: {len(v)}, mean {np.mean(v):+.3f} dB, {100 * np.sum(v) / c.sum():.0f} % of the total")


if __name__ == "__main__":
    main()
