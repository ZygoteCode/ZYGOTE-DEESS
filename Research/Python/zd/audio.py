"""WAV I/O (float32) without third-party dependencies beyond NumPy/SciPy."""
from __future__ import annotations

import numpy as np
from scipy.io import wavfile


def write_wav(path, x, fs):
    x = np.asarray(x, dtype=np.float32)
    if x.ndim == 2 and x.shape[0] <= 2 and x.shape[0] < x.shape[1]:
        x = x.T
    wavfile.write(str(path), int(round(fs)), x)


def read_wav(path):
    fs, x = wavfile.read(str(path))
    x = np.asarray(x)
    if x.dtype == np.int16:
        x = x.astype(np.float64) / 32768.0
    elif x.dtype == np.int32:
        x = x.astype(np.float64) / 2147483648.0
    else:
        x = x.astype(np.float64)
    if x.ndim == 2:
        x = x.T
    return float(fs), x
