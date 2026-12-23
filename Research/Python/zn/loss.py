"""What a network is trained for: the smallest audible error of the de-esser that will use it, whatever its settings.

The network does not say how much to reduce. It says how likely it is that a sibilant sounds (p) and how loud that sibilant
is as a whole, as a logistic distribution (mu, s). For a threshold T the plug-in then takes

    R(T) = share(p) s ln(1 + exp((mu - T) / s)),    share(p) = 1 / (1 + ((1 - p) / p)^(1 / (Q - 1)))

the expected excess of an uncertain level over T times the best share for a doubtful sibilant when an error of e dB costs
|e|^Q (SibilanceEstimate::presence). With the truth in hand it would have been  R*(T) = max(0, level - T)  inside a sibilant
and 0 outside. The loss is |R - R*|^Q summed over thresholds: a network that is right for every threshold knows the whole
distribution (the second derivative of the excess in T is its density), so the score cannot be won by guessing one setting."""
from __future__ import annotations

import torch
import torch.nn.functional as F

from . import nets
from .data import BREATH, NONSIB, PLOSIVE, SILENCE, VOWEL, shifted

THRESHOLDS = torch.arange(-28.0, 5.0, 2.0)
Q = 1.5
TOP = 12.0  # dB: reductions flatten towards this value (Range, and the guard that keeps a sibilant natural)


def flat(x):
    return TOP * (1.0 - torch.exp(-x / TOP))


def audibility(target):
    """Weight of an instant: how loud the high band is there, where a wrong gain is heard, and more around the starts."""
    w = torch.exp(0.069 * (target["high"] + 12.0)).clamp(0.03, 1.6)   # 10 dB = a factor of two
    on, since = target["on"], target["since"]
    w = torch.where(on & (since < 14), 2.5 * w.clamp(min=0.5), w)
    k = target["cls"]
    w = torch.where(~on & (k == PLOSIVE), 3.0 * w, w)
    w = torch.where(~on & (k == NONSIB), 2.0 * w, w)
    # The last 12 ms before a sibilant belong to the sound before it.
    starts = (on & (since == 0)).float()
    soon = F.max_pool1d(F.pad(starts, (0, 12))[:, None], 13, 1)[:, 0] > 0
    return torch.where(soon & ~on, 1.6 * w, w)


def decision(logit, mu, s, on, level, weight, thresholds):
    """Mean cost of the error of the reduction (dB) over the thresholds."""
    t = thresholds.to(mu.device)
    want = flat(torch.relu(level[..., None] - t)) * on[..., None]
    have = torch.sigmoid(logit / (Q - 1.0))[..., None] * flat(nets.expected_excess(mu[..., None], s[..., None], t))
    return (((have - want) ** 2 + 1e-4) ** (0.5 * Q)).mean(-1) * weight


def losses(out, target, lags):
    """out: batch x time x lags x OUTPUTS; the output of lag k at the newest instant m speaks about m - k. target["soft"], if
    there: presence as a probability, the label averaged with what the studio network heard."""
    names = ("decision", "presence", "level", "spectrum", "kind", "share")
    total = {n: out.new_zeros(()) for n in names}
    w_all = audibility(target)
    for j, k in enumerate(lags):
        o = out[:, :, j]
        g = lambda n: shifted(target[n], k)[0]
        inside = shifted(target["on"], k)[1]
        judged = g("judged") & inside
        w = shifted(w_all, k)[0] * judged
        norm = w.sum().clamp(min=1.0)
        on = g("on")
        logit = o[..., 0]
        mu, s = nets.level(o)
        level = g("level")
        # The level of a sibilant cut by the window is not known: only its presence is judged.
        sure = (~on | g("complete"))
        total["decision"] = total["decision"] + (decision(logit, mu, s, on.float(), level, w * sure, THRESHOLDS)).sum() / norm
        presence = g("soft") if "soft" in target else on.float()
        total["presence"] = total["presence"] + (F.binary_cross_entropy_with_logits(logit, presence, reduction="none") * w).sum() / norm
        ws = w * (on & g("complete"))
        ns = ws.sum().clamp(min=1.0)
        z = (level - mu) / s
        total["level"] = total["level"] + ((torch.log(s) + F.softplus(z) + F.softplus(-z)) * ws).sum() / ns
        spec = g("spectrum")
        near = torch.exp(-0.08 * (spec.amax(-1, keepdim=True) - spec))    # bands far below the strongest do not matter
        e = F.huber_loss(nets.spectrum(o) / 10, spec.clamp(min=-70) / 10, reduction="none", delta=0.6)
        total["spectrum"] = total["spectrum"] + ((e * near).sum(-1) / near.sum(-1) * ws).sum() / ns
        cls = g("cls")
        other = judged & ~on & (cls >= NONSIB) & (cls <= SILENCE)
        wk = w.clamp(min=0.1) * other
        total["kind"] = total["kind"] + (F.cross_entropy(o[..., nets.KIND].flatten(0, 1), (cls - 1).clamp(0, 4).flatten(), reduction="none")
                                         * wk.flatten()).sum() / wk.sum().clamp(min=1.0)
        share = g("share")
        total["share"] = total["share"] + (F.binary_cross_entropy_with_logits(o[..., nets.SHARE], share, reduction="none").mean(-1) * w).sum() / norm
    return {n: v / len(lags) for n, v in total.items()}


WEIGHTS = {"decision": 1.5, "presence": 1.5, "level": 0.25, "spectrum": 0.5, "kind": 0.15, "share": 0.4}


def combine(parts):
    return sum(WEIGHTS[n] * v for n, v in parts.items())
