"""MUSDB18 7-second excerpts (SiSEC 2018, Zenodo 3270814, local copy only, never redistributed):
real songs with their stems, decoded once to WAV in Research/Generated/musdb_wav."""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np

from .audio import read_wav
from .render import ROOT

DATA = ROOT / "Research" / "Datasets" / "musdb18_7s"
CACHE = ROOT / "Research" / "Generated" / "musdb_wav"
FFMPEG = Path("C:/Program Files/FFMPEG/bin/ffmpeg.exe")
STEMS = ["mixture", "drums", "bass", "other", "vocals"]


def tracks(split):
    return sorted(p for p in (DATA / split).glob("*.stem.mp4"))


def load(track):
    """{stem: (2, n) float array}, fs. Decodes once, then reads the cache."""
    track = Path(track)
    out, fs = {}, None
    for k, stem in enumerate(STEMS):
        wav = CACHE / track.parent.name / (track.name.replace(".stem.mp4", "") + f".{stem}.wav")
        if not wav.exists():
            wav.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run([str(FFMPEG), "-v", "error", "-y", "-i", str(track), "-map", f"0:a:{k}", "-c:a", "pcm_f32le", str(wav)], check=True)
        fs, x = read_wav(wav)
        out[stem] = np.atleast_2d(x.T if x.ndim == 2 and x.shape[1] == 2 else x)
    return out, fs
