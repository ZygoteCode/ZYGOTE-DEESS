"""What a de-esser driven by a network does to real voices, in the terms of the comparison with the rivals (rivals.md):
its threshold is searched until the sibilants lose 3 dB in the mean, then the rest is measured. Computed on band levels,
whole recordings, in a second; the figures of the finished plug-in come from benchmark_rivals.py on audio."""
from __future__ import annotations

import numpy as np
import torch

from . import nets
from .data import NONSIB, PLOSIVE, VOWEL, FLOOR, db, power
from .loss import Q, flat

SLOPE = 0.75  # Ratio 4:1


def material(store, pools, seconds=1200):
    """Whole recordings of some pools, one after the other, as one long batch entry; the borders are not judged."""
    ids = [i for i, p in enumerate(store.names) if p in pools]
    take = torch.isin(store.pool, torch.tensor(ids, device=store.device))
    a = store.start[take]
    n = store.length[take]
    keep = torch.cumsum(n, 0) <= seconds * 1000
    index = torch.cat([torch.arange(int(s), int(s + l), device=store.device) for s, l in zip(a[keep], n[keep])])
    x, L, r = inputs(store, index)
    return {"x": x, "P": power(L - r[:, None]), "cls": store.cls[index].long(), "since": store.since[index].long(), "left": store.left[index].long()}


def inputs(store, index):
    """What the network hears at some instants, with the band levels and the level of the voice."""
    L = store.bands[index].float() / 2 + FLOOR
    r = store.voice[index].float() / 2 + FLOOR
    M = store.memory[index // 8].float() / 2.5 - 80.0
    return torch.cat([((L - r[:, None] + 25) / 20).clamp(-3, 3), ((M + 25) / 20).clamp(-3, 3), (store.trust[index // 8].float() / 255)[:, None]], 1), L, r


@torch.no_grad()
def outputs(net, x, lag, block=60000):
    """Outputs about every instant of a long recording, from the head of one lag (index), in overlapping blocks."""
    k = net.lags[lag]
    past, future = net.past, net.future
    parts = []
    for a in range(0, x.shape[0], block):
        i, j = max(0, a - past), min(x.shape[0], a + block + future)
        with torch.autocast(x.device.type, torch.float16, enabled=x.device.type == "cuda"):
            y = net(x[None, i:j], [lag])[0, :, 0]
        parts.append(y[a - i: a - i + min(block, x.shape[0] - a)].float())
    y = torch.cat(parts)
    # Row m speaks about m - k: bring it to the instant it speaks about.
    index = (torch.arange(y.shape[0], device=y.device) + k).clamp(0, y.shape[0] - 1)
    return y[index]


def segments(mask):
    e = np.flatnonzero(np.diff(np.concatenate([[0], mask.astype(np.int8), [0]])))
    return e[::2], e[1::2]


def report(net, m, lag, target=-3.0, sharpness=1.0 / (Q - 1.0), shift=0.0, o=None):
    """The plug-in takes the share sigmoid(sharpness * (logit + shift)) of the reduction."""
    o = outputs(net, m["x"], lag) if o is None else o
    p = torch.sigmoid(sharpness * (o[:, 0] + shift))
    mu, s = nets.level(o)
    high = m["P"][:, 12:].sum(1)      # from 2 kHz
    top = m["P"][:, 14:].sum(1)       # from 3.15 kHz
    c = lambda v: torch.cat([v.new_zeros(1, dtype=torch.float64), torch.cumsum(v.double(), 0)]).cpu().numpy()
    since, left, cls = (m[k].cpu().numpy() for k in ("since", "left", "cls"))
    on = since >= 0
    start = np.flatnonzero(since == 0)
    end = start + left[start] + 1
    good = end - start > 40
    start, end = start[good], end[good]
    ch, ct = c(high), c(top)

    def change(R):
        """dB lost by every sibilant."""
        w = torch.exp(-0.2302585 * R)
        return c(high * w), c(top * w)

    def mean_of(cw, cx, a, b):
        return 10 * np.log10((cw[b] - cw[a] + 1e-9) / (cx[b] - cx[a] + 1e-9))

    lo, hi = -40.0, 20.0
    for _ in range(18):
        T = 0.5 * (lo + hi)
        R = p * flat(SLOPE * nets.expected_excess(mu, s, T))
        w = change(R)
        d = float(np.mean(mean_of(w[0], ch, start, end)))
        lo, hi = (T, hi) if d < target else (lo, T)
    out = {"threshold": T, "sibilants": d, "first10": float(np.mean(mean_of(w[1], ct, start, np.minimum(start + 10, end)))),
           "body": float(np.mean(mean_of(w[1], ct, np.minimum(start + 20, end - 1), end)))}
    for name, k in (("bursts", PLOSIVE), ("soft", NONSIB), ("vowels", VOWEL)):
        a, b = segments(cls == k)
        ok = b - a >= 5
        a, b = a[ok], b[ok]
        out[name] = float(np.mean(mean_of(w[0], ch, a, b)))
    before = np.maximum(start - 10, 0)
    out["before"] = float(np.mean(mean_of(w[1], ct, before, start)))
    # Spread of the sibilants after the reduction: 10th to 90th percentile of their level against the voice.
    lv = 10 * np.log10((w[0][end] - w[0][start]) / (end - start) + 1e-9)
    out["spread"] = float(np.percentile(lv, 90) - np.percentile(lv, 10))
    # Presence, two milliseconds inside the labels.
    q = p.cpu().numpy()
    known = cls >= 0
    near = np.minimum(np.where(on, np.minimum(since, left), 99), 99) < 2
    t, z = (cls == 0) & ~near, known & (cls != 0)
    tp, fn, fp = np.sum(q[t] > 0.5), np.sum(q[t] <= 0.5), np.sum(q[z] > 0.5)
    out["f1"] = float(2 * tp / max(1, 2 * tp + fn + fp))
    true = 10 * np.log10((ch[end] - ch[start]) / (end - start) + 1e-9)
    e = mu.cpu().numpy()
    for t0 in (0, 5, 10, 30):
        i = np.minimum(start + t0, end - 1)
        out[f"level@{t0}"] = float(np.sqrt(np.mean((e[i] - true) ** 2)))
        out[f"p@{t0}"] = float(np.mean(q[i]))
    return out


def line(r):
    return (f"S {r['sibilants']:+.2f} first10 {r['first10']:+.2f} body {r['body']:+.2f} before {r['before']:+.2f} | bursts {r['bursts']:+.2f} soft {r['soft']:+.2f} vowels {r['vowels']:+.3f} | "
            f"spread {r['spread']:.1f} F1 {r['f1']:.3f} | p 0/5/10 ms {r['p@0']:.2f} {r['p@5']:.2f} {r['p@10']:.2f} | level error {r['level@0']:.1f} {r['level@5']:.1f} {r['level@10']:.1f} {r['level@30']:.1f} dB")


def score(rows):
    """One number to choose a network: what it takes from the starts, against what it takes from everything else."""
    return float(np.mean([r["first10"] / 3 - 4.0 * (r["bursts"] + r["vowels"]) - 2.0 * r["soft"] - 0.5 * r["before"] + 0.05 * r["spread"] - 2.0 * r["f1"] for r in rows]))
