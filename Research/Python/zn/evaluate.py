"""A network over long recordings: what the studio network needs to label them and the judge to judge."""
from __future__ import annotations

import torch

from . import nets
from .data import FLOOR


def inputs(store, index):
    """What the network hears at some instants."""
    L = store.bands[index].float() / 2 + FLOOR
    r = store.voice[index].float() / 2 + FLOOR
    M = store.memory[index // 8].float() / 2.5 - 80.0
    return torch.cat([((L - r[:, None] + 25) / 20).clamp(-3, 3), ((M + 25) / 20).clamp(-3, 3), (store.trust[index // 8].float() / 255)[:, None]], 1)


def aligned(y, k):
    """Row m speaks about m - k: brings it to the instant it speaks about."""
    index = (torch.arange(y.shape[0], device=y.device) + k).clamp(0, y.shape[0] - 1)
    return y[index]


@torch.no_grad()
def logits(net, x):
    """The first output of every lag about every instant of a long recording: time x lags."""
    rows = torch.arange(len(net.lags), device=x.device) * nets.OUTPUTS
    y = passes(net, x, lambda h: torch.nn.functional.conv1d(h, net.heads.weight[rows], net.heads.bias[rows]).transpose(1, 2)[0])
    return torch.stack([aligned(y[:, i], k) for i, k in enumerate(net.lags)], 1)


@torch.no_grad()
def outputs(net, x, lag):
    """Outputs about every instant of a long recording, from the head of one lag (index)."""
    return aligned(passes(net, x, lambda h: net.answer(h, lag)[0]), net.lags[lag])


def passes(net, x, head, block=60000):
    """head(hidden) over a long recording, in overlapping blocks."""
    past, future = net.past, net.future
    parts = []
    for a in range(0, x.shape[0], block):
        i, j = max(0, a - past) // 8 * 8, min(x.shape[0], a + block + future)     # the blocks of a slow stack start at multiples of 8
        with torch.autocast(x.device.type, torch.float16, enabled=x.device.type == "cuda"):
            y = head(net.features(x[None, i:j]))
        parts.append(y[a - i: a - i + min(block, x.shape[0] - a)].float())
    return torch.cat(parts)
