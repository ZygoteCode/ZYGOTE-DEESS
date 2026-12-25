"""No-regression check: with the new features off, the output must be BIT-IDENTICAL to a released version.

Renders the same material with the reference renderer (built from the tag, kept in
build/baseline_v<version>/) and with the current one, and compares every output sample, the latency
and every telemetry column of the reference. No tolerance: one different bit is a failure.

  presets    all the factory presets of the reference version, on a real voice made stereo
  modes      10 modes x 5 performance modes x minimum / linear phase x 2 lookaheads
  controls   every stereo mode, listening tool, sidechain source, processing, profile
  extremes   every continuous control of the reference version at both ends, every other one at each value
  random     every control of the reference version at random, together
  rates      44.1, 88.2, 96, 176.4 and 192 kHz, mono and stereo, block sizes 1 to 4096
  learning   LEARN PROFILE during playback

    .venv\\Scripts\\python.exe Research\\Python\\regression_check.py [--reference 0.5.0] [--set id=value ...]

`--set` applies a setting to the CURRENT renderer only: it must make the check fail (used to prove
that the check can see a difference). Report: Research/Reports/regression_check.md
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import hashlib  # noqa: E402
import itertools  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from functools import lru_cache  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy.signal import resample_poly  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import corpus as C  # noqa: E402
from zd.render import ROOT, exe, render  # noqa: E402

FS = 48000.0


@lru_cache(maxsize=16)
def material(kind, fs=FS, seconds=5.0):
    """Speech-like audio with everything the engine reacts to; `stereo` has two different channels."""
    chain = C.Chain(mic="condenser_bright", compress_db=6.0, noise_dbfs=-66.0, level_dbfs=-18.0)
    a = C.synthesize(4242, seconds=seconds, fs=FS, chain=chain).audio
    if fs != FS:
        a = resample_poly(a, int(fs / 100), int(FS / 100))
    if kind == "mono":
        return a
    b = C.synthesize(777, seconds=seconds, fs=FS, singing=True, chain=chain).audio
    if fs != FS:
        b = resample_poly(b, int(fs / 100), int(FS / 100))
    n = min(a.size, b.size)
    return np.stack([a[:n], 0.6 * a[:n] + 0.4 * b[:n]]) if kind == "stereo" else b[:n]


def digest(v):
    return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()


def fingerprint(r):
    return dict(audio=digest(r.raw), shape=list(r.raw.shape), latency=r.latency, telemetry={c: digest(r.telemetry[:, k]) for k, c in enumerate(r.columns)})


def compare(args):
    """Renders a case with both programs. The reference never changes, so its fingerprints are kept."""
    name, job, reference, reference_id, extra, both, known = args
    fs, kind = job.get("fs", FS), job.get("kind", "stereo")
    x = material(kind, fs, job.get("seconds", 5.0))
    sc = material("other", fs) if job.get("sidechain") else None
    if sc is not None:
        n = min(x.shape[-1], sc.shape[-1])
        x, sc = x[..., :n], sc[:n]
    common = dict(sidechain=sc, block=job.get("block", 256), learn=job.get("learn", 0.0), decimation=int(fs / 1000))
    ref_set = {**job["set"], **extra} if both else job["set"]
    key = hashlib.sha256((reference_id + digest(x) + ("" if sc is None else digest(sc)) + json.dumps([job, fs, ref_set], sort_keys=True)).encode()).hexdigest()
    old = known.get(key) or fingerprint(render(x, fs, ref_set, program=Path(reference), **common))
    result = render(x, fs, {**job["set"], **extra}, **common)
    new = fingerprint(result)
    same_audio = old["shape"] == new["shape"] and old["audio"] == new["audio"]
    same_tel = all(new["telemetry"].get(c) == d for c, d in old["telemetry"].items())
    worst = 0.0
    if not same_audio and old["shape"] == new["shape"]:
        worst = float(np.max(np.abs(render(x, fs, ref_set, program=Path(reference), **common).raw - result.raw)))
    return name, same_audio, same_tel, old["latency"] == new["latency"], worst, key, old


def parameter_index(program=None):
    path = ROOT / "build" / "regression_params.json"
    subprocess.run([str(program or exe()), "--list-params", str(path)], check=True)
    return {s["id"]: s for s in json.loads(path.read_text())}


def jobs(reference_tag, reference):
    spec = parameter_index(reference)

    def value(pid, v):
        s = spec[pid]
        return float(s["choices"].index(v)) if isinstance(v, str) else float(v)
    out = []
    listing = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "-r", "--name-only", reference_tag, "Presets/Factory"], capture_output=True,
                             text=True, check=True).stdout.split("\n")
    for f in filter(None, listing):
        text = subprocess.run(["git", "-C", str(ROOT), "show", f"{reference_tag}:{f}"], capture_output=True, check=True).stdout.decode("utf-8")
        d = json.loads(text)
        out.append(("preset " + d["name"], dict(set={k: value(k, v) for k, v in d["parameters"].items()}, seconds=4.0)))
    for mode, perf, phase, look in itertools.product(range(10), range(5), (0, 1), (3, 5)):
        out.append((f"mode {mode} performance {perf} phase {phase} lookahead {look}",
                    dict(set=dict(mode=mode, performance=perf, phase=phase, lookahead=look, threshold=-24.0), kind="mono", seconds=3.0)))
    base = dict(threshold=-24.0, range=14.0)
    for perf in (0, 2, 3):
        b = dict(base, performance=perf)
        out += [(f"stereo mode {s} link {k} performance {perf}", dict(set=dict(b, stereoMode=s, stereoLink=k))) for s in range(6) for k in (100, 40)]
        out += [(f"listen {i} performance {perf}", dict(set=dict(b, listen=i, stage2=1))) for i in range(7)]
        out += [(f"processing {i} performance {perf}", dict(set=dict(b, processing=i))) for i in range(6)]
        out += [(f"sidechain {i} performance {perf}", dict(set=dict(b, sidechain=i, sidechainAmount=60), sidechain=True)) for i in (1, 2)]
        out += [(f"profile {i} performance {perf}", dict(set=dict(b, profile=i))) for i in range(7)]
        out += [(f"{k}={v} performance {perf}", dict(set=dict(b, **{k: v}))) for k, v in (
            ("autoGain", 1), ("mix", 35), ("thresholdMode", 1), ("focus", -80), ("focus", 80), ("selectivity", 0), ("selectivity", 100), ("sensitivity", 0),
            ("sensitivity", 100), ("characterPreservation", 0), ("characterPreservation", 100), ("intelligibilityGuard", 0), ("harmonicPreservation", 100),
            ("lookahead", 9), ("lookahead", 0), ("hold", 40), ("attack", 15), ("release", 300), ("freqLow", 4000), ("freqHigh", 7000), ("scLowCut", 3000), ("output", -7))]
    for fs in (44100.0, 88200.0, 96000.0, 176400.0, 192000.0):
        out += [(f"{fs / 1000:g} kHz {kind} performance {perf}", dict(set=dict(base, performance=perf, mode=5), fs=fs, kind=kind)) for kind in ("mono", "stereo") for perf in (0, 2, 3, 4)]
    out += [(f"block {b} performance {perf}", dict(set=dict(base, performance=perf), block=b)) for b in (1, 63, 1024, 4096) for perf in (0, 2, 4)]
    for (pid, s), perf in itertools.product(spec.items(), (2, 3)):
        if pid not in ("mode", "performance", "listen"):   # covered above
            values = (s["min"], s["max"]) if s["kind"] == "float" else [v for v in range(int(s["max"]) + 1) if v != s["default"]]
            out += [(f"extreme {pid}={v} performance {perf}", dict(set=dict(base, performance=perf, mode=5, **{pid: v}), seconds=2.5)) for v in values]
    rng = np.random.default_rng(2)
    for i in range(60):
        q = {pid: float(rng.uniform(s["min"], s["max"]) if s["kind"] == "float" else rng.integers(int(s["min"]), int(s["max"]) + 1)) for pid, s in spec.items()}
        out.append((f"random {i}", dict(set=q, seconds=3.0)))
    out += [(f"learn performance {perf}", dict(set=dict(base, performance=perf), learn=2.0, seconds=6.0)) for perf in (0, 2, 4)]
    return out


KNOWN = {}


def start_worker(known):
    KNOWN.update(known)


def compare_known(args):
    return compare((*args, KNOWN))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reference", default="0.5.0")
    ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--no-report", action="store_true")
    ap.add_argument("--set-both", action="store_true", help="apply --set to the reference too (both know the control)")
    ap.add_argument("--presets-tag", help="git tag whose factory presets to use (default: v<reference>), for a reference without a tag")
    a = ap.parse_args()
    reference = ROOT / "build" / f"baseline_v{a.reference}" / "zygote_render.exe"
    extra = {k: float(v) for k, v in (s.split("=") for s in a.set)}
    todo = jobs(a.presets_tag or f"v{a.reference}", reference)
    t0 = time.time()
    cache = ROOT / "build" / f"regression_cache_v{a.reference}.json"
    known = json.loads(cache.read_text()) if cache.exists() else {}
    identity = hashlib.sha256(reference.read_bytes()).hexdigest()
    with ProcessPoolExecutor(a.workers, initializer=start_worker, initargs=(known,)) as pool:
        res = list(pool.map(compare_known, [(n, j, str(reference), identity, extra, a.set_both) for n, j in todo], chunksize=4))
    cache.write_text(json.dumps({r[5]: r[6] for r in res}))
    res = [r[:5] for r in res]
    bad = [r for r in res if not (r[1] and r[2] and r[3])]
    groups = {}
    for r in res:
        g = groups.setdefault(r[0].split()[0] if r[0].split()[0] in ("preset", "mode", "block", "learn", "extreme", "random") else ("rate" if "kHz" in r[0] else "control"), [0, 0])
        g[0] += 1
        g[1] += r not in bad
    names = {"preset": "preset di fabbrica", "mode": "modi × prestazioni × fase × lookahead", "control": "stereo, ascolti, sidechain, topologie, profili",
             "extreme": "ogni controllo ai due estremi o a ogni valore", "random": "tutti i controlli a caso",
             "rate": "frequenze di campionamento", "block": "dimensione dei blocchi", "learn": "LEARN PROFILE"}
    L = [f"# Nessuna regressione rispetto a v{a.reference}\n",
         f"Stesso materiale elaborato dal renderer di v{a.reference} e da quello attuale, con le funzioni nuove spente. Confronto **bit per bit** di "
         "ogni campione d'uscita, della latenza e di tutte le colonne di telemetria comuni: nessuna tolleranza.\n",
         "| Gruppo | Casi | Identici |", "|---|---|---|"]
    L += [f"| {names[g]} | {n} | {k} |" for g, (n, k) in groups.items()]
    L += [f"| **totale** | **{len(res)}** | **{len(res) - len(bad)}** |", ""]
    if bad:
        L += ["Casi diversi:\n"] + [f"- {n}: audio {'uguale' if au else f'diverso (max {w:.2e})'}, telemetria {'uguale' if te else 'diversa'}, latenza {'uguale' if la else 'diversa'}"
                                     for n, au, te, la, w in bad[:40]]
    if not (a.set or a.no_report):
        (ROOT / "Research" / "Reports" / "regression_check.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[4:]))
    print(f"{time.time() - t0:.0f} s")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
