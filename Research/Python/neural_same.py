"""Does the plug-in compute what the laboratory computes? Some two hundred recordings (speech, singing, sounds without a voice)
go through the C++ code and through PyTorch, and every answer about every millisecond is compared:

  inputs      the front end of the plug-in against the formula of the training (zn/evaluate.py)
  networks    every lag of the live network and the studio network against PyTorch with the weights the plug-in holds
  decisions   presence and expected level out of the running engine (telemetry of zygote_render), in four settings, against
              the rules of zn/judge.py, by which a network is chosen during training

The first two are the same computation twice: they agree to the rounding of 32-bit numbers, or something is wrong. The third
is a model of the engine: it has to be close.

    python Research/Python/neural_same.py [--count 200] [--seconds 5] [--workers 3]        (a Python with torch and soundfile)

After every export and every change of the C++ or of zn/judge.py; about a minute. None of the voices of the final reports."""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")

import argparse  # noqa: E402
import functools  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extract_neural as E  # noqa: E402
import singing_rows as SG  # noqa: E402
from zd import ptdb as R  # noqa: E402
from zd.render import render  # noqa: E402

FS = E.FS
# Setting -> what is set, and how many milliseconds before the newest one the engine speaks about (Studio: beside the delay of
# its network, see studioLookaheadSamples in ZydaProcessor.cpp).
SETTINGS = {"Neural, Zero Latency": ({"engine": 1, "performance": 0}, -1), "Neural, 5 ms": ({"engine": 1}, 3),
            "Neural, 15 ms": ({"engine": 1, "lookahead": 5}, 13), "Studio": ({"engine": 2}, 7)}


def recordings(count):
    """(kind, file) of every kind in turn: validation voices, training singers, sounds in which nobody speaks."""
    kinds = {
        "speech": [p for i in range(400) for s in E.VALID_VCTK for p in sorted((E.VCTK / s).glob("*_mic1.flac"))[7 * i: 7 * i + 1]],
        "laboratory speech": [("ptdb", s, q) for q in zip(*(sorted(R.labels(s)) for s in E.VALID_PTDB)) for s, q in zip(E.VALID_PTDB, q)],
        "vowels, sung": [p for q in zip(*(SG.files(v, 12) for v in E.SING_TRAIN)) for p in q],
        "songs": [p for v in E.SING_TRAIN for p in sorted((SG.DATA / v / "excerpts").rglob("*.wav")) if not p.name.startswith("._")][::3],
        "noises": sorted(E.sounds(), key=lambda p: E.share(p.name, 1 << 30)) + [p for d in E.NOISE if d.exists() for p in sorted(d.rglob("*.wav"))[::97]],
    }
    out = []
    for i in range(max(len(v) for v in kinds.values())):
        out += [(k, v[i]) for k, v in kinds.items() if i < len(v)]
    return out[:count]


def audio(item, seconds, seed):
    kind, where = item
    x = np.atleast_2d(R.mic(*where[1:])[1])[0] if isinstance(where, tuple) else E.read(where)
    x = x[: int(seconds * FS)]
    return (x / (np.max(np.abs(x)) + 1e-9) * 0.5 * 10 ** (np.random.default_rng(seed).uniform(-14.0, 0.0) / 20)).astype(np.float32)


def answers(x, columns):
    """The rows of zygote_features --answers."""
    r = subprocess.run([str(E.TOOL), "--answers"], input=np.array([FS, x.size], np.int32).tobytes() + x.tobytes(), stdout=subprocess.PIPE, check=True)
    n = int(np.frombuffer(r.stdout, np.int32, 1)[0])
    return np.frombuffer(r.stdout, np.float32, n * columns, 4).reshape(n, columns)


@functools.lru_cache(maxsize=1)
def laboratory():
    import torch
    from zn import export
    torch.set_num_threads(1)
    out = {}
    for role in ("live", "studio"):
        c, weights = export.shipped(role)
        out[role] = c, export.computing(c, weights)
    return out


def job(args):
    import torch
    from zn import judge, nets
    item, seconds, seed, engine = args
    lab = laboratory()
    lags = lab["live"][0]["lags"]
    n, m = E.COLUMNS + nets.INPUTS, len(lags) * nets.OUTPUTS
    try:
        x = audio(item, seconds, seed)
    except Exception:       # a file that cannot be decoded, as in extract_neural.plain
        return None
    rows = answers(x, n + m + nets.OUTPUTS)
    f, heard, live, studio = rows[:, : E.COLUMNS], rows[:, E.COLUMNS: n], rows[:, n: n + m].reshape(-1, len(lags), nets.OUTPUTS), rows[:, n + m:]
    formula = np.concatenate([np.clip((f[:, :22] - f[:, 22:23] + 25) / 20, -3, 3), np.clip((f[:, 23:33] + 25) / 20, -3, 3), f[:, 33:]], 1)
    out = {"kind": item[0], "ms": f.shape[0], "inputs": float(np.abs(formula - heard).max())}
    t = torch.from_numpy(heard.copy())
    with torch.no_grad():
        out["live"] = np.abs(lab["live"][1](t).numpy() - live).max((0, 2))
        out["studio"] = float(np.abs(lab["studio"][1](t, 0).numpy() - studio).max())
    if not engine:
        return out
    # The same recording as the judge hears it.
    v = judge.Voices.__new__(judge.Voices)
    v.n, v.r, v.first = f.shape[0], f[:, 22], np.array([0, f.shape[0]])
    v.hear(f[:, :22])
    delay = nets.build(lab["studio"][0]).future
    for name, (settings, k) in SETTINGS.items():
        y, late = (studio, k + delay) if name == "Studio" else (live[:, lags.index(k)], k)
        shift = delay if name == "Studio" else k            # row t speaks about t - shift
        o = y[np.clip(np.arange(v.n) + shift, 0, v.n - 1)]
        share, relative, _, _ = judge.engine(v, o, late)
        tel = render(x, FS, settings, decimation=48)
        now = np.arange(max(0, late), min(v.n, tel.telemetry.shape[0]))        # the instants at which the engine says it
        now = now[now - late < v.n]
        p, level = tel.column("p_aligned", False)[now], tel.column("expected_db", False)[now]
        about = now - late
        said = share[about]
        busy = (p > 0.05) & (said > 0.05)
        out[name] = np.abs(p - said), (level - v.voice[now] - relative[about])[busy]
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--count", type=int, default=200)
    p.add_argument("--seconds", type=float, default=5.0)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--engine-every", type=int, default=3, help="one recording in so many goes through the whole engine, too")
    a = p.parse_args()
    t0 = time.time()
    items = recordings(a.count)
    with ProcessPoolExecutor(a.workers) as pool:
        done = [r for r in pool.map(job, [(item, a.seconds, i, i % a.engine_every == 0) for i, item in enumerate(items)], chunksize=4) if r]
    lags = laboratory()["live"][0]["lags"]
    print(f"{len(done)} recordings, {sum(r['ms'] for r in done) / 1000:.0f} s. Largest difference between the plug-in and PyTorch, over every millisecond and output:")
    print("| recordings | number | inputs | live, all lags | studio |")
    for kind in dict.fromkeys(r["kind"] for r in done):
        g = [r for r in done if r["kind"] == kind]
        print(f"| {kind} | {len(g)} | {max(r['inputs'] for r in g):.1e} | {max(r['live'].max() for r in g):.1e} | {max(r['studio'] for r in g):.1e} |")
    worst = np.max([r["live"] for r in done], 0)
    print("lag by lag:", ", ".join(f"{k:+d}: {w:.1e}" for k, w in zip(lags, worst)))
    print("\nThe engine against the rules of the judge:")
    print("| setting | presence: mean, 99.9 %, largest difference | more than 0.1 apart | expected level: rms, 99 % |")
    for name in SETTINGS:
        g = [r[name] for r in done if name in r]
        d, l = np.concatenate([q[0] for q in g]), np.abs(np.concatenate([q[1] for q in g]))
        level = f"{np.sqrt(np.mean(l ** 2)):.2f}, {np.percentile(l, 99):.2f} dB" if l.size else "nothing taken for a sibilant"
        print(f"| {name} | {d.mean():.5f}, {np.percentile(d, 99.9):.3f}, {d.max():.3f} | {100 * np.mean(d > 0.1):.3f} % | {level} |")
    print(f"{time.time() - t0:.0f} s")
    if max(max(r["inputs"], r["live"].max(), r["studio"]) for r in done) > 0.01:
        raise SystemExit("the plug-in does not compute what the laboratory computes")


if __name__ == "__main__":
    main()
