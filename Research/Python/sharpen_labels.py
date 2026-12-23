"""Puts the start and the end of every labelled sibilant where its noise really starts and ends, to the millisecond.

The aligner works on a grid of 5 ms and places a third of the starts more than 5 ms away from their usual acoustic position; a
network trained on them learns blurred attacks. Here a limit is the last instant, going outwards from the body of the
sibilant, at which its high band (from 3 kHz, 3 ms average) is above the level half-way, in dB, between the body and the
quietest 10 ms outside, and at most 15 dB below the body: the rule of zd/align.py `refine`, but followed from the body
outwards, everywhere, and on the levels the network hears. A limit without a clear step (6 dB) stays where it was, and so does
one next to another noise (a stop, an /f/, another sibilant) if it would move by more than 8 ms.

    python Research/Python/sharpen_labels.py                Research/Generated/neural/*.npz -> Research/Generated/neural_v2
"""
from __future__ import annotations

import shutil
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import lexicon as LX  # noqa: E402

SOURCE, TARGET = (LX.ROOT / "Research" / "Generated" / n for n in ("neural", "neural_v2"))
STEP_DB, BELOW_DB, REACH, NEAR_NOISE = 6.0, 15.0, 25, 8


def limit(h, start, stop, outward, floor, most):
    """Walks from `start` outwards (outward = -1 or +1) while h stays above `floor`, dips of 2 ms allowed; at most to `stop`."""
    last, i = start, start
    while i != stop:
        i += outward
        if h[i] > floor:
            last = i
        elif abs(i - last) > 2:
            break
    return last


def sharpen(z):
    """New since, left, kind, cls for one pool."""
    n = z["cls"].size
    p = (10 ** ((z["bands"][:, 14:].astype(np.float32) / 2 - 120) / 10)).sum(1).astype(np.float64)
    c = np.concatenate([[0.0], np.cumsum(p)])
    i = np.arange(n)
    a, b = np.maximum(i - 1, 0), np.minimum(i + 2, n)
    h = 10 * np.log10((c[b] - c[a]) / (b - a) + 1e-12)
    ten = 10 * np.log10((c[np.minimum(i + 10, n)] - c[i]) / np.maximum(np.minimum(i + 10, n) - i, 1) + 1e-12)   # mean of [i, i + 10)
    cls, kind = z["cls"].copy(), z["kind"].copy()
    s = np.flatnonzero(z["since"] == 0)
    e = s + z["left"][s].astype(int) + 1
    first = np.zeros(n + 1, np.int64)
    first[z["start"]] = z["start"]
    first = np.maximum.accumulate(first)
    end_of = np.append(z["start"][1:], n)
    stream = np.searchsorted(z["start"], s, side="right") - 1
    ns, ne = s.copy(), e.copy()
    noisy = (0, 1, 3)
    for k in range(s.size):
        d = e[k] - s[k]
        lo, hi = first[s[k]], end_of[stream[k]]
        if d < 15 or s[k] - lo < 70 or hi - e[k] < 70:
            continue
        core = h[s[k] + int(0.3 * d): e[k] - int(0.1 * d)]
        body = np.percentile(core, 70)
        inside = np.flatnonzero(core >= body - 3)
        left_top, right_top = s[k] + int(0.3 * d) + inside[0], s[k] + int(0.3 * d) + inside[-1]
        outside = ten[s[k] - 60: s[k] - 13].min()
        if body - outside >= STEP_DB:
            stop = max(s[k] - REACH, lo + 1, ne[k - 1] + 1 if k else 0)
            if left_top > stop:
                j = limit(h, left_top, stop, -1, max(body - BELOW_DB, 0.5 * (body + outside)), 0)
                if not (cls[s[k] - 12] in noisy and abs(j - s[k]) > NEAR_NOISE) and j < s[k] + max(REACH, 0.5 * d):
                    ns[k] = j
        outside = ten[e[k] + 4: e[k] + 51].min()
        if body - outside >= STEP_DB:
            stop = min(e[k] + REACH, hi - 2, s[k + 1] - 1 if k + 1 < s.size else hi - 2)
            if right_top < stop:
                j = limit(h, right_top, stop, +1, max(body - BELOW_DB, 0.5 * (body + outside)), 0) + 1
                if not (cls[min(e[k] + 12, n - 1)] in noisy and abs(j - e[k]) > NEAR_NOISE) and j > e[k] - max(REACH, 0.5 * d):
                    ne[k] = j
        if ne[k] - ns[k] < 12:
            ns[k], ne[k] = s[k], e[k]
    since, left = np.full(n, -1, np.int16), np.full(n, -1, np.int16)
    new_kind = np.full(n, -1, np.int8)
    for k in range(s.size):                      # what was a sibilant and is none any more: not judged
        cls[s[k]: e[k]] = np.where(cls[s[k]: e[k]] == 0, -1, cls[s[k]: e[k]])
    for k in range(s.size):
        a, b = ns[k], ne[k]
        since[a:b], left[a:b] = np.arange(b - a), np.arange(b - a)[::-1]
        new_kind[a:b] = kind[s[k]]
        cls[a:b] = 0
    return since, left, new_kind, cls, ns - s, ne - e


def main():
    TARGET.mkdir(parents=True, exist_ok=True)
    for f in sorted(SOURCE.glob("*.npz")):
        t = time.time()
        z = np.load(f)
        if not (z["since"] == 0).any():
            shutil.copyfile(f, TARGET / f.name)
            print(f"{f.stem}: no labels, copied")
            continue
        d = {k: z[k] for k in z.files}
        since, left, kind, cls, ds, de = sharpen(d)
        d.update(since=since, left=left, kind=kind, cls=cls)
        np.savez(TARGET / f.name, **d)
        q = lambda v: "5..95 %% %+d..%+d, moved %d %%, by more than 5 ms %d %%" % (*np.percentile(v, [5, 95]), 100 * np.mean(v != 0), 100 * np.mean(np.abs(v) > 5))
        print(f"{f.stem}: {ds.size} sibilants; starts {q(ds)}; ends {q(de)}; {time.time() - t:.0f} s", flush=True)


if __name__ == "__main__":
    main()
