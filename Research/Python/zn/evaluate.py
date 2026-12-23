"""A network over long recordings: what the studio network needs to label them and the judge to judge."""
from __future__ import annotations

import torch

from .data import FLOOR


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
        i, j = max(0, a - past) // 8 * 8, min(x.shape[0], a + block + future)     # the blocks of a slow stack start at multiples of 8
        with torch.autocast(x.device.type, torch.float16, enabled=x.device.type == "cuda"):
            y = net(x[None, i:j], [lag])[0, :, 0]
        parts.append(y[a - i: a - i + min(block, x.shape[0] - a)].float())
    y = torch.cat(parts)
    # Row m speaks about m - k: bring it to the instant it speaks about.
    index = (torch.arange(y.shape[0], device=y.device) + k).clamp(0, y.shape[0] - 1)
    return y[index]
