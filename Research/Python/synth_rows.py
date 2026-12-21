"""Detector features of the labelled synthetic corpus, cached for training and tests (parallel).

    .venv\\Scripts\\python.exe Research\\Python\\synth_rows.py

Same corpus, seeds, speakers and chains as the first fit (fit_classifier.corpus_rows): train seeds
1000-1191, test seeds 50000-50071. Output: Research/Generated/synth_rows/{train,test}.npz with rows
every 4 ms: X (classifier input), y (class), dist_ms (to the nearest label change), engine (class
probabilities of the model inside the renderer)."""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import corpus as C, ptdb as R  # noqa: E402
from zd.features import classifier_input  # noqa: E402
from zd.render import ROOT, render  # noqa: E402

ROWS = ROOT / "Research" / "Generated" / "synth_rows"
FS = 48000.0
DECIMATION = 192
PROBS = ["p_sibilant", "p_nonsibilant", "p_voiced", "p_plosive", "p_breath", "p_silence"]


def batch_rows(args):
    seeds, offset = args
    utts = []
    for s in seeds:
        rng = np.random.default_rng(int(s) + offset)
        singing = rng.random() < 0.2
        chain = C.Chain(mic=str(rng.choice(["flat", "condenser_bright", "dynamic", "vintage", "flat"])),
                        compress_db=float(rng.choice([0.0, 0.0, 6.0, 12.0])),
                        saturation=float(rng.choice([0.0, 0.0, 0.0, 0.4])),
                        noise_dbfs=float(rng.uniform(-80, -58)), level_dbfs=float(rng.uniform(-30, -14)))
        utts.append(C.synthesize(int(s), seconds=5.0, fs=FS, singing=singing, chain=chain))
    audio = np.concatenate([u.audio for u in utts])
    labels = np.concatenate([u.labels for u in utts])
    res = render(audio, FS, {"range": 0.0}, decimation=DECIMATION)
    cols = {n: res.telemetry[:, k].astype(np.float64) for k, n in enumerate(res.columns)}
    t = np.minimum((np.arange(res.telemetry.shape[0]) + 1) * DECIMATION - 1, labels.size - 1)
    return dict(X=classifier_input(cols).astype(np.float32), y=labels[t], dist_ms=(1000 * R.boundary_distance(labels, t) / FS).astype(np.float32),
                engine=np.stack([cols[p] for p in PROBS], 1).astype(np.float32))


def main():
    ROWS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with ProcessPoolExecutor(5) as pool:
        for name, first, count, offset in (("train", 1000, 192, 0), ("test", 50000, 72, 777)):
            seeds = np.arange(first, first + count)
            parts = list(pool.map(batch_rows, [(seeds[i: i + 12], offset) for i in range(0, count, 12)]))
            np.savez(ROWS / f"{name}.npz", **{k: np.concatenate([p[k] for p in parts]) for k in parts[0]})
            print(name, sum(p["y"].size for p in parts), "rows", f"{time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
