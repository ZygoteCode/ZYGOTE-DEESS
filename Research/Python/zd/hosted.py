"""Runs a VST3 plug-in offline through zygote_host (Tools/HostTool) on arrays, like zd.render does
for the ZYDA engine: output aligned by the latency the plug-in reports, plus that latency and the
time spent processing. Used for measurements at equal work against other de-essers."""
from __future__ import annotations

import json
import os
import re
import struct
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .audio import read_wav, write_wav
from .render import ROOT

HOST = ROOT / "build" / "release" / "Tools" / "zygote_host.exe"
JUCE_BASE64 = ".ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+"


@dataclass
class Hosted:
    output: np.ndarray   # (channels, samples), aligned with the input
    latency: int         # the delay measured on the audio (reported may differ: see `reported`)
    cpu: float           # processing time / audio time (one core)
    name: str
    reported: int = 0    # latency the plug-in reports to the host


def measured_delay(x, y, fs, max_delay=16384):
    """Delay of y against x, from the cross-correlation below 1 kHz, where a de-esser does not act."""
    from scipy import signal as sg
    sos = sg.butter(4, 1000.0, "low", fs=fs, output="sos")
    n = min(x.size, y.size, int(20 * fs))
    a, b = sg.sosfilt(sos, x[:n]), sg.sosfilt(sos, y[:n])
    c = sg.fftconvolve(b, a[::-1], mode="full")[n - 1: n - 1 + max_delay]
    return int(np.argmax(c))


def host_render(x, fs, plugin, type=None, sets=None, texts=None, state=None, block=512, timeout=900) -> Hosted:
    """sets: {parameter name: normalised value}; texts: {parameter name: text the plug-in parses};
    state: bytes for setStateInformation (applied before the parameters)."""
    x = np.atleast_2d(np.asarray(x, dtype=np.float64))
    if x.shape[0] == 1:
        x = np.vstack([x, x])   # every plug-in runs in stereo, both channels equal
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        write_wav(d / "in.wav", x, fs)
        cmd = [str(os.environ.get("ZYGOTE_HOST", HOST)), str(plugin), str(d / "in.wav"), str(d / "out.wav"), "--block", str(block), "--info", str(d / "info.json")]
        if type:
            cmd += ["--type", type]
        if state is not None:
            (d / "state.bin").write_bytes(state)
            cmd += ["--load-state", str(d / "state.bin")]
        for k, v in (sets or {}).items():
            cmd += ["--set", f"{k}={float(v):.9f}"]
        for k, v in (texts or {}).items():
            cmd += ["--text", f"{k}={v}"]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            raise RuntimeError(f"{Path(plugin).name}: {r.stderr.strip() or r.stdout.strip()}")
        info = json.loads((d / "info.json").read_text())
        _, y = read_wav(d / "out.wav")
    y = np.atleast_2d(y)
    reported = int(info["latency_samples"])
    lat = measured_delay(x[0], y[0], fs)   # some plug-ins report a latency that is not the real one
    out = np.zeros_like(x)
    m = min(x.shape[1], y.shape[1] - lat)
    out[:, :m] = y[:x.shape[0], lat: lat + m]
    return Hosted(out, lat, info["seconds_processing"] / max(1e-9, info["seconds_audio"]), info["name"], reported)


def _juce_base64(data: bytes) -> str:
    bits = []
    for byte in data:
        bits += [(byte >> k) & 1 for k in range(8)]
    while len(bits) % 6:
        bits.append(0)
    return f"{len(data)}." + "".join(JUCE_BASE64[sum(bits[i + k] << k for k in range(6))] for i in range(0, len(bits), 6))


def _juce_unbase64(text: str) -> bytes:
    size, enc = text.split(".", 1)
    bits = []
    for ch in enc:
        v = JUCE_BASE64.index(ch)
        bits += [(v >> k) & 1 for k in range(6)]
    out = bytearray(int(size))
    for i in range(int(size) * 8):
        if bits[i]:
            out[i // 8] |= 1 << (i % 8)
    return bytes(out)


def _vc2(xml: str) -> bytes:
    body = xml.encode("utf-8") + b"\x00"
    return b"VC2!" + struct.pack("<I", len(body)) + body


def airwindows_state(default_state: bytes, processor: str, params: dict) -> bytes:
    """State of Airwindows Consolidated running `processor` with awp_<i> values (0..1)."""
    outer = default_state[8:].split(b"\x00")[0].decode()
    m = re.search(r"<IComponent>([^<]*)</IComponent>", outer)
    inner = _juce_unbase64(m.group(1))
    end = inner.index(b"\x00", 8)
    xml = inner[8:end].decode()
    xml = re.sub(r'currentProcessorName="[^"]*"', f'currentProcessorName="{processor}"', xml)
    for k, v in params.items():
        xml = re.sub(rf'awp_{k}="[^"]*"', f'awp_{k}="{v:.9g}"', xml)
    new_inner = _vc2(xml)[:-0 or None] + inner[end + 1:]
    new_outer = outer.replace(m.group(1), _juce_base64(new_inner))
    return _vc2(new_outer)
