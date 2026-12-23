"""Network of the ZNSE estimators. Every operation here has its counterpart in Source/Engine/ZNSE/TemporalNet.h.

A stack of dilated convolutions over time, one step per millisecond, with a rational gate:

    h  <-  h + a * g(b),     (a, b) = conv(h),     g(b) = (1 + b / (1 + |b|)) / 2

No recurrence: a whole recording is one parallel operation in training, a few ring buffers in the plug-in. The gate needs
no exponential, so the C++ gives the same numbers on every processor.

`ahead` of a layer moves its window into the future; the live network has none anywhere. What the live network says is
always about an instant k milliseconds before the newest one, with one set of output weights for each k (LAGS): the same
memory serves every lookahead of the plug-in, down to the millisecond that is only about to arrive (k = -1).
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

INPUTS = 33
BANDS, HIGH = 22, 10
LAGS = (-2, -1, 0, 1, 2, 3, 4, 6, 8, 10, 13, 18, 28)
# Outputs for one instant: logit of "a sibilant sounds", its level (location, log scale), its spectrum in 10 bands, the kind
# of sound when it is not a sibilant (5), share of every high band that belongs to the sibilant (10).
P, MU, SCALE, SPECTRUM, KIND, SHARE = slice(0, 1), slice(1, 2), slice(2, 3), slice(3, 13), slice(13, 18), slice(18, 28)
OUTPUTS = 28


def gate(b):
    return 0.5 + 0.5 * F.softsign(b)


class Layer(nn.Module):
    def __init__(self, width, kernel, dilation, ahead):
        super().__init__()
        self.kernel, self.dilation, self.ahead = kernel, dilation, ahead
        self.conv = nn.Conv1d(width, 2 * width, kernel, dilation=dilation, bias=False)
        self.norm = nn.BatchNorm1d(2 * width, momentum=0.02)

    def forward(self, h):
        future = self.ahead * self.dilation
        y = self.norm(self.conv(F.pad(h, ((self.kernel - 1) * self.dilation - future, future))))
        a, b = y.chunk(2, 1)
        return h + a * gate(b)


class TemporalNet(nn.Module):
    """dilations: one per layer; ahead: how many of the kernel - 1 steps of a layer look forward (0 = causal)."""

    def __init__(self, width=40, kernel=3, dilations=(1, 2, 4, 8, 16, 32, 64, 128), ahead=0, hidden=64, lags=LAGS):
        super().__init__()
        self.config = dict(width=width, kernel=kernel, dilations=list(dilations), ahead=ahead, hidden=hidden, lags=list(lags))
        self.lags = tuple(lags)
        self.enter = nn.Conv1d(INPUTS, width, 1, bias=False)
        self.enter_norm = nn.BatchNorm1d(width, momentum=0.02)
        self.layers = nn.ModuleList(Layer(width, kernel, d, ahead) for d in dilations)
        self.leave = nn.Conv1d(width, 2 * hidden, 1, bias=False)
        self.leave_norm = nn.BatchNorm1d(2 * hidden, momentum=0.02)
        self.heads = nn.Conv1d(hidden, len(lags) * OUTPUTS, 1)
        nn.init.normal_(self.heads.weight, std=0.02)
        nn.init.zeros_(self.heads.bias)

    @property
    def future(self):
        """Milliseconds of future the stack itself uses."""
        return sum(l.ahead * l.dilation for l in self.layers)

    @property
    def past(self):
        return sum((l.kernel - 1 - l.ahead) * l.dilation for l in self.layers)

    def features(self, x):
        """x: batch x time x inputs -> batch x hidden x time."""
        h = self.enter_norm(self.enter(x.transpose(1, 2)))
        for l in self.layers:
            h = l(h)
        a, b = self.leave_norm(self.leave(h)).chunk(2, 1)
        return a * gate(b)

    def forward(self, x, which=None):
        """which: indices of the lags wanted. Returns batch x time x lags x OUTPUTS."""
        h = self.features(x)
        if which is None:
            y = self.heads(h)
        else:
            rows = (torch.as_tensor(which, device=h.device)[:, None] * OUTPUTS + torch.arange(OUTPUTS, device=h.device)).flatten()
            y = F.conv1d(h, self.heads.weight[rows], self.heads.bias[rows])
        return y.transpose(1, 2).reshape(y.shape[0], y.shape[2], -1, OUTPUTS)


def build(config):
    return TemporalNet(**config)


def live(width=40):
    return TemporalNet(width=width)


def studio(width=80):
    """Sees 158 ms on both sides of the instant its single output speaks about."""
    return TemporalNet(width=width, dilations=(1, 2, 4, 8, 16, 32, 64, 1, 2, 4, 8, 16), ahead=1, hidden=96, lags=(0,))


def count(net):
    return sum(p.numel() for p in net.parameters())


def operations(net):
    """Multiplications per millisecond in the plug-in (one lag)."""
    c = net.config
    w, k, h = c["width"], c["kernel"], c["hidden"]
    return INPUTS * w + len(c["dilations"]) * (2 * w * w * k + w) + 2 * w * h + h + h * OUTPUTS


# ------------------------------------------------------------------ meaning of the outputs
def level(o):
    """Location (dB re the voice) and scale (dB) of the logistic distribution of the sibilant's level."""
    return 10.0 * o[..., 1] - 10.0, 0.35 + 3.0 * F.softplus(o[..., 2])


def spectrum(o):
    """Bands of the sibilant, dB re the voice."""
    return 20.0 * o[..., SPECTRUM] - 25.0


def expected_excess(mu, s, threshold):
    """E[max(0, L - T)] for a logistic level L: the reduction a hard threshold asks for when the level is uncertain."""
    return s * F.softplus((mu - threshold) / s)
