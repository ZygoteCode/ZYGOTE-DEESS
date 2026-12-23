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

import functools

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


@functools.lru_cache(maxsize=16)
def constant(value, dtype, device):
    return torch.full((), value, dtype=dtype, device=device)


class Gated(torch.autograd.Function):
    """h + a g(b), or a g(b) without h; a and b are the two halves of the last dimension of y. The same numbers as from the single
    operations, forward and back, with less than half the work for a card: there every operation reads and writes the memory
    once, and that is what a narrow network spends its time on."""

    @staticmethod
    def forward(ctx, y, h=None):
        a, b = y.chunk(2, -1)
        size = b.abs().add_(1.0)
        g = torch.addcdiv(constant(0.5, y.dtype, y.device), b, size, value=0.5)
        ctx.save_for_backward(y, size, g)
        ctx.add = h is not None
        return torch.addcmul(h, a, g) if ctx.add else a * g

    @staticmethod
    def backward(ctx, grad):
        y, size, g = ctx.saved_tensors
        a, _ = y.chunk(2, -1)
        out = torch.empty_like(y)
        by_a, by_b = out.chunk(2, -1)
        torch.mul(grad, g, out=by_a)
        torch.addcdiv(constant(0.0, y.dtype, y.device), grad * a, size, value=0.5, out=by_b)
        by_b.div_(size)
        return out, grad if ctx.add else None


class Window(torch.autograd.Function):
    """The steps of a dilated window side by side: batch x time x channels -> batch x time x (channels x steps), step k as many
    milliseconds late as shifts[k] says (early if negative), zeros where there was nothing. One of the shifts is 0."""

    @staticmethod
    def parts(shifts, T):
        for k, s in enumerate(shifts):      # step, where it comes from, where it goes
            if abs(s) < T:
                yield k, slice(max(0, -s), T - max(0, s)), slice(max(0, s), T - max(0, -s))

    @staticmethod
    def forward(ctx, h, shifts):
        ctx.shifts = shifts
        T = h.shape[1]
        out = h.new_empty(*h.shape, len(shifts))
        for k, s in enumerate(shifts):
            out[:, slice(0, s) if s >= 0 else slice(max(0, T + s), T), :, k] = 0.0
        for k, source, goal in Window.parts(shifts, T):
            out[:, goal, :, k] = h[:, source]
        return out.flatten(2)

    @staticmethod
    def backward(ctx, grad):
        grad = grad.unflatten(2, (-1, len(ctx.shifts)))
        out = grad[..., ctx.shifts.index(0)].contiguous()
        for k, source, goal in Window.parts(ctx.shifts, grad.shape[1]):
            if ctx.shifts[k]:
                out[:, source] += grad[:, goal, :, k]
        return out, None


def dense(x, conv, norm):
    """A convolution and its normalisation as one product of matrices; x: batch x time x (channels x steps of the window), as
    Window lays them out. A card multiplies matrices with its tensor units and runs the convolution of a narrow signal in one
    dimension without them."""
    y = F.linear(x, conv.weight.flatten(1))
    return norm(y.flatten(0, 1)).unflatten(0, y.shape[:2])


class Layer(nn.Module):
    def __init__(self, width, kernel, dilation, ahead):
        super().__init__()
        self.kernel, self.dilation, self.ahead = kernel, dilation, ahead
        self.conv = nn.Conv1d(width, 2 * width, kernel, dilation=dilation, bias=False)
        self.norm = nn.BatchNorm1d(2 * width, momentum=0.02)

    def forward(self, h):
        window = Window.apply(h, tuple((self.kernel - 1 - k - self.ahead) * self.dilation for k in range(self.kernel)))
        return Gated.apply(dense(window, self.conv, self.norm), h)


class Stem(nn.Module):
    """One small detector of slopes and edges that looks at five neighbouring bands over three milliseconds and serves all the
    22 bands: what is learnt about the noise of one voice at 6 kHz holds for another one at 8 kHz. Every band has its own
    normalisation. Its maps go to the network beside the levels themselves."""
    BANDS, STEPS = 5, 3

    def __init__(self, maps):
        super().__init__()
        self.maps = maps
        self.conv = nn.Conv2d(1, 2 * maps, (self.BANDS, self.STEPS), bias=False)
        self.norm = nn.BatchNorm1d(2 * maps * BANDS, momentum=0.02)

    def forward(self, x):
        """x: batch x time x inputs -> batch x time x maps * bands (band after band)."""
        L = F.pad(x[..., :BANDS].transpose(1, 2)[:, None], (self.STEPS - 1, 0, self.BANDS // 2, self.BANDS // 2))
        y = self.conv(L).permute(0, 3, 2, 1).flatten(2)          # batch x time x (band, map)
        y = self.norm(y.flatten(0, 1)).unflatten(0, y.shape[:2])
        return Gated.apply(y.unflatten(2, (BANDS, -1))).flatten(2)


class TemporalNet(nn.Module):
    """dilations: one per layer at one step per millisecond; ahead: how many of the kernel - 1 steps of a layer look forward
    (0 = causal); maps: of the band detector in front, 0 for none.

    slow: {"rate", "width", "dilations"}, a second stack that takes one step every `rate` milliseconds, between the layers
    `dilations` and the layers `after`. Long memory does not need the detail of the millisecond: at a quarter of the steps it
    costs a quarter, and what is saved goes into width. It answers once per step with a scale and an addition for every fast
    channel and for each of the next `rate` milliseconds: the context tells the detail how to be read,

        h  <-  h (1 + s / (1 + |s|)) + a.

    A causal slow step is known when its last millisecond has been heard; a centred one serves its own milliseconds."""

    def __init__(self, width=40, kernel=3, dilations=(1, 2, 4, 8, 16, 32, 64, 128), ahead=0, hidden=64, lags=LAGS, slow=None, after=(), maps=0):
        super().__init__()
        self.config = dict(width=width, kernel=kernel, dilations=list(dilations), ahead=ahead, hidden=hidden, lags=list(lags), maps=maps)
        if slow:
            self.config.update(slow=dict(slow, dilations=list(slow["dilations"])), after=list(after))
        self.lags, self.ahead, self.slow = tuple(lags), ahead, slow
        self.stem = Stem(maps) if maps else None
        self.enter = nn.Conv1d(INPUTS + maps * BANDS, width, 1, bias=False)
        self.enter_norm = nn.BatchNorm1d(width, momentum=0.02)
        self.layers = nn.ModuleList(Layer(width, kernel, d, ahead) for d in dilations)
        if slow:
            r, w = slow["rate"], slow["width"]
            self.down = nn.Conv1d(width, 2 * w, r, stride=r, bias=False)
            self.down_norm = nn.BatchNorm1d(2 * w, momentum=0.02)
            self.slow_layers = nn.ModuleList(Layer(w, kernel, d, ahead) for d in slow["dilations"])
            self.up = nn.Conv1d(w, r * 2 * width, 1, bias=False)
            self.up_norm = nn.BatchNorm1d(r * 2 * width, momentum=0.02)
            self.after = nn.ModuleList(Layer(width, kernel, d, ahead) for d in after)
        self.leave = nn.Conv1d(width, 2 * hidden, 1, bias=False)
        self.leave_norm = nn.BatchNorm1d(2 * hidden, momentum=0.02)
        self.heads = nn.Conv1d(hidden, len(lags) * OUTPUTS, 1)
        nn.init.normal_(self.heads.weight, std=0.02)
        nn.init.zeros_(self.heads.bias)

    def _reach(self, steps):
        n = sum(steps(l) * l.dilation for l in self.layers)
        if self.slow:
            r = self.slow["rate"]
            n += r * sum(steps(l) * l.dilation for l in self.slow_layers) + sum(steps(l) * l.dilation for l in self.after)
        return n

    @property
    def future(self):
        """Milliseconds of future the stack itself uses."""
        return self._reach(lambda l: l.ahead) + (self.slow["rate"] - 1 if self.slow and self.ahead else 0)

    @property
    def past(self):
        return self._reach(lambda l: l.kernel - 1 - l.ahead) + (2 * self.slow["rate"] - 2 if self.slow else 0) + (Stem.STEPS - 1 if self.stem else 0)

    def features(self, x):
        """x: batch x time x inputs -> batch x time x hidden."""
        if self.stem:
            maps = self.stem(x)
            x = torch.cat([x.to(maps.dtype), maps], 2)
        h = dense(x, self.enter, self.enter_norm)
        for l in self.layers:
            h = l(h)
        if self.slow:
            r, T = self.slow["rate"], h.shape[1]
            blocks = F.pad(h, (0, 0, 0, -T % r)).unflatten(1, (-1, r)).transpose(2, 3).flatten(2)      # the r milliseconds of a slow step
            s = Gated.apply(dense(blocks, self.down, self.down_norm))
            for l in self.slow_layers:
                s = l(s)
            y = dense(s, self.up, self.up_norm).unflatten(2, (r, -1)).flatten(1, 2)     # one answer for each of the r milliseconds
            add, scale = (y if self.ahead else F.pad(y, (0, 0, r - 1, 0)))[:, :T].chunk(2, 2)
            h = h * (1.0 + F.softsign(scale)) + add
            for l in self.after:
                h = l(h)
        return Gated.apply(dense(h, self.leave, self.leave_norm))

    def answer(self, h, lags):
        """Heads of one lag (index) or of any rows of the outputs over hidden vectors: ... x hidden -> ... x outputs."""
        rows = slice(lags * OUTPUTS, (lags + 1) * OUTPUTS) if isinstance(lags, int) else lags
        return F.linear(h, self.heads.weight[rows, :, 0], self.heads.bias[rows])

    def forward(self, x, which=None):
        """which: indices of the lags wanted. Returns batch x time x lags x OUTPUTS."""
        h = self.features(x)
        return torch.stack([self.answer(h, i) for i in (range(len(self.lags)) if which is None else which)], 2)


def build(config):
    return TemporalNet(**config)


def live(width=40, slow=0, maps=0):
    """slow: width of the slow stack, 0 for the plain one."""
    if not slow:
        return TemporalNet(width=width, maps=maps)
    return TemporalNet(width=width, dilations=(1, 2, 4), slow={"rate": 4, "width": slow, "dilations": (1, 2, 4, 8, 16, 32)}, after=(1, 2, 4), maps=maps)


def studio(width=80, slow=0, maps=0):
    """Sees about 155 ms on both sides of the instant its single output speaks about."""
    if not slow:
        return TemporalNet(width=width, dilations=(1, 2, 4, 8, 16, 32, 64, 1, 2, 4, 8, 16), ahead=1, hidden=96, lags=(0,), maps=maps)
    return TemporalNet(width=width, dilations=(1, 2, 4), ahead=1, hidden=96, lags=(0,), slow={"rate": 4, "width": slow, "dilations": (1, 2, 4, 8, 16, 4)}, after=(1, 2, 4), maps=maps)


def count(net):
    return sum(p.numel() for p in net.parameters())


def operations(net):
    """Multiplications per millisecond in the plug-in (one lag), in the mean."""
    c = net.config
    w, k, h, m = c["width"], c["kernel"], c["hidden"], c.get("maps", 0)
    layer = lambda v: 2 * v * v * k + v
    n = (INPUTS + m * BANDS) * w + m * BANDS * (2 * Stem.BANDS * Stem.STEPS + 1) + (len(c["dilations"]) + len(c.get("after", ()))) * layer(w) + 2 * w * h + h + h * OUTPUTS
    if c.get("slow"):
        r, v = c["slow"]["rate"], c["slow"]["width"]
        n += (w * r * 2 * v + len(c["slow"]["dilations"]) * layer(v) + v * r * 2 * w) // r + w
    return n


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
