"""Does the de-esser need oversampling? The aliasing its own gain can make, measured.

A gain that moves turns every frequency f of the voice into a band around f; what passes half the sample
rate folds back. The worst case is Wide Band, where one gain multiplies the whole signal. The gain itself
is read from the engine: the right channel is a constant, linked to the left one, so its output is the gain
sample by sample. The product at 48 kHz is then compared with the same product computed at 384 kHz and
brought back to 48 kHz; the difference is the aliasing, given against the processed signal.

    .venv\\Scripts\\python.exe Research\\Python\\measure_aliasing.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import corpus as C, ptdb as R  # noqa: E402
from zd.render import render  # noqa: E402

FS, UP = 48000.0, 8
WIDE = {"processing": 1, "mode": 4, "threshold": -24, "range": 20, "maxReduction": 24, "stereoLink": 100}
CASES = {"di serie (attacco adattivo, lookahead 5 ms)": {}, "Zero Latency": {"performance": 0},
         "Zero Latency, attacco e rilascio al minimo": {"performance": 0, "attack": 0.0, "release": 0.0, "adaptiveRelease": 0, "hold": 0}}


def ideal(x, g):
    """x * g at UP times the rate, band-limited, back at the original rate."""
    up = lambda v: signal.resample(v, v.size * UP)
    y = np.fft.rfft(up(x) * up(g))
    y = y[: x.size // 2 + 1] / UP
    return np.fft.irfft(y, x.size)


def main():
    s = R.TRAIN_SPEAKERS[0]
    st = R.stream(s, R.pick_sentences(s, 4, seed=5))
    voice = (0.1 * st.audio / np.sqrt(np.mean(st.audio[st.labels == C.VOWEL] ** 2)))[: 10 * 48000]
    t = np.arange(voice.size) / FS
    rng = np.random.default_rng(1)
    air = signal.sosfilt(signal.butter(8, 14000, "high", fs=FS, output="sos"), rng.standard_normal(voice.size)) * 0.02
    material = {"voce": voice, "voce + rumore 14–24 kHz": voice + air, "tono a 20 kHz": 0.1 * np.sin(2 * np.pi * 20000 * t)}
    print("| Impostazione | Escursione del guadagno | " + " | ".join(material) + " |\n" + "|---" * (2 + len(material)) + "|")
    for name, sets in CASES.items():
        y = render(np.stack([voice, np.full_like(voice, 0.1)]), FS, {**WIDE, **sets}, telemetry=False).output
        g = y[1] / 0.1
        g = g[: voice.size - 2000]
        cells = []
        for x in material.values():
            x = x[: g.size] * signal.windows.tukey(g.size, 0.02)
            p = x * g
            e = p - ideal(x, g)
            cells.append(f"{10 * np.log10(np.mean(e ** 2) / np.mean(p ** 2)):.0f} dB")
        print(f"| {name} | {20 * np.log10(g.max() / g.min()):.1f} dB | " + " | ".join(cells) + " |", flush=True)


if __name__ == "__main__":
    main()
