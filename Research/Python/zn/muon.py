"""Muon (Jordan 2024): the momentum of every weight matrix is replaced by the nearest semi-orthogonal matrix, found with
five Newton-Schulz steps, so that all directions of a layer learn at the same rate. For everything that is not a hidden
matrix, AdamW. Matrices of one shape are treated together, in 32 bits (Turing cards have no 16-bit "brain" floats), and the
optimiser never waits for the card: a step with a corrupt gradient is undone on the card itself."""
from __future__ import annotations

import torch


def orthogonal(x, steps=5):
    """Approximately U V^T of every matrix of a stack n x rows x columns."""
    a, b, c = 3.4445, -4.7750, 2.0315
    flip = x.shape[1] > x.shape[2]
    x = x.mT if flip else x
    x = x / (torch.linalg.vector_norm(x, dim=(1, 2), keepdim=True) + 1e-7)
    for _ in range(steps):
        y = x @ x.mT
        y = torch.baddbmm(y, y, y, beta=b, alpha=c)     # b y + c y y
        x = torch.baddbmm(x, y, x, beta=a)              # a x + (...) x
    return x.mT if flip else x


class Muon(torch.optim.Optimizer):
    _step_supports_amp_scaling = True   # GradScaler hands over found_inf as a tensor instead of asking the card

    def __init__(self, params, lr=0.08, momentum=0.95):
        super().__init__(params, dict(lr=lr, momentum=momentum))

    @torch.no_grad()
    def step(self):
        found = getattr(self, "found_inf", None)    # set by GradScaler.step()
        for group in self.param_groups:
            shapes = {}
            for p in group["params"]:
                if p.grad is not None:
                    shapes.setdefault(p.shape, []).append(p)
            for shape, ps in shapes.items():
                rows, cols = shape[0], shape[1:].numel()
                g = torch.stack([p.grad for p in ps]).flatten(2).float()
                w = torch.stack([p.data for p in ps]).flatten(2)
                m = self.state[ps[0]].setdefault("m", torch.zeros_like(g))
                new = group["momentum"] * m + g
                u = orthogonal(g + group["momentum"] * new) * max(1.0, rows / cols) ** 0.5
                # The layers are normalised, so only the direction of a weight matters: its length is fixed (each output has
                # unit norm on average), which makes the learning rate the angle of a step.
                v = w * (rows ** 0.5 / (torch.linalg.vector_norm(w, dim=(1, 2), keepdim=True) + 1e-7)) - group["lr"] * u
                if found is not None:
                    new, v = torch.where(found > 0, m, new), torch.where(found > 0, w, v)
                m.copy_(new)
                torch._foreach_copy_([p.data for p in ps], list(v.reshape(len(ps), *shape).unbind(0)))


def optimisers(net, lr=0.08, adam=3e-3, fused=False):
    layers = list(net.layers) + (list(net.slow_layers) + list(net.after) if net.slow else [])
    hidden = [l.conv.weight for l in layers] + [net.leave.weight] + ([net.down.weight, net.up.weight] if net.slow else [])
    ids = {id(p) for p in hidden}
    rest = [p for p in net.parameters() if id(p) not in ids]
    return [Muon(hidden, lr), torch.optim.AdamW([{"params": [p for p in rest if p.dim() > 1], "weight_decay": 0.01},
                                                 {"params": [p for p in rest if p.dim() <= 1], "weight_decay": 0.0}], adam, (0.9, 0.98), fused=fused)]
