"""Muon (Jordan 2024): the momentum of every weight matrix is replaced by the nearest semi-orthogonal matrix, found with
five Newton-Schulz steps, so that all directions of a layer learn at the same rate. For everything that is not a hidden
matrix, AdamW."""
from __future__ import annotations

import torch


def orthogonal(g, steps=5):
    """Approximately U V^T of g = U S V^T."""
    a, b, c = 3.4445, -4.7750, 2.0315
    x = g.float()
    flip = x.shape[0] > x.shape[1]
    x = x.T if flip else x
    x = x / (x.norm() + 1e-7)
    for _ in range(steps):
        y = x @ x.T
        x = a * x + (b * y + c * y @ y) @ x
    return (x.T if flip else x).to(g.dtype)


class Muon(torch.optim.Optimizer):
    def __init__(self, params, lr=0.02, momentum=0.95):
        super().__init__(params, dict(lr=lr, momentum=momentum))

    @torch.no_grad()
    def step(self):
        for group in self.param_groups:
            for p in group["params"]:
                if p.grad is None:
                    continue
                s = self.state[p]
                if "m" not in s:
                    s["m"] = torch.zeros_like(p.grad)
                s["m"].mul_(group["momentum"]).add_(p.grad)
                g = p.grad + group["momentum"] * s["m"]
                # The layers are normalised, so only the direction of a weight matters: its length is fixed (each output
                # has unit norm on average), which makes the learning rate the angle of a step.
                p.mul_(p.shape[0] ** 0.5 / (p.norm() + 1e-7))
                p.add_(orthogonal(g.reshape(g.shape[0], -1)).reshape(g.shape), alpha=-group["lr"])


def optimisers(net, lr=0.05, adam=2e-3):
    hidden = [l.conv.weight for l in net.layers] + [net.leave.weight]
    ids = {id(p) for p in hidden}
    rest = [p for p in net.parameters() if id(p) not in ids]
    return [Muon(hidden, lr), torch.optim.AdamW([{"params": [p for p in rest if p.dim() > 1], "weight_decay": 0.01},
                                                 {"params": [p for p in rest if p.dim() <= 1], "weight_decay": 0.0}], adam, (0.9, 0.98))]
