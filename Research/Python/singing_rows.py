"""Detector features of real singing WITHOUT consonants: every "sibilant" here is a false alarm.

VocalSet (CC BY 4.0, local copy): scales, arpeggios and long tones on single vowels by 20 singers,
in many techniques (straight, vibrato, belt, breathy, vocal fry, forte, piano, ...). Lip trills,
inhaled tones, spoken text and song excerpts are left out.

    .venv\\Scripts\\python.exe Research\\Python\\singing_rows.py [--files 14]

Output: Research/Generated/vocalset_rows/<singer>.npz (local only): X, engine (class
probabilities of the model inside the renderer), technique id per row.
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd.audio import read_wav  # noqa: E402
from zd.features import classifier_input  # noqa: E402
from zd.render import ROOT, render  # noqa: E402

DATA = ROOT.parent / "ZYGOTE-TUNE" / "Research" / "Datasets" / "VocalSet" / "extracted" / "FULL"
ROWS = ROOT / "Research" / "Generated" / "vocalset_rows"
SKIP = {"lip_trill", "inhaled", "spoken"}
PROBS = ["p_sibilant", "p_nonsibilant", "p_voiced", "p_plosive", "p_breath", "p_silence"]
SINGERS = [f"female{i}" for i in range(1, 10)] + [f"male{i}" for i in range(1, 12)]


def files(singer, count):
    pool = sorted(p for kind in ("scales", "arpeggios", "long_tones") for p in (DATA / singer / kind).rglob("*.wav")
                  if not p.name.startswith("._") and p.parent.name not in SKIP)
    pick = np.random.default_rng(sum(map(ord, singer))).permutation(len(pool))[:count]
    return [pool[i] for i in sorted(pick)]


def rows(args):
    singer, count = args
    audio, tech, names, fs0 = [], [], [], None
    for p in files(singer, count):
        fs, x = read_wav(p)
        x = x if x.ndim == 1 else x[0]
        if fs0 is None:
            fs0 = fs
        if fs != fs0:
            continue
        audio.append(x[: int(20 * fs)] / (np.max(np.abs(x)) + 1e-9) * 0.5)
        names.append(f"{p.parent.parent.name}/{p.parent.name}")
        tech.append(np.full(audio[-1].size, len(names) - 1, np.int16))
    audio, tech = np.concatenate(audio), np.concatenate(tech)
    dec = int(round(0.004 * fs0))
    res = render(audio, fs0, {"range": 0.0}, decimation=dec)
    cols = {n: res.telemetry[:, k].astype(np.float64) for k, n in enumerate(res.columns)}
    t = np.minimum((np.arange(res.telemetry.shape[0]) + 1) * dec - 1, tech.size - 1)
    np.savez(ROWS / f"{singer}.npz", X=classifier_input(cols).astype(np.float32), engine=np.stack([cols[p] for p in PROBS], 1).astype(np.float32),
             tech=tech[t], names=np.array(names), seconds=audio.size / fs0)
    return audio.size / fs0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--files", type=int, default=14)
    a = ap.parse_args()
    ROWS.mkdir(parents=True, exist_ok=True)
    t = time.time()
    with ProcessPoolExecutor(5) as pool:
        s = list(pool.map(rows, [(x, a.files) for x in SINGERS]))
    print(f"{len(s)} singers, {sum(s) / 60:.1f} minutes, {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
