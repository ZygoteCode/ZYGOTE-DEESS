"""What a network is trained for: the smallest audible error of the de-esser that will use it, whatever its settings.

The network does not say how much to reduce. It says how likely it is that a sibilant sounds (p) and how loud that sibilant
is as a whole, as a logistic distribution (mu, s). For a threshold T the plug-in then takes

    R(T) = share(p) s ln(1 + exp((mu - T) / s)),    share(p) = sigmoid((logit p + CAUTION) / (Q - 1))

the expected excess of an uncertain level over T times the best share for a doubtful sibilant when an error of e dB costs
|e|^Q, and exp(-CAUTION) times as much where no sibilant sounds (SibilanceEstimate::presence). With the truth in hand it would
have been  R*(T) = max(0, level - T)  inside a sibilant and 0 outside.

Each answer is judged by the errors only it can make:

    decision   |R - R*|^Q over the thresholds teaches p. The level is taken as it is: if it could pay for a doubtful presence,
               it would come out too soft outside the sibilants and 1.1 to 1.6 dB too loud inside them
    excess     (s ln(1 + exp((mu - T) / s)) - max(0, level - T))^2 over the thresholds teaches the level. The square makes it
               proper: the answer with the smallest expected loss is the true expected excess, for every threshold, and the
               second derivative of that in T is the density of the level. With Q in place of 2 the cheapest scale would be
               half the true one
    level      the likelihood of the level

so that a network cannot win the score by guessing one setting."""
from __future__ import annotations

import math

import torch
import torch.nn.functional as F

from . import nets
from .data import EARLY, NONSIB, PLOSIVE, SILENCE

LOW, SPAN, POINTS = -28.0, 32.0, 6   # thresholds from -28 to 4 dB re the voice
Q = 4.0 / 3.0  # SibilanceEstimate::kCostExponent
CAUTION = -1.5  # on the raw logit, where the calibrated one (judge.calibration) meets SibilanceEstimate::kCaution
TOP = 12.0  # dB: reductions flatten towards this value (Range, and the guard that keeps a sibilant natural)
WEIGHTS = {"decision": 1.5, "presence": 3.0, "excess": 0.03, "level": 0.25, "spectrum": 0.5, "kind": 0.15, "share": 0.4}


def flat(x):
    return TOP * (1.0 - torch.exp(-x / TOP))


def audibility(target):
    """Weight of an instant: how loud the high band is there, where a wrong gain is heard, and more around the starts."""
    w = torch.exp(0.069 * (target["high"] + 12.0)).clamp(0.03, 1.6)   # 10 dB = a factor of two
    on, since = target["on"], target["since"]
    w = torch.where(on & (since < 14 + EARLY), 2.5 * w.clamp(min=0.5), w)
    k = target["cls"]
    w = torch.where(~on & (k == PLOSIVE), 3.0 * w, w)
    w = torch.where(~on & (k == NONSIB), 2.0 * w, w)
    # What comes just before a sibilant belongs to the sound before it.
    starts = (on & (since == 0)).float()
    soon = F.max_pool1d(F.pad(starts, (0, 12))[:, None], 13, 1)[:, 0] > 0
    return torch.where(soon & ~on, 1.6 * w, w)


def decision(logit, mu, s, presence, level):
    """Expected cost of the error of the reduction (dB) over the thresholds, and the squared error of the expected excess of a
    sibilant. The thresholds are a grid of six, shifted at random for every instant, which is unbiased and costs a third of a
    fine grid. presence: probability that a sibilant sounds; when the label itself is in doubt, the cheapest answer of the
    network is the logit of that doubt."""
    off = SPAN / POINTS * torch.rand_like(level)
    t = LOW + SPAN / POINTS * torch.arange(POINTS, device=level.device)
    true = torch.relu((level - off)[..., None] - t)
    excess = nets.expected_excess((mu - off)[..., None], s[..., None], t)
    want, given = flat(true), flat(excess.detach())
    have = torch.sigmoid((logit + CAUTION) / (Q - 1.0))[..., None] * given
    c = lambda e: ((e * e + 1e-4) ** (0.5 * Q)).mean(-1)
    return presence * c(have - want) + (1.0 - presence) * math.exp(-CAUTION) * c(have), (excess - true).square().mean(-1)


def losses(answers, target):
    """answers: for every lag (k, first, every, out): out, batch x n x OUTPUTS, was read at the newest instants m = first,
    first + every, ... and speaks about m - k. Neighbouring milliseconds teach nearly the same, so reading every few of them
    lets all the lags learn in every step for the price of three. All of them are judged together, in one operation: thirteen
    small ones would keep the card waiting for orders. Every lag counts the same, however often it is read: with the most used
    ones weighing more, a pilot network lost 0.25 dB of the first 10 ms at every latency (the others teach the common part well).

    target["soft"], if there: presence as a probability (label and studio network), instead of the label alone."""
    w_all = audibility(target)
    T = w_all.shape[1]
    o = torch.cat([out for _, _, _, out in answers], 1).float()
    about = torch.cat([torch.arange(first, T, every, device=o.device) - k for k, first, every, _ in answers])
    exists = (about >= 0) & (about < T)
    about = about.clamp(0, T - 1)
    g = lambda n: target[n][:, about]
    logit, a, b, spec_o, kind_o, share_o = o.split([1, 1, 1, nets.HIGH, 5, nets.HIGH], -1)
    logit, mu, s = logit[..., 0], 10.0 * a[..., 0] - 10.0, 0.35 + 3.0 * F.softplus(b[..., 0])
    judged = g("judged") & exists
    fair = torch.cat([torch.full((out.shape[1],), float(every), device=o.device) for _, _, every, out in answers])
    w = w_all[:, about] * judged * fair
    norm = w.sum().clamp(min=1.0)
    on, level = g("on"), g("level")
    presence = g("soft") if "soft" in target else on.float()
    # The level of a sibilant cut by the window is not known: only its presence is judged.
    whole = on & g("complete")
    ws = w * whole
    ns = ws.sum().clamp(min=1.0)
    cost, excess = decision(logit, mu, s, presence, level)
    z = (level - mu) / s
    spec = g("spectrum")
    near = torch.exp(-0.08 * (spec.amax(-1, keepdim=True) - spec))    # bands far below the strongest do not matter
    e = F.huber_loss((20.0 * spec_o - 25.0) / 10, spec.clamp(min=-70) / 10, reduction="none", delta=0.6)
    cls = g("cls")
    wk = w.clamp(min=0.1) * (judged & ~on & (cls >= NONSIB) & (cls <= SILENCE))
    return {
        "decision": (cost * w * (~on | whole)).sum() / norm,
        "presence": (F.binary_cross_entropy_with_logits(logit, presence, reduction="none") * w).sum() / norm,
        "excess": (excess * ws).sum() / ns,
        "level": ((torch.log(s) + F.softplus(z) + F.softplus(-z)) * ws).sum() / ns,
        "spectrum": ((e * near).sum(-1) / near.sum(-1) * ws).sum() / ns,
        "kind": (F.cross_entropy(kind_o.flatten(0, 1), (cls - 1).clamp(0, 4).flatten(), reduction="none") * wk.flatten()).sum() / wk.sum().clamp(min=1.0),
        "share": (F.binary_cross_entropy_with_logits(share_o, g("share"), reduction="none").mean(-1) * w).sum() / norm,
    }


def combine(parts):
    return sum(WEIGHTS[n] * v for n, v in parts.items())
