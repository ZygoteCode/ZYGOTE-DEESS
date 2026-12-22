"""Runs the production DSP (zygote_render) on arrays and returns output, telemetry and info."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .audio import read_wav, write_wav

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_EXE = ROOT / "build" / "release" / "Tools" / "zygote_render.exe"


def exe() -> Path:
    p = Path(os.environ.get("ZYGOTE_RENDER", DEFAULT_EXE))
    if not p.exists():
        raise FileNotFoundError(f"zygote_render not found at {p}; build it with scripts/build.ps1")
    return p


@dataclass
class Result:
    fs: float
    output: np.ndarray            # (channels, samples), aligned (latency removed, zero padded)
    raw: np.ndarray               # unaligned output
    latency: int
    telemetry: np.ndarray | None  # (rows, columns)
    columns: list
    decimation: int

    def column(self, name, upsample=True, n=None):
        """Telemetry column; upsampled to the sample rate (zero-order hold) when requested.
        Telemetry rows describe the analysis timeline (input time)."""
        k = self.columns.index(name)
        v = self.telemetry[:, k].astype(np.float64)
        if not upsample:
            return v
        n = n or self.raw.shape[-1]
        idx = np.minimum(np.arange(n) // self.decimation, v.size - 1)
        return v[np.maximum(idx, 0)]


BASELINE_EXE = ROOT / "build" / "baseline_v0.1.0" / "zygote_render.exe"   # renderer built from tag v0.1.0


def render(x, fs, settings=None, sidechain=None, telemetry=True, decimation=48, block=256, learn=0.0, program=None) -> Result:
    """`program`: another renderer, e.g. BASELINE_EXE to compare with the released version. The input is followed
    by enough silence for the longest latency (300 ms), so the aligned output is complete to its last sample."""
    x = np.atleast_2d(np.asarray(x, dtype=np.float64))
    n = x.shape[1]
    x = np.pad(x, ((0, 0), (0, int(0.31 * fs))))
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        write_wav(d / "in.wav", x, fs)
        cmd = [str(program or exe()), str(d / "in.wav"), str(d / "out.wav"), "--block", str(block), "--info", str(d / "info.json")]
        if telemetry:
            cmd += ["--telemetry", str(d / "tel.npy"), "--decimation", str(decimation)]
        for k, v in (settings or {}).items():
            cmd += ["--set", f"{k}={float(v)}"]
        if sidechain is not None:
            sc = np.atleast_2d(sidechain)
            write_wav(d / "sc.wav", np.pad(sc, ((0, 0), (0, max(0, x.shape[1] - sc.shape[1])))), fs)
            cmd += ["--sidechain", str(d / "sc.wav")]
        if learn > 0:
            cmd += ["--learn", str(learn)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"{Path(cmd[0]).name} ended with {r.returncode & 0xFFFFFFFF:#x}: {(r.stderr or r.stdout).strip() or 'no message'} "
                               f"| {x.shape[0]} channels, {x.shape[1]} samples, {fs:.0f} Hz | {settings}")
        info = json.loads((d / "info.json").read_text())
        _, y = read_wav(d / "out.wav")
        y = np.atleast_2d(y)
        tel = np.load(d / "tel.npy") if telemetry else None
    lat = int(info["latency_samples"])
    aligned = np.zeros((y.shape[0], n))
    part = y[:, lat: lat + n]
    aligned[:, : part.shape[1]] = part
    if tel is not None:
        tel = tel[: n // decimation]
    return Result(fs, aligned, y[:, :n], lat, tel, info["telemetry_columns"], int(info["telemetry_decimation"]))
