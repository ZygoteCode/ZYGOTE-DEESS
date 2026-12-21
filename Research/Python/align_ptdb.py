"""Phone labels for PTDB-TUG: trains the aligner (zd/align.py) and aligns every sentence.

    .venv\\Scripts\\python.exe Research\\Python\\align_ptdb.py features   MFCC cache, one file per speaker
    .venv\\Scripts\\python.exe Research\\Python\\align_ptdb.py train      speaker-independent models
    .venv\\Scripts\\python.exe Research\\Python\\align_ptdb.py align      speaker-adapted models, labels

Output (local only, git-ignored: it derives from the dataset, ODbL): Research/Generated/ptdb_align/
labels_<speaker>.json = {sentence: {"score": mean log-likelihood per frame, "phones": [[unit, tag,
word, start s, end s], ...]}}. `--half 0|1` trains and adapts on alternate sentences only, for the
stability check in check_alignment.py (`align --half 0 --limit 40`, then `--half 1`).
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")  # one BLAS thread per worker process

import argparse  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import align as A, lexicon as LX  # noqa: E402
from zd.audio import read_wav  # noqa: E402

OUT = LX.ROOT / "Research" / "Generated" / "ptdb_align"
SPEECH = LX.PTDB / "extracted" / "SPEECH DATA"
SPEAKERS = [f"{s}{i:02d}" for s in "FM" for i in range(1, 11)]
WORKERS = 5


def mic_path(spk, sentence, channel="mic"):
    sex = "FEMALE" if spk[0] == "F" else "MALE"
    return SPEECH / sex / channel.upper() / spk / f"{channel}_{spk}_{sentence}.wav"


def sentences(spk):
    have = {p.stem.split("_")[2] for p in mic_path(spk, "sa1").parent.glob("*.wav")}
    return sorted(have & set(LX.prompts()), key=lambda s: (s[:2], int(s[2:])))


def make_features(spk):
    X, lev, ids, off = [], [], [], [0]
    for s in sentences(spk):
        fs, x = read_wav(mic_path(spk, s))
        f, l = A.features(x, fs)
        X.append(f)
        lev.append(l)
        ids.append(s)
        off.append(off[-1] + f.shape[0])
    X, lev = np.concatenate(X), np.concatenate(lev)
    X = ((X - X.mean(0)) / X.std(0)).astype(np.float32)   # per-speaker normalisation
    lev = (lev - np.percentile(lev, 95, axis=0)).astype(np.float32)
    np.save(OUT / f"feat_{spk}.npy", X)
    np.savez(OUT / f"index_{spk}.npz", lev=lev, ids=np.array(ids), off=np.array(off))
    return spk, len(ids), X.shape[0]


def load(spk):
    z = np.load(OUT / f"index_{spk}.npz")
    return np.load(OUT / f"feat_{spk}.npy", mmap_mode="r"), z["lev"], [str(i) for i in z["ids"]], z["off"]


def background(lev, off):
    """Background noise levels of a speaker: median of the first 0.3 s of every file."""
    return np.median(np.concatenate([lev[o: o + 60] for o in off[:-1]]), axis=0)


def align_utterances(model, spk, which, want_segments=False):
    """Viterbi over the chosen utterances. Returns their frames, state ids, run counts, segments."""
    X, lev, ids, off = load(spk)
    noise = background(lev, off)
    text = LX.prompts()
    xs, gs, runs, segs, scores = [], [], np.zeros(A.NUM_STATES), {}, []
    for i in which:
        F = np.asarray(X[off[i]: off[i + 1]])
        net = A.build_network(text[ids[i]])
        u, inv = np.unique(net.state, return_inverse=True)
        l = lev[off[i]: off[i + 1]]
        ll = (A.broad_loglik(l, u, noise) if model is None else model.loglik(F, u)) + A.pause_penalty(l, u, noise)
        path, score = A.viterbi(net, ll[:, inv], np.full(A.NUM_STATES, 0.8) if model is None else model.stay)
        if path is None:
            continue
        g = net.state[path]
        first = np.concatenate([[True], np.diff(path) != 0])
        runs += np.bincount(g[first], minlength=A.NUM_STATES)
        xs.append(F)
        gs.append(g)
        scores.append(score)
        if want_segments:
            segs[ids[i]] = {"score": round(score, 4),
                            "phones": [[a, b, net.words[w] if w >= 0 else "", round(float(A.boundary_time(s)), 4), round(float(A.boundary_time(e)), 4)]
                                       for a, b, w, s, e in A.segments(net, path)]}
    return np.concatenate(xs), np.concatenate(gs), runs, segs, scores


def choose(spk, n, half, seed):
    count = len(np.load(OUT / f"index_{spk}.npz")["ids"])
    pool = np.arange(count) if half is None else np.arange(half, count, 2)
    return np.sort(np.random.default_rng(seed + SPEAKERS.index(spk)).permutation(pool)[:n])


def estep(args):
    model, spk, n, half, M, seed = args
    X, g, runs, _, scores = align_utterances(model, spk, choose(spk, n, half, seed))
    source = model if model is not None and model.mean.shape[1] == M else None
    return A.accumulate(source, X, g, M), runs, float(np.mean(scores)), X.shape[0]


def train(pool, half=None):
    """Broad-class start, then Viterbi re-estimation while the mixtures grow 1 -> 2 -> 4 -> 8."""
    model = None
    plan = [(1, 24, 6), (2, 36, 3), (4, 48, 3), (8, 60, 4)]
    step = 0
    for M, n, iterations in plan:
        if model is not None:
            model = A.split(model)
        for _ in range(iterations):
            t = time.time()
            res = list(pool.map(estep, [(model, s, n, half, M, 100 * step) for s in SPEAKERS]))
            stats = [sum(r[0][k] for r in res) for k in range(3)]
            model = A.reestimate(stats, sum(r[1] for r in res))
            step += 1
            print(f"iteration {step:2d}  mixtures {M}  frames {sum(r[3] for r in res)}  "
                  f"score {np.mean([r[2] for r in res]):.3f}  {time.time() - t:.1f} s", flush=True)
    return model


def save_model(model, name):
    np.savez(OUT / f"{name}.npz", logw=model.logw, mean=model.mean, var=model.var, stay=model.stay)


def load_model(name):
    z = np.load(OUT / f"{name}.npz")
    return A.Model(z["logw"], z["mean"], z["var"], z["stay"])


def adapt_and_align(args):
    """Two rounds of MAP adaptation on 100 of the speaker's sentences, then the final alignment."""
    name, spk, which, suffix, half = args
    base = load_model(name)
    count = len(np.load(OUT / f"index_{spk}.npz")["ids"])
    own = choose(spk, 100, half, 3)
    model = base
    for _ in range(2):
        X, g, runs, _, _ = align_utterances(model, spk, own)
        model = A.reestimate(A.accumulate(model, X, g, model.mean.shape[1]), runs, prior=base, tau=20.0)
    _, _, _, segs, scores = align_utterances(model, spk, np.arange(count) if which is None else which, want_segments=True)
    for sentence, lab in segs.items():
        fs, x = read_wav(mic_path(spk, sentence))
        lab["phones"] = A.refine(lab["phones"], A.hf_level(x, fs))
    (OUT / f"labels{suffix}_{spk}.json").write_text(json.dumps(segs), encoding="utf-8")
    return spk, len(segs), float(np.mean(scores)), float(np.min(scores))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["features", "train", "align"])
    ap.add_argument("--half", type=int, choices=[0, 1])
    ap.add_argument("--limit", type=int, help="align only this many random sentences per speaker")
    ap.add_argument("--workers", type=int, default=WORKERS)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    name = "model" if a.half is None else f"model_half{a.half}"
    t = time.time()
    with ProcessPoolExecutor(a.workers) as pool:
        if a.stage == "features":
            res = list(pool.map(make_features, SPEAKERS))
            print(f"{sum(r[1] for r in res)} sentences, {sum(r[2] for r in res)} frames")
        elif a.stage == "train":
            save_model(train(pool, a.half), name)
        else:
            suffix = "" if a.half is None else f"_half{a.half}"
            which = {s: choose(s, a.limit, None, 5) if a.limit else None for s in SPEAKERS}
            for r in pool.map(adapt_and_align, [(name, s, which[s], suffix, a.half) for s in SPEAKERS]):
                print(f"{r[0]}  {r[1]} sentences  mean score {r[2]:.2f}  worst {r[3]:.2f}", flush=True)
    print(f"{a.stage}: {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
