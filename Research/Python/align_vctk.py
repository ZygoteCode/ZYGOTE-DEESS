"""Phone labels for the sentences that every VCTK speaker reads (numbers 1-24): 109 voices, another microphone and other
accents than PTDB-TUG. The aligner is the one trained on PTDB-TUG (align_ptdb.py), adapted to each voice.

Needs, all local and never redistributed: the first-microphone recordings (CC BY 4.0) in VCTK, and the texts in
Research/Datasets/vctk/prompts.txt. Output: Research/Generated/vctk_align/labels.json
{speaker: {file stem: {"score", "phones": [[unit, tag, word, start s, end s], ...]}}}. Needs soundfile (FLAC).

    python Research/Python/align_vctk.py [--workers 4]
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import align as A, lexicon as LX  # noqa: E402

VCTK = LX.ROOT.parent / "ZYGOTE-REPAIR" / "ML" / "data" / "vctk"
OUT = LX.ROOT / "Research" / "Generated" / "vctk_align"
MODEL = LX.ROOT / "Research" / "Generated" / "ptdb_align" / "model.npz"
WORDS = {  # not in CMUdict, transcribed by hand
    "refraction": ["R IH F R AE K SH AH N", "R IY F R AE K SH AH N"],
    "superimposition": ["S UW P ER IH M P AH Z IH SH AH N"],
    "norsemen": ["N AO R S M IH N", "N AO R S M EH N"],
}


def prompts():
    rows = (LX.ROOT / "Research" / "Datasets" / "vctk" / "prompts.txt").read_text(encoding="utf-8").splitlines()
    return {int(r.split("|")[0]): r.split("|", 1)[1] for r in rows if "|" in r}


def number(path):
    return int(re.search(r"_(\d+)_mic", path.stem).group(1))


def speaker(name):
    import soundfile as sf
    for w, prons in WORDS.items():
        LX.cmudict().setdefault(w, [tuple(p.split()) for p in prons])
    text = prompts()
    files = sorted((VCTK / name).glob("*_mic1.flac"), key=lambda f: (number(f) not in text, number(f)))
    # The sentences with a text, and enough others to know the voice and the microphone.
    files = files[: sum(number(f) in text for f in files) + 40]
    z = np.load(MODEL)
    base = A.Model(z["logw"], z["mean"], z["var"], z["stay"])
    X, L, audio = {}, {}, {}
    for f in files:
        x, fs = sf.read(str(f), dtype="float32")
        if fs != 48000 or x.size < fs // 2:
            continue
        X[f.stem], L[f.stem] = A.features(x.astype(np.float64), float(fs))
        if number(f) in text:
            audio[f.stem] = x.astype(np.float64)
    if not audio:
        return name, {}
    F = np.concatenate(list(X.values()))
    mean, std = F.mean(0), F.std(0)
    top = np.percentile(np.concatenate(list(L.values())), 95, axis=0)
    noise = np.median(np.concatenate([(v - top)[:60] for v in L.values()]), axis=0)
    work = {k: ((X[k] - mean) / std).astype(np.float32) for k in audio}
    nets = {k: A.build_network(text[int(re.search(r"_(\d+)_mic", k).group(1))]) for k in audio}

    def viterbi(model, k):
        net = nets[k]
        u, inv = np.unique(net.state, return_inverse=True)
        ll = model.loglik(work[k], u) + A.pause_penalty((L[k] - top).astype(np.float32), u, noise)
        return A.viterbi(net, ll[:, inv], model.stay)

    model = base
    for _ in range(3):
        stats, runs = None, np.zeros(A.NUM_STATES)
        for k in work:
            path, _ = viterbi(model, k)
            if path is None:
                continue
            g = nets[k].state[path]
            runs += np.bincount(g[np.concatenate([[True], np.diff(path) != 0])], minlength=A.NUM_STATES)
            s = A.accumulate(model, work[k], g, model.mean.shape[1])
            stats = s if stats is None else [a + b for a, b in zip(stats, s)]
        model = A.reestimate(stats, runs, prior=base, tau=20.0)
    out = {}
    for k in work:
        path, score = viterbi(model, k)
        if path is None:
            continue
        seg = [[a, b, nets[k].words[w] if w >= 0 else "", round(float(A.boundary_time(s)), 4), round(float(A.boundary_time(e)), 4)]
               for a, b, w, s, e in A.segments(nets[k], path)]
        out[k] = {"score": round(score, 4), "phones": A.refine(seg, A.hf_level(audio[k], 48000.0))}
    return name, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    t = time.time()
    names = sorted(p.name for p in VCTK.iterdir() if p.is_dir())
    with ProcessPoolExecutor(a.workers) as pool:
        res = dict(pool.map(speaker, names))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "labels.json").write_text(json.dumps(res))
    scores = np.array([v["score"] for s in res.values() for v in s.values()])
    print(f"{len(res)} speakers, {scores.size} sentences; score: median {np.median(scores):.2f}, 5 % {np.percentile(scores, 5):.2f}, lowest {scores.min():.2f}; {time.time() - t:.0f} s")
    low = sorted((v["score"], k) for s in res.values() for k, v in s.items())[:12]
    print("lowest:", ", ".join(f"{k} {s:.1f}" for s, k in low))


if __name__ == "__main__":
    main()
