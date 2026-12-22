"""Detector rows of real music: the full mixes of the MUSDB18 training
songs (zd/musdb.py; the test songs are kept for validate_music.py). Nothing in them is a sibilant;
every frame is labelled by what it is: a sharp hit = plosive, other noise = non-sibilant fricative,
a pitched sound = vowel (voiced), nothing = silence. Cymbals and hi-hats are what a de-esser on a
bus or a master must leave alone.

    .venv\\Scripts\\python.exe Research\\Python\\music_rows.py

Output: Research/Generated/music_rows/<song>.npz (X, y), local only.
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import corpus as C, musdb as M  # noqa: E402
from zd.features import classifier_input  # noqa: E402
from zd.render import ROOT, render  # noqa: E402

ROWS = ROOT / "Research" / "Generated" / "music_rows"


def labels(cols):
    present = cols["snr_hf"] >= 6.0
    y = np.full(cols["snr_hf"].size, C.SILENCE)
    y[present] = C.NONSIB
    # a hit and the 12 ms after it are a transient, as a stop burst is
    hit = np.convolve((cols["onset"] >= 6.0).astype(float), np.ones(3), "full")[: cols["onset"].size] > 0
    y[present & hit] = C.PLOSIVE
    y[present & (cols["periodicity"] >= 0.6)] = C.VOWEL
    return y


def rows(track):
    """Rows of the full MIX, labelled with the help of the stems: a sibilant where the singer's stem
    holds one and dominates the high band, a hit or noise where the high band is the drums' and the
    singer has no sibilant within 20 ms, a pitched sound or silence where so; the rest is left out.
    So the detector learns the difference where it matters: inside a mix."""
    s, fs = M.load(track)
    dec = int(round(0.004 * fs))
    mix = render(s["mixture"], fs, {"range": 0.0}, decimation=dec)
    vox = render(s["vocals"], fs, {}, decimation=dec)
    cols = {n: mix.telemetry[:, k].astype(np.float64) for k, n in enumerate(mix.columns)}
    n = min(mix.telemetry.shape[0], vox.telemetry.shape[0])
    cols = {k: v[:n] for k, v in cols.items()}
    v_act = vox.telemetry[:n, vox.columns.index("event_active")] > 0.5
    v_p = vox.telemetry[:n, vox.columns.index("p_sibilant")]
    from scipy import signal
    hp = signal.butter(4, 2000.0, "high", fs=fs, output="sos")
    e = lambda x: np.convolve(signal.sosfilt(hp, x[0]) ** 2, np.ones(dec) / dec, "same")[::dec][:n]
    share = e(s["vocals"]) / (e(s["mixture"]) + 1e-12)
    near = np.convolve(v_act.astype(float), np.ones(11), "same") > 0          # a sung S within 20 ms
    present = cols["snr_hf"] >= 6.0
    hit = np.convolve((cols["onset"] >= 6.0).astype(float), np.ones(3), "full")[:n] > 0
    y = np.full(n, -1)
    y[~present] = C.SILENCE
    y[present & v_act & (v_p > 0.7) & (share > 0.5)] = C.SIB
    other = present & ~near & (share < 0.2)
    y[other] = C.NONSIB
    y[other & hit] = C.PLOSIVE
    y[other & (cols["periodicity"] >= 0.6)] = C.VOWEL
    keep = y >= 0
    name = Path(track).name.replace(".stem.mp4", "")
    np.savez(ROWS / f"{name}.npz", X=classifier_input(cols)[keep].astype(np.float32), y=y[keep].astype(np.int8))
    return int(keep.sum())


def main():
    ROWS.mkdir(parents=True, exist_ok=True)
    t = time.time()
    with ProcessPoolExecutor(6) as pool:
        n = list(pool.map(rows, M.tracks("train")))
    print(f"{len(n)} songs, {sum(n)} rows, {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
