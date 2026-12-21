"""Detector features of real speech (PTDB-TUG) with their class labels, cached for training and tests.

Sentences are joined into streams of one speaker (the plugin's adaptive levels need continuous
input), sent through the production analysis (zygote_render telemetry), and every row gets the
class of the phone it falls in (zd/ptdb.py).

    .venv\\Scripts\\python.exe Research\\Python\\real_rows.py

Sets, in Research/Generated/ptdb_rows/ (local only, git-ignored):
  train_<speaker>   14 speakers; 60 % of the streams go through a random recording chain, 60 % are
                    resampled by 0.88-1.14 (other vocal tracts, pitches and tempos)
  dev_<speaker>     4 of the training speakers as recorded (pairs 5 and 8), for choosing the model:
                    fit_classifier.py --dev trains without them
  test_<speaker>    6 held-out speakers with other sentences, as recorded
  testfx_<speaker>  the same test sentences through random microphones, compression, saturation, noise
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
from zd import corpus as C, lexicon as LX, ptdb as R  # noqa: E402
from zd.features import classifier_input  # noqa: E402
from zd.render import ROOT, render  # noqa: E402

ROWS = ROOT / "Research" / "Generated" / "ptdb_rows"
DECIMATION = 192            # 4 ms
STREAM = 10                 # sentences per stream
TRAIN_SENTENCES, TEST_SENTENCES = 120, 80
DEV_SPEAKERS = [s for s in R.TRAIN_SPEAKERS if int(s[1:]) in (5, 8)]
PROBS = ["p_sibilant", "p_nonsibilant", "p_voiced", "p_plosive", "p_breath", "p_silence"]
UNIT_ID = {u: i for i, u in enumerate(LX.UNITS)}


def random_chain(seed):
    rng = np.random.default_rng(seed)
    return C.Chain(mic=str(rng.choice(["flat", "condenser_bright", "dynamic", "vintage"])),
                   compress_db=float(rng.choice([0.0, 6.0, 12.0])), saturation=float(rng.choice([0.0, 0.0, 0.4])),
                   noise_dbfs=float(rng.uniform(-80, -58)), level_dbfs=float(rng.uniform(-30, -14)))


def stream_rows(args):
    spk, sentences, seed, processed, speed = args
    st = R.stream(spk, sentences, random_chain(seed) if processed else None, seed, speed)
    res = render(st.audio, st.fs, {"range": 0.0}, decimation=DECIMATION)
    cols = {n: res.telemetry[:, k].astype(np.float64) for k, n in enumerate(res.columns)}
    t = np.minimum((np.arange(res.telemetry.shape[0]) + 1) * DECIMATION - 1, st.labels.size - 1)
    starts = np.array([p[3] for p in st.phones])
    inst = np.searchsorted(starts, t, side="right") - 1
    unit = np.array([UNIT_ID[p[0]] for p in st.phones])[inst]
    return dict(X=classifier_input(cols).astype(np.float32), y=st.labels[t], speed=np.full(t.size, speed, np.float32), unit=unit.astype(np.int8), inst=inst.astype(np.int32),
                dist_ms=(1000 * R.boundary_distance(st.labels, t) / st.fs).astype(np.float32),
                engine=np.stack([cols[p] for p in PROBS], 1).astype(np.float32))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args()
    ROWS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    jobs = []       # (set name, speaker, arguments)
    for spk in R.TRAIN_SPEAKERS + R.TEST_SPEAKERS:
        test = spk in R.TEST_SPEAKERS
        ids = R.pick_sentences(spk, TEST_SENTENCES if test else TRAIN_SENTENCES)
        for k in range(0, len(ids), STREAM):
            seed = 1000 * int(spk[1:]) + (500 if spk[0] == "M" else 0) + k
            if test:
                jobs += [(name, spk, (spk, ids[k: k + STREAM], seed, fx, 1.0)) for name, fx in (("test", False), ("testfx", True))]
            else:
                u = np.random.default_rng(seed).random(3)
                if spk in DEV_SPEAKERS and k < TEST_SENTENCES:
                    jobs.append(("dev", spk, (spk, ids[k: k + STREAM], seed, False, 1.0)))
                jobs.append(("train", spk, (spk, ids[k: k + STREAM], seed, u[0] < 0.6, 1.0 if u[1] > 0.6 else round(0.88 + 0.26 * u[2], 2))))
    with ProcessPoolExecutor(a.workers) as pool:
        res = list(pool.map(stream_rows, [j[2] for j in jobs]))
    total = 0
    for name, spk in dict.fromkeys((j[0], j[1]) for j in jobs):
        parts = [r for j, r in zip(jobs, res) if j[0] == name and j[1] == spk]
        offset = 0
        for p in parts:                       # phone instances numbered across the streams
            p["inst"] = p["inst"] + offset
            offset = int(p["inst"].max()) + 1
        out = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
        np.savez(ROWS / f"{name}_{spk}.npz", **out)
        total += out["y"].size
    print(f"{len(jobs)} streams, {total} rows, {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
