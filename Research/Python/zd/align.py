"""Forced alignment of known sentence texts: where each phone of a PTDB-TUG sentence is.

Method: monophone hidden Markov models (3 states per phone, 2 for closures, releases and flaps, one
for silence) with diagonal Gaussian mixtures over MFCC + delta + delta-delta at a 5 ms step, trained
by Viterbi re-estimation directly on the dataset. The start is a hand-set broad-class model on two
levels (below 1 kHz, above 3 kHz), not a uniform split. Every sentence becomes a small network with
the dictionary's alternative pronunciations, optional pauses between words, optional stop releases
and flaps; the Viterbi path chooses among them.

The laryngograph channel is NOT used here: it stays an independent check of the labels
(check_alignment.py). Everything runs on NumPy; no pretrained model is involved.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy import signal

from . import lexicon as LX

HOP_S = 0.005
WIN_S = 0.020
NFFT = 1024
NMEL = 36
NCEP = 15
DIM = 3 * NCEP

NSTATES = {u: 3 for u in LX.UNITS}
NSTATES.update({u: 2 for u in LX.STOPS | {"cl", "vcl", "DX", "TR", "DR"}})
NSTATES["SIL"] = 1
FIRST = {}
_n = 0
for _u in LX.UNITS:
    FIRST[_u] = _n
    _n += NSTATES[_u]
NUM_STATES = _n
STATE_UNIT = [u for u in LX.UNITS for _ in range(NSTATES[u])]


# ------------------------------------------------------------------ features
_cache = {}


def _mel_bank(fs):
    if fs in _cache:
        return _cache[fs]
    mel = lambda f: 2595.0 * np.log10(1.0 + f / 700.0)
    inv = lambda m: 700.0 * (10.0 ** (m / 2595.0) - 1.0)
    edges = inv(np.linspace(mel(80.0), mel(16000.0), NMEL + 2))
    f = np.fft.rfftfreq(NFFT, 1.0 / fs)
    bank = np.zeros((NMEL, f.size), np.float32)
    for k in range(NMEL):
        a, b, c = edges[k], edges[k + 1], edges[k + 2]
        bank[k] = np.maximum(0.0, np.minimum((f - a) / (b - a), (c - f) / (c - b)))
        bank[k] /= bank[k].sum() + 1e-12
    n = np.arange(NMEL)
    dct = np.array([np.cos(np.pi * q * (n + 0.5) / NMEL) for q in range(NCEP)], np.float32) * np.sqrt(2.0 / NMEL)
    _cache[fs] = (bank, dct, f)
    return _cache[fs]


def _delta(c, w=3):
    p = np.pad(c, ((w, w), (0, 0)), mode="edge")
    num = sum(k * (p[w + k: p.shape[0] - w + k] - p[w - k: p.shape[0] - w - k]) for k in range(1, w + 1))
    return num / (2.0 * sum(k * k for k in range(1, w + 1)))


def features(x, fs):
    """(frames, DIM) MFCC + deltas and (frames, 2) band levels in dB; frame t is centred at
    frame_time(t)."""
    hop, win = int(round(HOP_S * fs)), int(round(WIN_S * fs))
    bank, dct, f = _mel_bank(fs)
    x = np.append(x[0], x[1:] - 0.97 * x[:-1]).astype(np.float32)
    n = 1 + max(0, (x.size - win) // hop)
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    P = np.abs(np.fft.rfft(x[idx] * np.hamming(win).astype(np.float32), NFFT, axis=1)).astype(np.float32) ** 2
    cep = np.log(P @ bank.T + 1e-10) @ dct.T
    d = _delta(cep)
    lev = np.stack([10 * np.log10(P[:, (f >= 100) & (f < 1000)].mean(1) + 1e-12),
                    10 * np.log10(P[:, (f >= 3000) & (f < 16000)].mean(1) + 1e-12)], axis=1)
    return np.concatenate([cep, d, _delta(d)], axis=1).astype(np.float32), lev.astype(np.float32)


def frame_time(t):
    return np.asarray(t) * HOP_S + 0.5 * WIN_S


def boundary_time(t):
    """Time of the boundary between frames t - 1 and t."""
    return np.asarray(t) * HOP_S + 0.5 * WIN_S - 0.5 * HOP_S


# ------------------------------------------------------------------ sentence network
@dataclass
class Network:
    state: np.ndarray        # global state id of every network state
    seg: np.ndarray          # phone instance of every network state
    preds: np.ndarray        # (S, K) predecessors, padded with S (a dead state); column 0 = self
    pen: np.ndarray          # (S, K) penalties of the arcs (without the transition probabilities)
    start: np.ndarray        # may start here
    end: np.ndarray          # may end here
    units: list = field(default_factory=list)   # per phone instance: (unit, tag, word index)
    words: list = field(default_factory=list)


PAUSE_PENALTY = -2.0        # entering an optional pause between words
BREATH_PENALTY = -2.0       # entering a breath or mouth noise inside a pause
VARIANT_PENALTY = -0.5      # skipping a release, choosing a flap


def _slots(phones, next_first):
    """Alternatives for every phone of a pronunciation: list of [(unit, optional, tag), ...]."""
    out = []
    n = len(phones)
    for i, p in enumerate(phones):
        nxt = phones[i + 1] if i + 1 < n else None
        prev = phones[i - 1] if i else None
        follow = nxt if nxt is not None else next_first
        if p in LX.STOPS:
            c = "cl" if p in LX.VOICELESS_STOPS else "vcl"
            rel, tag = p, ""
            if p in ("T", "D") and nxt == "R":
                rel, tag = p + "R", "affricated"
            elif p in ("T", "D") and follow == "Y":
                tag = "before Y"
            alts = [[(c, False, ""), (rel, nxt != "R", tag)]]
            if p in ("T", "D") and prev in LX.VOWELS | {"R", "N"} and follow in LX.VOWELS:
                alts.append([("DX", False, "")])
            out.append(alts)
        elif p in ("CH", "JH"):
            out.append([[("cl" if p == "CH" else "vcl", False, ""), (p, False, "")]])
        else:
            out.append([[(p, False, "before Y" if p == "HH" and nxt == "Y" else "")]])
    return out


def build_network(text) -> Network:
    d = LX.cmudict()
    ws = LX.words(text)
    prons = [d[w] for w in ws]
    state, seg, arcs, start, units = [], [], [], [], []

    def add(unit, entries, tag, w):
        """Appends the states of one phone instance; returns its exit state."""
        units.append((unit, tag, w))
        for k in range(NSTATES[unit]):
            state.append(FIRST[unit] + k)
            seg.append(len(units) - 1)
            here = len(state) - 1
            start.append(k == 0 and any(e[0] == -1 for e in entries))
            arcs.append([(here, 0.0)] + ([(e, q) for e, q in entries if e >= 0] if k == 0 else [(here - 1, 0.0)]))
        return len(state) - 1

    def pause(entries):
        """Silence, then any number of (breath, silence); returns the exits."""
        s1 = add("SIL", entries, "", -1)
        first = len(state)
        b = add("BR", [(s1, BREATH_PENALTY)] + [(e, q + BREATH_PENALTY) for e, q in entries], "", -1)
        s2 = add("SIL", [(b, 0.0)], "", -1)
        arcs[first].append((s2, BREATH_PENALTY))
        return [(s1, 0.0), (b, 0.0), (s2, 0.0)]

    exits = pause([(-1, 0.0)])
    for w, variants in enumerate(prons):
        nexts = {v[0] for v in prons[w + 1]} if w + 1 < len(prons) else set()
        next_first = next((p for p in nexts if p in LX.VOWELS or p == "Y"), next(iter(nexts), None))
        word_exits = []
        for phones in variants:
            ex = list(exits)
            for alts in _slots(phones, next_first):
                new = []
                for alt_index, alt in enumerate(alts):
                    cur = [(e, q + (VARIANT_PENALTY if alt_index else 0.0)) for e, q in ex]
                    for unit, optional, tag in alt:
                        e = add(unit, cur, tag, w)
                        cur = ([(a, q + VARIANT_PENALTY) for a, q in cur] if optional else []) + [(e, 0.0)]
                    new += cur
                ex = new
            word_exits += ex
        exits = pause([(e, q + (PAUSE_PENALTY if w + 1 < len(prons) else 0.0)) for e, q in word_exits])
        if w + 1 < len(prons):
            exits += word_exits
    S = len(state)
    K = max(len(a) for a in arcs)
    preds = np.full((S, K), S, np.int32)
    pen = np.zeros((S, K), np.float32)
    for s, a in enumerate(arcs):
        for k, (e, q) in enumerate(a):
            preds[s, k], pen[s, k] = e, q
    end = np.zeros(S, bool)
    for e, _ in exits:
        end[e] = True
    return Network(np.array(state), np.array(seg), preds, pen, np.array(start), end, units, ws)


# ------------------------------------------------------------------ models
@dataclass
class Model:
    logw: np.ndarray         # (NUM_STATES, M)
    mean: np.ndarray         # (NUM_STATES, M, D)
    var: np.ndarray          # (NUM_STATES, M, D)
    stay: np.ndarray         # (NUM_STATES,) self-loop probability

    def loglik(self, X, states):
        """(T, S) log-likelihoods, best mixture component."""
        M, D = self.mean.shape[1:]
        iv = 1.0 / self.var[states]
        mu = self.mean[states]
        c = self.logw[states] - 0.5 * (D * np.log(2 * np.pi) + np.log(self.var[states]).sum(-1) + (mu * mu * iv).sum(-1))
        A = X @ (mu * iv).reshape(-1, D).T - 0.5 * ((X * X) @ iv.reshape(-1, D).T) + c.reshape(1, -1)
        return A.reshape(X.shape[0], states.size, M).max(-1)


# Start model: mean and spread of (level below 1 kHz, level above 3 kHz) in dB, re the speaker's 95th
# percentiles, or re the speaker's measured background noise where marked F.
BROAD = {
    "vowel": ((-8, "", 8), (-20, "", 9)), "sonorant": ((-12, "", 8), (-28, "", 7)), "sibilant": ((-35, "", 10), (-5, "", 7)),
    "nonsibilant": ((-38, "", 10), (10, "F", 6)), "weak voiced": ((-18, "", 8), (8, "F", 6)), "h": ((-25, "", 10), (9, "F", 6)),
    "BR": ((13, "F", 7), (10, "F", 6)), "release": ((-35, "", 10), (-15, "", 8)), "cl": ((8, "F", 7), (4, "F", 5)),
    "vcl": ((-28, "", 9), (2, "F", 5)), "DX": ((-18, "", 8), (8, "F", 7)), "SIL": ((3, "F", 5), (2, "F", 4)),
}
QUIET_DB = (10.0, 8.0)      # both levels within this much of the background ...
QUIET_FRAMES = 20           # ... for at least 100 ms: a pause, whatever the models say
QUIET_UNITS = {"SIL", "cl", "vcl"}
MAX_STAY = 0.92             # self-loop limit of every unit but the pause


def broad_class(u):
    if u in LX.VOWELS:
        return "vowel"
    if u in LX.SONORANTS:
        return "sonorant"
    if u in LX.SIBILANTS:
        return "sibilant"
    if u in LX.NONSIBILANTS:
        return {"V": "weak voiced", "DH": "weak voiced", "HH": "h"}.get(u, "nonsibilant")
    if u in LX.STOPS or u in ("TR", "DR"):
        return "release"
    return u


def broad_loglik(lev, states, noise):
    out = np.empty((lev.shape[0], states.size), np.float32)
    for k, s in enumerate(states):
        b = BROAD[broad_class(STATE_UNIT[s])]
        m = np.array([v[0] + (noise[i] if v[1] == "F" else 0.0) for i, v in enumerate(b)], np.float32)
        sd = np.array([v[2] for v in b], np.float32)
        out[:, k] = -0.5 * (((lev - m) / sd) ** 2).sum(1) - np.log(sd).sum()
    return out


def pause_penalty(lev, states, noise):
    """(T, S) penalties that keep every other phone out of evident pauses: without them the models of
    weak consonants (/h v dh/) learn the background noise and swallow the silence around them."""
    quiet = (lev[:, 0] < noise[0] + QUIET_DB[0]) & (lev[:, 1] < noise[1] + QUIET_DB[1])
    edges = np.flatnonzero(np.diff(np.concatenate([[0], quiet.astype(int), [0]])))
    mask = np.zeros(lev.shape[0], bool)
    for a, b in zip(edges[::2], edges[1::2]):
        if b - a >= QUIET_FRAMES:
            mask[a + 2: b - 2] = True
    other = np.array([STATE_UNIT[s] not in QUIET_UNITS for s in states])
    return -20.0 * (mask[:, None] & other[None, :]).astype(np.float32)


def viterbi(net: Network, ll, stay):
    """Best path (network state per frame) and its mean log-likelihood per frame."""
    T, S = ll.shape
    st = net.state
    leave = np.log(1.0 - stay)
    logp = net.pen + np.where(net.preds < S, np.append(leave[st], 0.0)[net.preds], -np.inf)
    logp[:, 0] = np.log(stay[st])
    logp = logp.astype(np.float32)
    bp = np.empty((T, S), np.int8)
    prev = np.full(S + 1, -np.inf, np.float32)
    prev[:S] = np.where(net.start, ll[0], -np.inf)
    rows = np.arange(S)
    preds = net.preds
    for t in range(1, T):
        cand = prev[preds] + logp
        k = cand.argmax(1)
        bp[t] = k
        prev[:S] = cand[rows, k] + ll[t]
    score = np.where(net.end, prev[:S], -np.inf)
    s = int(score.argmax())
    if not np.isfinite(score[s]):
        return None, -np.inf
    path = np.empty(T, np.int32)
    for t in range(T - 1, -1, -1):
        path[t] = s
        s = int(preds[s, bp[t, s]]) if t else s
    return path, float(score.max()) / T


def segments(net: Network, path):
    """[(unit, tag, word index, first frame, last frame + 1)] along the path."""
    seg = net.seg[path]
    cut = np.flatnonzero(np.diff(seg)) + 1
    a = np.concatenate([[0], cut])
    b = np.concatenate([cut, [seg.size]])
    return [(*net.units[seg[i]], int(i), int(j)) for i, j in zip(a, b)]


def accumulate(model, X, states, M):
    """Sufficient statistics of a state-labelled block of frames for a model with M components."""
    D = X.shape[1]
    n = np.zeros((NUM_STATES, M))
    m1 = np.zeros((NUM_STATES, M, D))
    m2 = np.zeros((NUM_STATES, M, D))
    order = np.argsort(states, kind="stable")
    ids, first = np.unique(states[order], return_index=True)
    for s, i, j in zip(ids, first, np.append(first[1:], states.size)):
        F = X[order[i:j]]
        if M == 1 or model is None:
            R = np.ones((F.shape[0], 1), np.float32)
        else:
            iv = 1.0 / model.var[s]
            L = model.logw[s] - 0.5 * (np.log(model.var[s]).sum(-1) + ((model.mean[s] ** 2) * iv).sum(-1)) \
                + F @ (model.mean[s] * iv).T - 0.5 * ((F * F) @ iv.T)
            L -= L.max(1, keepdims=True)
            R = np.exp(L)
            R /= R.sum(1, keepdims=True)
        n[s, : R.shape[1]] = R.sum(0)
        m1[s, : R.shape[1]] = R.T @ F
        m2[s, : R.shape[1]] = R.T @ (F * F)
    return n, m1, m2


def reestimate(stats, runs, prior: Model | None = None, tau=0.0, floor=0.02):
    """Maximum likelihood (or MAP with weight tau towards `prior`) update."""
    n, m1, m2 = stats
    if prior is not None:
        n = n + tau * np.exp(prior.logw)
        w = tau * np.exp(prior.logw)[..., None]
        m1 = m1 + w * prior.mean
        m2 = m2 + w * (prior.var + prior.mean ** 2)
    nn = np.maximum(n, 1e-6)[..., None]
    mean = m1 / nn
    var = np.maximum(m2 / nn - mean ** 2, floor)
    weak = n < 3.0
    mean[weak], var[weak] = 0.0, 1.0
    w = np.maximum(n, 1e-6)
    logw = np.log(w / w.sum(1, keepdims=True))
    logw[weak] = -30.0
    empty = weak.all(1)
    logw[empty, 0] = 0.0
    frames = n.sum(1)
    stay = np.clip(1.0 - runs / np.maximum(frames, 1.0), 0.05, MAX_STAY)
    stay[FIRST["SIL"]] = 0.99
    stay[FIRST["BR"]: FIRST["BR"] + NSTATES["BR"]] = 0.97
    return Model(logw.astype(np.float32), mean.astype(np.float32), var.astype(np.float32), stay)


def split(model: Model) -> Model:
    """Doubles the number of mixture components."""
    e = 0.2 * np.sqrt(model.var)
    return Model(np.concatenate([model.logw, model.logw], 1) - np.float32(np.log(2)),
                 np.concatenate([model.mean - e, model.mean + e], 1), np.concatenate([model.var, model.var], 1),
                 model.stay)


# ------------------------------------------------------------------ limits of the noises
FRICATED = LX.SIBILANTS | LX.NONSIBILANTS | LX.STOPS | {"TR", "DR"}
MIN_RISE_DB = 8.0


def hf_level(x, fs):
    """Level of the 3-16 kHz band every millisecond, 3 ms average (dB)."""
    y = signal.sosfilt(signal.butter(4, [3000.0, min(16000.0, 0.45 * fs)], "band", fs=fs, output="sos"), x)
    c = np.cumsum(np.concatenate([[0.0], y * y]))
    centre = (np.arange(int(1000 * x.size / fs)) * 1e-3 * fs).astype(int)
    h = int(0.0015 * fs)
    a, b = np.maximum(centre - h, 0), np.minimum(centre + h, x.size)
    return 10.0 * np.log10((c[b] - c[a]) / np.maximum(b - a, 1) + 1e-14)


def refine(segs, level):
    """Moves the limits of every fricative and release to where its noise starts and stops.

    The models place the start of a noise 20-35 ms early: their first state learns the transition
    from the vowel (the deltas look 15 ms ahead). Here a limit is the point where the high band
    passes half-way (in dB) between the level outside and the plateau inside the noise, at most
    15 dB below the plateau; limits without a clear step (under 8 dB) stay where they are.
    segs: [[unit, tag, word, start s, end s], ...], contiguous. Returns a refined copy."""
    out = [list(s) for s in segs]
    ms = lambda t: int(round(1000 * t))
    n = level.size

    def passes(i, j, thr):
        """Milliseconds in [i, j) that start 4 ms above thr."""
        i, j = max(i, 0), min(j, n - 4)
        up = level >= thr
        return [k for k in range(i, j) if up[k: k + 4].all()]

    for i, s in enumerate(out):
        if s[0] not in FRICATED:
            continue
        a, b = segs[i][3], segs[i][4]
        d = b - a
        core = level[ms(a + 0.3 * d): max(ms(b - 0.1 * d), ms(a + 0.3 * d) + 2)]
        if core.size == 0:
            continue
        plateau = np.percentile(core, 70)
        if i > 0:
            outside = level[max(ms(max(segs[i - 1][3], a - 0.030)), 0): ms(a) + 3]
            before = np.median(outside) if outside.size else plateau
            if plateau - before >= MIN_RISE_DB:
                first = max(ms(out[i - 1][3]) + 4, ms(a) - 15)
                hit = passes(first, min(ms(a) + 60, ms(a + 0.7 * d)), max(plateau - 15.0, 0.5 * (plateau + before)))
                if hit:
                    s[3] = out[i - 1][4] = 1e-3 * hit[0]
        if i + 1 < len(out):
            outside = level[max(ms(b) - 3, 0): ms(min(segs[i + 1][4], b + 0.030))]
            after = np.median(outside) if outside.size else plateau
            if plateau - after >= MIN_RISE_DB:
                hit = passes(max(ms(s[3]) + 4, ms(b - 0.6 * d)), min(ms(b) + 15, ms(segs[i + 1][4]) - 4),
                             max(plateau - 15.0, 0.5 * (plateau + after)))
                if hit:
                    s[4] = out[i + 1][3] = 1e-3 * (hit[-1] + 4)
    return [[u, t, w, round(a, 4), round(b, 4)] for u, t, w, a, b in out]
