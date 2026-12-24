"""Writes a trained network as C++ source for the plug-in, with a test that the plug-in computes the same.

    python -m zn.export live studio          (from Research/Python, after training)

Source/Engine/ZNSE/Models/<Name>Net.cpp   the weights: batch normalisation folded into the matrices, 16 bits per weight
                                          with one scale per row
Tests/Unit/NeuralGolden.h                 outputs of the exported weights in PyTorch for a reproducible input"""
from __future__ import annotations

import argparse
import datetime
import re
import struct

import numpy as np
import torch

from . import judge, nets
from .data import ROOT
from .train import VALID, load

MODELS = ROOT / "Source" / "Engine" / "ZNSE" / "Models"
GOLDEN = ROOT / "Tests" / "Unit" / "NeuralGolden.h"


def folded(conv, norm):
    """Matrix rows x (inputs of the oldest step, ..., inputs of the newest step) and bias of a convolution + normalisation."""
    g = norm.weight.detach() / torch.sqrt(norm.running_var + norm.eps)
    w = conv.weight.detach() * g[:, None, None]              # rows x inputs x steps, step 0 = oldest
    b = norm.bias.detach() - norm.running_mean * g
    return w.permute(0, 2, 1).reshape(w.shape[0], -1).double().cpu().numpy(), b.double().cpu().numpy()


def quantised(w, b):
    scale = np.maximum(np.abs(w).max(1), 1e-12) / 32767.0
    scale = scale.astype(np.float32)
    q = np.clip(np.round(w / scale[:, None]), -32767, 32767).astype(np.int16)
    return q, scale, b.astype(np.float32)


@torch.no_grad()
def matrices(net):
    out = []
    if net.stem:
        # The detector is shared, its normalisation is not: one small matrix per band, rows = maps, columns = 3 ms x 5 bands.
        n, m = net.stem.norm, 2 * net.stem.maps
        g = (n.weight / torch.sqrt(n.running_var + n.eps)).reshape(nets.BANDS, m)
        bias = n.bias.reshape(nets.BANDS, m) - n.running_mean.reshape(nets.BANDS, m) * g
        w = net.stem.conv.weight[:, 0].permute(0, 2, 1).reshape(m, -1)         # maps x (step, band), the oldest step first
        out += [((w * g[b][:, None]).double().cpu().numpy(), bias[b].double().cpu().numpy()) for b in range(nets.BANDS)]
    out += [folded(net.enter, net.enter_norm)] + [folded(l.conv, l.norm) for l in net.layers]
    if net.slow:
        out += [folded(net.down, net.down_norm)] + [folded(l.conv, l.norm) for l in net.slow_layers]
        out += [folded(net.up, net.up_norm)] + [folded(l.conv, l.norm) for l in net.after]
    out += [folded(net.leave, net.leave_norm)]
    w, b = net.heads.weight.detach()[:, :, 0].double().cpu().numpy(), net.heads.bias.detach().double().cpu().numpy()
    n = nets.OUTPUTS
    return [quantised(*m) for m in out + [(w[i * n: i * n + n], b[i * n: i * n + n]) for i in range(len(net.lags))]]


def words(net):
    c = net.config
    slow, after = c.get("slow") or {"rate": 0, "width": 0, "dilations": []}, c.get("after", [])
    head = [0x334E535A, nets.INPUTS, c["width"], c["kernel"], c["ahead"], c["hidden"], nets.OUTPUTS, len(c["dilations"]), len(c["lags"]),
            slow["rate"], slow["width"], len(slow["dilations"]), len(after), c.get("maps", 0)]
    data = b"".join(struct.pack("<i", v) for v in head + list(c["dilations"]) + list(c["lags"]) + list(slow["dilations"]) + list(after))
    for q, scale, b in matrices(net):
        if q.shape[1] % 2:
            q = np.pad(q, ((0, 0), (0, 1)))
        for r in range(q.shape[0]):
            data += struct.pack("<ff", float(b[r]), float(scale[r])) + q[r].astype("<i2").tobytes()
    return np.frombuffer(data, "<u4")


def unpacked(data):
    """The counterpart of words(): configuration and matrices of a network, as the plug-in reads them."""
    v = data.astype("<i4")
    if v[0] != 0x334E535A:
        raise ValueError("not a ZSN3 network")
    inputs, width, kernel, ahead, hidden, outputs, layers, lags, rate, slow, slows, after, maps = (int(i) for i in v[1:14])
    at = 14

    def numbers(count):
        nonlocal at
        at += count
        return [int(i) for i in v[at - count: at]]

    c = dict(width=width, kernel=kernel, ahead=ahead, hidden=hidden, maps=maps, dilations=numbers(layers), lags=numbers(lags))
    if rate:
        c.update(slow={"rate": rate, "width": slow, "dilations": numbers(slows)}, after=numbers(after))
    shapes = [(2 * maps, nets.Stem.BANDS * nets.Stem.STEPS)] * (nets.BANDS if maps else 0) + [(width, inputs + maps * nets.BANDS)] + [(2 * width, kernel * width)] * layers
    if rate:
        shapes += [(2 * slow, rate * width)] + [(2 * slow, kernel * slow)] * slows + [(rate * 2 * width, slow)] + [(2 * width, kernel * width)] * after
    out = []
    for rows, columns in shapes + [(2 * hidden, width)] + [(outputs, hidden)] * lags:
        row = 2 + (columns + 1) // 2
        block = data[at: at + rows * row].reshape(rows, row)
        at += rows * row
        head = block[:, :2].copy().view("<f4")
        out.append((block[:, 2:].copy().view("<i2")[:, :columns], head[:, 1].copy(), head[:, 0].copy()))
    if at != data.size:
        raise ValueError("the file is longer or shorter than its network")
    return c, out


def shipped(role):
    """Configuration and matrices of the network the plug-in holds now (role: live or studio), from its source file."""
    text = (MODELS / f"{role.capitalize()}Net.cpp").read_text(encoding="ascii")
    return unpacked(np.array([int(h, 16) for h in re.findall(r"0x([0-9a-f]+)", text.split("] = {")[1])], "<u4"))


def with_exported_weights(net):
    """The same network computing with the weights as they are written."""
    return computing(net.config, matrices(net))


def computing(c, weights):
    """The network of configuration c with written weights, in 32-bit floats, one long pass."""
    m = [(torch.from_numpy((q.astype(np.float32) * s[:, None])), torch.from_numpy(b)) for q, s, b in weights]
    past = lambda h, n: torch.nn.functional.pad(h, (0, 0, n, 0))[: h.shape[0]]

    def run(x, lag=None):
        """x: time x inputs -> time x outputs, or time x lags x outputs; row t speaks about t - net.future - lag."""
        at = 0

        def dense(v):
            nonlocal at
            at += 1
            return v @ m[at - 1][0].T + m[at - 1][1]

        def stack(h, dilations):
            for d in dilations:
                a, b = dense(torch.cat([past(h, (c["kernel"] - 1 - k) * d) for k in range(c["kernel"])], 1)).chunk(2, 1)
                h = past(h, c["ahead"] * d) + a * nets.gate(b)
            return h

        if c.get("maps"):
            wide, steps = nets.Stem.BANDS, nets.Stem.STEPS
            L = torch.nn.functional.pad(x[:, :nets.BANDS], (wide // 2, wide // 2))
            seen = [past(L, steps - 1 - k) for k in range(steps)]
            maps = []
            for b in range(nets.BANDS):
                u, v = dense(torch.cat([s[:, b: b + wide] for s in seen], 1)).chunk(2, 1)
                maps.append(u * nets.gate(v))
            x = torch.cat([x, *maps], 1)
        h = stack(dense(x), c["dilations"])
        if c.get("slow"):
            r = c["slow"]["rate"]
            first = -sum(c["ahead"] * d for d in c["dilations"]) % r      # blocks start where they did in training
            g = torch.nn.functional.pad(h, (0, 0, first, 0))
            n = g.shape[0] // r * r
            u, v = dense(g[:n].reshape(n // r, -1)).chunk(2, 1)
            s = stack(u * nets.gate(v), c["slow"]["dilations"])
            held = dense(s).reshape(n, -1)                                 # one answer for each of the r milliseconds to come
            add, scale = past(torch.nn.functional.pad(held, (0, 0, 0, g.shape[0] - n)), r - 1)[first:].chunk(2, 1)
            wait = r * sum(c["ahead"] * d for d in c["slow"]["dilations"]) + r - 1 if c["ahead"] else 0
            h = stack(past(h, wait) * (1.0 + torch.nn.functional.softsign(scale)) + add, c["after"])
        a, b = dense(h).chunk(2, 1)
        h, heads = a * nets.gate(b), m[at:]
        return torch.stack([h @ w.T + b for w, b in heads], 1) if lag is None else h @ heads[lag][0].T + heads[lag][1]
    return run


def pseudo(frames, seed=1):
    """Reproducible input: a 32-bit linear congruential generator, slowly varying values."""
    v, out, state = seed, np.empty((frames, nets.INPUTS), np.float32), np.zeros(nets.INPUTS)
    for t in range(frames):
        for i in range(nets.INPUTS):
            v = (1664525 * v + 1013904223) & 0xFFFFFFFF
            state[i] += 0.2 * ((v >> 8) / 2 ** 23 - 1.0 - state[i])
            out[t, i] = np.float32(2.0 * state[i])
    return torch.from_numpy(out)


def write(name, net, note):
    w = words(net)
    MODELS.mkdir(parents=True, exist_ok=True)
    title = name.capitalize()
    text = ["// GENERATED by Research/Python/zn/export.py - do not edit by hand.", f"// {note}",
            '#include "Engine/ZNSE/Models/NeuralModels.h"', "", "namespace zygote::dsp::models", "{",
            f"const std::size_t k{title}NetWords = {w.size};", f"const std::uint32_t k{title}Net[{w.size}] = {{"]
    text += [",".join(f"0x{v:x}" for v in w[i: i + 24]) + "," for i in range(0, w.size, 24)]
    text += ["};", "} // namespace zygote::dsp::models", ""]
    (MODELS / f"{title}Net.cpp").write_text("\n".join(text), encoding="ascii", newline="\n")
    return w.size * 4


def toys():
    """Two tiny networks with random weights and every kind of layer, so that the test does not depend on what is shipped."""
    torch.manual_seed(5)
    out = []
    for name, net in (("Causal", nets.TemporalNet(width=6, dilations=(1, 3), hidden=5, lags=(-1, 4), slow={"rate": 4, "width": 9, "dilations": (1, 2, 5)}, after=(2,), maps=3)),
                      ("Centred", nets.TemporalNet(width=7, dilations=(1, 2), ahead=1, hidden=5, lags=(0,), slow={"rate": 4, "width": 6, "dilations": (1, 3)}, after=(1, 2)))):
        net.train()
        net(torch.randn(8, 400, nets.INPUTS))       # some statistics for the normalisation to fold
        net.eval()
        w = words(net)
        lag = len(net.lags) - 1
        with torch.no_grad():
            y = with_exported_weights(net)(pseudo(640), lag)
        out += [f"inline constexpr int k{name}Lag = {lag}, k{name}Delay = {net.future};", f"inline constexpr std::uint32_t k{name}Net[{w.size}] {{"]
        out += ["    " + ", ".join(f"0x{v:x}u" for v in w[i: i + 12]) + "," for i in range(0, w.size, 12)] + ["};"]
        out += [f"inline constexpr double k{name}[3][{nets.OUTPUTS}] {{"] + ["    { " + ", ".join(f"{v:.7g}" for v in y[t].tolist()) + " }," for t in (300, 511, 639)] + ["};"]
    return out


@torch.no_grad()
def calibrate(net, seconds=900):
    """Writes into the head of every lag the line that makes its first output the log-odds of a sibilant (judge.calibration)."""
    done = []
    for i, (k, (slope, offset)) in enumerate(zip(net.lags, judge.lines(net, VALID, seconds))):
        row = i * nets.OUTPUTS
        net.heads.weight[row] *= slope
        net.heads.bias[row] = slope * net.heads.bias[row] + offset
        done.append(f"{k:+d}: x {slope:.2f} {offset:+.2f}")
    print("calibration of the logit:", ", ".join(done), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("names", nargs="+")
    p.add_argument("--raw", action="store_true", help="without the calibration of the logit")
    p.add_argument("--seconds", type=int, default=600, help="of every validation pool, for the calibration")
    a = p.parse_args()
    golden = ["#pragma once", "// GENERATED by Research/Python/zn/export.py: outputs of the networks in PyTorch for the input of NeuralTests.cpp.", "",
              "#include <cstdint>", "", "namespace golden", "{", "inline constexpr int kFrames = 640;"] + toys()
    for n in a.names:
        net = load(n)
        if not a.raw:
            calibrate(net, a.seconds)
        saved = torch.load(ROOT / "Research" / "Generated" / "neural" / "runs" / n / "best.pt", map_location="cpu", weights_only=True)
        arg = saved["arguments"]
        note = (f"{n}: {nets.count(net)} parameters, {saved['step']} steps, budget {arg['minutes']} min, "
                f"written {datetime.date.today().isoformat()}. Voices: PTDB-TUG (ODbL), VCTK (CC BY 4.0), TSP, VocalSet (CC BY 4.0), LibriVox (public domain); sounds: DNS Challenge / Freesound, FSD50K (CC0 clips).")
        role = saved["config"]["ahead"] > 0 and "studio" or "live"
        size = write(role, net, note)
        x = pseudo(640)
        run = with_exported_weights(net)
        lag = 0 if role == "studio" else net.lags.index(3)
        with torch.no_grad():
            y = run(x, lag)
            exact = net(torch.nn.functional.pad(x, (0, 0, 0, net.future))[None], [lag])[0, :, 0]
        d = net.future      # row t of the exported network speaks about t - d; the first rows differ while the memory fills
        gap = float((y[2 * d:] - exact[d: 640 - d]).abs().max())
        print(f"{n} -> {role}: {size / 1024:.0f} kB; 16-bit weights against the trained ones: largest difference {gap:.4f}")
        rows = [y[t].tolist() for t in (300, 511, 639)]
        golden += [f"inline constexpr int k{role.capitalize()}Lag = {lag};", f"inline constexpr double k{role.capitalize()}[3][{nets.OUTPUTS}] {{"]
        golden += ["    { " + ", ".join(f"{v:.7g}" for v in r) + " }," for r in rows] + ["};"]
    GOLDEN.write_text("\n".join(golden + ["} // namespace golden", ""]), encoding="ascii", newline="\n")


if __name__ == "__main__":
    main()
