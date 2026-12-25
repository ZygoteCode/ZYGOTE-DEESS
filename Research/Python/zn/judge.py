"""The judge: what a network makes of the plug-in, on voices it was not trained on. One place for the rules by which the engine
turns the answers of a network into a reduction (NeuralEstimator::settleLevel, AttackDetector, SibilanceEstimate::presence,
DynamicControl::computeExpected), on band levels: seconds instead of minutes, and the same numbers that choose a network during
training and compare ideas before it. neural_modes.py confirms on audio.

    python -m zn.judge dry3 [other ...] [--lags -1 3 13]        (from Research/Python)
    python -m zn.judge dry3 --tune                              which caution and which doubt after an attack suit it

What the logit of a network means is measured too: `calibration` finds the line that turns it into the true log-odds of a
sibilant in ordinary recordings (scenes made for training are full of starts and of hard cases), one per lag. export.py writes
it into the weights, so that one caution serves every lag and every network."""
from __future__ import annotations

import argparse
import functools

import numpy as np
import torch
from scipy.signal import lfilter

from . import evaluate
from .data import EARLY, STORE
from .loss import Q

HIGH, LOW = slice(12, 22), slice(0, 11)
KNEE = 6.0 / (2 * np.pi)
CAUTION = -2.4              # SibilanceEstimate::kCaution
DOUBT, FALL = 1.5, 30.0     # kAttackDoubt of ZydaProcessor.cpp; AttackDetector::kFallMs
POWER_OVER_MEAN = 1.5       # NeuralFrontEnd::kPowerOverMeanDb
START = 2.0                 # NeuralEstimator::kStartMarginDb


def db(p):
    return 10 * np.log10(np.maximum(p, 1e-12))


def cum(v):
    return np.concatenate([[0.0], np.cumsum(v, dtype=np.float64)])


def step(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def runs(mask):
    e = np.flatnonzero(np.diff(np.concatenate([[0], mask.astype(np.int8), [0]])))
    return e[::2], e[1::2]


class Voices:
    """The recordings of a validation pool, what the front end of the plug-in measures on them, and the truth."""

    def __init__(self, pool, seconds=900):
        z = np.load(STORE / f"{pool}.npz")
        start, length = z["start"], z["length"]
        # Pieces from all over the pool, so that every voice is heard: whole streams, evenly spaced.
        want = seconds * 1000
        order = np.argsort((np.arange(start.size) * 0.6180339887) % 1.0)
        chosen = np.sort(order[: max(1, int(np.searchsorted(np.cumsum(length[order]), want)))])
        voice = z["who"][chosen]
        index = np.concatenate([np.arange(start[i], start[i] + length[i]) for i in chosen])
        self.n = n = index.size
        first = np.concatenate([[0], np.cumsum(length[chosen])])
        L = z["bands"][index].astype(np.float32) / 2 - 120
        self.r = z["voice"][index].astype(np.float32) / 2 - 120
        self.cls = z["cls"][index]
        self.since, self.left = z["since"][index].astype(int), z["left"][index].astype(int)
        # A network counts a sibilant from a few milliseconds before its labelled start, unless a stop or an /f/ sounds there
        # (Store.windows).
        self.on, front, own = self.since >= 0, self.since == 0, (self.cls == 1) | (self.cls == 3)
        for _ in range(EARLY):
            front = np.append(front[1:], False) & ~self.on & ~own
            self.on = self.on | front
        memory = z["memory"][index // 8].astype(np.float32) / 2.5 - 80
        self.x = torch.from_numpy(np.concatenate([np.clip((L - self.r[:, None] + 25) / 20, -3, 3), np.clip((memory + 25) / 20, -3, 3),
                                                  z["trust"][index // 8].astype(np.float32)[:, None] / 255], 1))
        self.first = first
        total = self.hear(L)
        s = np.flatnonzero((self.since == 0) & (self.left > 39))
        s = s[(s > 60) & (s + self.left[s] + 60 < n)]
        e = s + self.left[s] + 1
        vow = self.cls == 2
        cv, cn = cum(np.where(vow, total, 0)), cum(vow)
        stream = np.searchsorted(first, s, side="right") - 1        # the next recording has another gain
        a, b = np.maximum(s - 1500, first[stream]), np.minimum(e + 1500, first[stream + 1])
        ok = cn[b] - cn[a] > 150
        self.s, self.e, self.who = s[ok], e[ok], voice[stream[ok]]
        self.around = db((cv[b] - cv[a]) / np.maximum(cn[b] - cn[a], 1))[ok]
        self.others = {}
        for name, c in (("bursts", 3), ("soft", 1), ("vowels", 2)):
            a, b = runs(self.cls == c)
            good = b - a >= 5
            self.others[name] = a[good], b[good]
        self.high_sum, self.top_sum = cum(self.high), cum(self.top)

    def hear(self, L):
        """What the front end of the plug-in measures beside the inputs of the networks, from the band levels: powers, the level of the
        voice, abrupt attacks. Every stream starts from nothing, as the plug-in does. Returns the power of all the bands."""
        n, P = self.n, 10 ** (L / 10)
        self.high, self.top, total = P[:, HIGH].sum(1).astype(np.float64), P[:, 14:].sum(1).astype(np.float64), P.sum(1).astype(np.float64)
        voiced = (P[:, LOW].sum(1) > self.high) & (db(total) > self.r - 14)
        self.voice = np.empty(n)
        self.attack, self.attacked = np.zeros(n), np.full(n, 10 ** 6)
        k = np.exp(-1 / 1000.0)
        for a, b in zip(self.first[:-1], self.first[1:]):
            num = lfilter([1 - k], [1, -k], np.where(voiced[a:b], total[a:b], 0))
            den = lfilter([1 - k], [1, -k], voiced[a:b].astype(float))
            known = np.maximum.accumulate(den) > 0.03
            self.voice[a:b] = np.where(known, 10 * np.log10(np.maximum(num, 1e-30) / np.maximum(den, 1e-18)), self.r[a:b] + POWER_OVER_MEAN)
            self._attacks(a, b, total, self.high)
        return total

    def _attacks(self, a, b, total, high):
        """AttackDetector on one stream: strength of the last attack and milliseconds since, at the newest millisecond."""
        v = 10 ** (0.1 * self.voice[a:b])
        ct, ch = np.concatenate([np.zeros(26), np.cumsum(total[a:b] / v)]), np.concatenate([np.zeros(26), np.cumsum(high[a:b] / v)])
        i = np.arange(b - a) + 26      # ct[i] = sum up to and with this millisecond
        quiet, before, now = db((ct[i - 7 + 0] - ct[i - 26]) / 19), db((ch[i - 5] - ch[i - 10]) / 5), db(high[a:b] / v)
        s = step(-quiet, 14, 22) * (1 - step(-quiet, 70, 85)) * step(now - before, 10, 18) * step(now, -34, -26)
        strength, since = 0.0, 10 ** 6
        hot = np.flatnonzero(s > 0.0)
        out, age = np.zeros(b - a), np.full(b - a, 10 ** 6)
        at = 0
        for j in hot:                  # between two of them the strength only waits (90 ms at most)
            gap = j - at
            if since < 10 ** 6:
                stop = min(gap, 91 - since if since <= 90 else 0)
                if stop > 0:
                    out[at: at + stop], age[at: at + stop] = strength, since + np.arange(stop)
                since += gap
            if since > 90:
                strength = 0.0
            if s[j] > strength + 0.05 if since > 12 else s[j] > strength:
                if since > 12:
                    since = 0
                strength = s[j]
            at = j
        if since <= 90:
            stop = min(b - a - at, 91 - since)
            out[at: at + stop], age[at: at + stop] = strength, since + np.arange(stop)
        self.attack[a:b], self.attacked[a:b] = out, age


@functools.lru_cache(maxsize=8)
def voices(pool, seconds=900):
    return Voices(pool, seconds)


# ------------------------------------------------------------------ the rules of the engine
def excess(over, s):
    z = over / s
    return np.where(z > 30, over, s * np.log1p(np.exp(np.minimum(z, 30))))


def law(relative, scale, T, usual):
    """The reduction of the default settings for a sibilant of this level against the voice."""
    g = 0.75 * excess(relative - T, np.sqrt(scale ** 2 + KNEE ** 2))
    g = g * (1 - 0.4 * (1 - step(relative - usual, 0, 6)))
    nat = np.maximum(0, relative + 12)
    return np.minimum(np.where(g > nat, (g + 6.24 * nat) / 7.24, g), 8)


def settle(p, relative, k, first):
    """settle_one() on every recording, each from a fresh start as the plug-in's."""
    parts = [settle_one(p[a:b], relative[a:b], k) for a, b in zip(first[:-1], first[1:])]
    return tuple(np.concatenate(v) for v in zip(*parts))


def settle_one(p, relative, k):
    """Usual level of the sibilants of this voice, and the expected one with the rule for their start (NeuralEstimator::settleLevel)."""
    n = p.size
    usual = np.empty(n)
    u, seen, at = -8.0, 0.0, 0
    for i in np.flatnonzero(p > 0.7):
        usual[at:i] = u
        seen += 1.0
        u += (relative[i] - u) / (min(seen, 600.0) + 60.0)
        at = i
    usual[at:] = u
    on = p > 0.5
    idx = np.arange(n)
    last = np.maximum.accumulate(np.where(on, idx, -10 ** 9))
    alive = idx - last <= 4
    begins = on & ~np.concatenate([[False], alive[:-1]])
    sounding = idx - np.maximum.accumulate(np.where(begins, idx, 0)) + k + 1
    early = np.where(alive, 1 - step(sounding, 12, 30), 0)
    return relative + early * np.clip((p - 0.6) / 0.35, 0, 1) * np.maximum(0, usual + START - relative), usual


def engine(v, o, k, line=(1.0, 0.0), caution=CAUTION, strength=DOUBT, q=Q):
    """Share, expected level against the voice, scale and usual level at every instant, from the outputs of lag k (rows by
    instant). line: the calibration of the logit."""
    logit = np.clip(line[0] * o[:, 0] + line[1], -16, 16)
    newest = np.minimum(np.arange(v.n) + k, v.n - 1) if k >= 0 else np.maximum(np.arange(v.n) + k, 0)
    since = v.attacked[newest]
    doubt = np.where((v.attack[newest] > 0) & (since - k >= -2), v.attack[newest] * np.exp(-since / FALL), 0)
    share = 1 / (1 + np.exp(np.clip(-(logit + caution - strength * doubt) / (q - 1), -50, 50)))
    scale = 0.35 + 3 * np.log1p(np.exp(np.minimum(o[:, 2], 30)))
    # Against the level of the voice as it is known when this is said, not when the sibilant sounded: with the studio network a sixth
    # of a second lies between the two, and after a pause the voice may have come in meanwhile.
    relative, usual = settle(1 / (1 + np.exp(-logit)), 10 * o[:, 1] - 10 + v.r - v.voice[newest], k, v.first)
    return share, relative, scale, usual


def judge(v, share, relative, scale, usual, target=-3.0):
    ch, ct = v.high_sum, v.top_sum
    active = np.flatnonzero(share > 1e-4)
    sa, ra, ca, ua = share[active], relative[active], scale[active], usual[active]
    lo, hi = -45.0, 20.0
    w = np.ones(v.n)
    for _ in range(14):
        T = 0.5 * (lo + hi)
        w[active] = 10 ** (-0.1 * sa * law(ra, ca, T, ua))
        wh = cum(v.high * w)
        d = np.mean(db((wh[v.e] - wh[v.s]) / (ch[v.e] - ch[v.s])))
        lo, hi = (T, hi) if d < target else (lo, T)
    wt = cum(v.top * w)
    each = lambda cw, cx, a, b: db((cw[b] - cw[a] + 1e-15) / (cx[b] - cx[a] + 1e-15))
    m = lambda *q: float(np.mean(each(*q)))
    first, rest = each(wt, ct, v.s, v.s + 10), each(wt, ct, np.minimum(v.s + 20, v.e - 1), v.e)
    out = {"threshold": T, "sibilants": d, "first10": float(np.mean(first)), "body": float(np.mean(rest)), "start": float(np.sqrt(np.mean((first - rest) ** 2))),
           "before": m(wt, ct, v.s - 10 - EARLY, v.s - EARLY)}
    for name, (a, b) in v.others.items():
        out[name] = m(wh, ch, a, b)
    # Evenness inside each voice: distance of every sibilant from the vowels around it.
    after = db((wh[v.e] - wh[v.s]) / (v.e - v.s)) - v.around
    voices_, count = np.unique(v.who, return_counts=True)
    big = count >= min(20, count.max())
    out["spread"] = float(np.average([np.ptp(np.percentile(after[v.who == i], [10, 90])) for i in voices_[big]], weights=count[big]))
    out["n"] = int(v.s.size)
    return out


def ideal(v):
    """The same rules with the truth in place of a network."""
    on = v.since >= 0
    level = np.full(v.n, -60.0)
    a, b = np.flatnonzero(v.since == 0), None
    b = np.minimum(a + v.left[a] + 1, v.n)
    for i, j in zip(a, b):
        level[i:j] = db((v.high_sum[j] - v.high_sum[i]) / (j - i)) - v.voice[i]
    return judge(v, on.astype(float), level, np.full(v.n, 0.35), np.full(v.n, np.median(level[on])))


def answers(net, pools, k, seconds=900):
    """Outputs of the head of lag k on every pool, and the line that turns its logit into log-odds."""
    device = next(net.parameters()).device
    o = {pool: evaluate.outputs(net, voices(pool, seconds).x.to(device), net.lags.index(k)).cpu().numpy() for pool in pools}
    return o, calibrate({pool: o[pool][:, 0] for pool in pools}, seconds)


def calibrate(logit, seconds):
    """The line for the logits (pool -> one per instant) of one lag, from every instant whose class is known."""
    known = {p: (v.cls >= 0) & (v.cls != 6) & (v.left != 0) for p in logit for v in (voices(p, seconds),)}
    return calibration(np.concatenate([logit[p][known[p]] for p in logit]).astype(np.float64), np.concatenate([voices(p, seconds).on[known[p]] for p in logit]))


def lines(net, pools, seconds=900):
    """The calibration of every lag, in one pass over the recordings."""
    device = next(net.parameters()).device
    o = {p: evaluate.logits(net, voices(p, seconds).x.to(device)).cpu().numpy() for p in pools}
    return [calibrate({p: o[p][:, i] for p in pools}, seconds) for i in range(len(net.lags))]


def calibration(logit, on, steps=12):
    """Logistic regression with one variable (Platt 1999): (slope, offset)."""
    w = np.array([1.0, 0.0])
    x = np.stack([logit, np.ones_like(logit)], 1)
    for _ in range(steps):
        p = 1 / (1 + np.exp(-np.clip(x @ w, -40, 40)))
        h = (x * (p * (1 - p))[:, None]).T @ x + 1e-6 * np.eye(2)
        w = w + np.linalg.solve(h, x.T @ (on - p))
    # A network at its beginning knows nothing, and a line through nothing means nothing.
    return (float(w[0]), float(w[1])) if np.isfinite(w).all() and 0.3 < w[0] < 5.0 and abs(w[1]) < 5.0 else (1.0, 0.0)


def reports(net, pools, k, seconds=900):
    o, line_ = answers(net, pools, k, seconds)
    return {pool: report(voices(pool, seconds), o[pool], k + net.future, line_) for pool in pools}      # the studio network has heard that much more


def report(v, o, k, line_=(1.0, 0.0)):
    share, relative, scale, usual = engine(v, o, k, line_)
    r = judge(v, share, relative, scale, usual)
    r["slope"], r["offset"] = line_
    p = 1 / (1 + np.exp(-np.clip(line_[0] * o[:, 0] + line_[1], -40, 40)))
    for t in (0, 5, 10):
        r[f"p@{t}"] = float(np.mean(p[np.minimum(v.s + t, v.e - 1)]))
    truth = db((v.high_sum[v.e] - v.high_sum[v.s]) / (v.e - v.s))
    for t in (0, 10, 30):
        at = np.minimum(v.s + t, v.e - 1)
        r[f"level@{t}"] = float(np.sqrt(np.mean((relative[at] + v.voice[np.clip(at + k, 0, v.n - 1)] - truth) ** 2)))
    near = (v.since >= 0) & (np.minimum(v.since, v.left) < 2)
    t, z = (v.cls == 0) & ~near, (v.cls > 0) & (v.cls != 6) & ~v.on
    tp, fn, fp = np.sum(p[t] > 0.5), np.sum(p[t] <= 0.5), np.sum(p[z] > 0.5)
    r["f1"] = float(2 * tp / max(1, 2 * tp + fn + fp))
    return r


def line(r):
    tail = (f" | p 0/5/10 ms {r['p@0']:.2f} {r['p@5']:.2f} {r['p@10']:.2f} | level error {r['level@0']:.1f} {r['level@10']:.1f} {r['level@30']:.1f} | F1 {r['f1']:.3f}"
            f" | logit x {r['slope']:.2f} {r['offset']:+.2f}") if "f1" in r else ""
    return (f"first10 {r['first10']:+.2f} body {r['body']:+.2f} start {r['start']:.2f} before {r['before']:+.2f} | bursts {r['bursts']:+.3f} soft {r['soft']:+.3f} vowels {r['vowels']:+.3f} | spread {r['spread']:.2f}" + tail)


def score(rows):
    """Smaller is better. One tenth is worth: 0.1 dB between the first 10 ms of a sibilant and the rest of it (rms over the
    sibilants), 0.02 dB on bursts or vowels, 0.05 dB on soft fricatives, half a dB of the 10 ms of vowel that end just before the
    noise begins to rise, half a dB of evenness. A network that cannot take 3 dB from the sibilants at any threshold does no harm
    because it does nothing: it is no candidate. Until the official training of 2026-12-25 the mean of the first 10 ms stood in the
    first place: it went on praising a network for starts that lost more than the rest, and chose an older one than the best."""
    rows = list(rows)
    return float(np.average([r["start"] - 5 * (r["bursts"] + r["vowels"]) - 2 * r["soft"] - 0.2 * r["before"] + 0.2 * r["spread"] + 3 * max(0.0, r["sibilants"] + 2.9)
                             for r in rows], weights=[r["n"] for r in rows]))


def tune(net, pools, k, seconds):
    """The score over the caution, the cost exponent and the strength of the doubt after an attack."""
    o, line_ = answers(net, pools, k, seconds)
    print(f"lag {k:+d}, logit x {line_[0]:.2f} {line_[1]:+.2f}: score (first 10 ms | bursts) for every caution (rows), exponent and doubt (columns)")
    columns = [(4 / 3, 0.0), (4 / 3, 3.0), (4 / 3, 6.0), (1.2, 0.0), (1.6, 0.0), (2.0, 0.0)]
    print("        " + "".join(f"{f'q {q:.2f}, doubt {d:.0f}':^24s}" for q, d in columns))
    for c in (0.0, -0.8, -1.6, -2.4, -3.2, -4.0):
        cells = []
        for q, d in columns:
            rows = [judge(v, *engine(v, o[pool], k + net.future, line_, c, d, q)) for pool in pools for v in (voices(pool, seconds),)]
            n = [r["n"] for r in rows]
            cells.append(f"{score(rows):7.3f} ({np.average([r['first10'] for r in rows], weights=n):+.2f} {np.average([r['bursts'] for r in rows], weights=n):+.3f})")
        print(f"{c:+5.1f}   " + "  ".join(f"{t:22s}" for t in cells), flush=True)


def main():
    from .train import load
    p = argparse.ArgumentParser()
    p.add_argument("names", nargs="+")
    p.add_argument("--lags", type=int, nargs="*", default=[3, -1, 13])
    p.add_argument("--seconds", type=int, default=900)
    p.add_argument("--pools", nargs="*", default=["ptdb.valid", "vctk.valid"])
    p.add_argument("--tune", action="store_true")
    p.add_argument("--voice", action="store_true", help="how far the level of the voice is from the vowels around the sibilants")
    a = p.parse_args()
    torch.set_num_threads(3)
    for pool in a.pools:
        v = voices(pool, a.seconds)
        print(f"{pool:11s} ideal           {line(ideal(v))}", flush=True)
        if a.voice:
            print(f"{pool:11s} voice against the vowels around {v.s.size} sibilants: rms {np.std(v.voice[v.s] - v.around):.2f} dB (mean power), {np.std(v.r[v.s] - v.around):.2f} dB (mean of the dB)")
    for name in a.names:
        net = load(name)
        for k in [k for k in a.lags if k in net.lags] or list(net.lags):
            if a.tune:
                tune(net, a.pools, k, a.seconds)
                continue
            rows = reports(net, a.pools, k, a.seconds)
            for pool, r in rows.items():
                print(f"{pool:11s} {name[:10]:10s} {k:+3d}  {line(r)}", flush=True)
            print(f"{'':11s} {name[:10]:10s} {k:+3d}  score {score(rows.values()):.3f}", flush=True)


if __name__ == "__main__":
    main()
