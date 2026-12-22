"""CPU of this build against a reference version, on the same material and settings.

Both offline renderers run in alternated pairs; the figure is the CPU time Windows counts for the process
(kernel + user) per second of audio, file reading and writing included, and the minimum of the pairs is
kept. Waiting for other programs is not counted, which wall time cannot promise on a shared machine
(docs/DEVELOPMENT_LOG.md, 0.4.0).

    .venv\\Scripts\\python.exe Research\\Python\\cpu_pairs.py [--reference 0.4.0] [--pairs 7] [--report]
"""
from __future__ import annotations

import argparse
import ctypes
import subprocess
import sys
import tempfile
from ctypes import wintypes as w
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import ptdb as R  # noqa: E402
from zd.audio import write_wav  # noqa: E402
from zd.render import ROOT, exe  # noqa: E402

WORST = ["mode=5", "lookahead=4", "stage2=1", "stereoMode=2"]
EASY = ["leveler=1", "whistle=1"]
# material, sample rate, name, settings
PLAN = [("mono", 48000, "di serie (Balanced)", []), ("mono", 48000, "Zero Latency", ["performance=0"]), ("mono", 48000, "S Leveler + De-Whistle", EASY),
        ("mono", 48000, "High Quality, Intelligent Hybrid", ["performance=3", "mode=5"]),
        ("stereo", 48000, "di serie (Balanced)", []), ("stereo", 48000, "Zero Latency", ["performance=0"]), ("stereo", 48000, "S Leveler + De-Whistle", EASY),
        ("stereo", 48000, "High Quality, Intelligent Hybrid", ["performance=3", "mode=5"]),
        ("mono", 48000, "S Leveler + De-Whistle, Listen Ahead", EASY + ["levelerLookahead=1"])]
PLAN += [("worst", fs, name, WORST + [f"performance={k}"]) for fs in (48000, 96000, 192000)
         for name, k in (("Zero Latency", 0), ("Balanced", 2), ("High Quality", 3), ("Ultra", 4))]
NEW = {"levelerLookahead"}  # controls the reference does not have: it renders without them
TITLES = {"mono": "Voce mono su traccia stereo (i due canali uguali)", "stereo": "Voce in stereo vero (canale destro diverso)",
          "worst": "Caso peggiore: Intelligent Hybrid, Stage 2, Adaptive Link, lookahead 10 ms, toni e rumore sibilante alternati, stereo"}


def cpu_seconds(cmd):
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    p.wait()
    t = [w.FILETIME() for _ in range(4)]
    if p.returncode != 0 or not ctypes.windll.kernel32.GetProcessTimes(int(p._handle), *(ctypes.byref(x) for x in t)):
        raise RuntimeError(f"failed: {cmd}")
    return sum((x.dwHighDateTime << 32 | x.dwLowDateTime) / 1e7 for x in t[2:])


def material(kind, fs, seconds):
    if kind == "worst":
        t = np.arange(int(fs * seconds)) / fs
        v = np.where(np.mod(t, 0.3) > 0.2, 0.08 * np.random.default_rng(7).standard_normal(t.size),
                     0.2 * np.sin(2 * np.pi * 150 * t) + 0.05 * np.sin(2 * np.pi * 2400 * t))
        return np.stack([v, 0.9 * v])
    s = R.TRAIN_SPEAKERS[0]
    x = R.stream(s, R.pick_sentences(s, 8, seed=2)).audio[: int(fs * seconds)]
    return np.stack([x, x if kind == "mono" else 0.8 * x])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reference", default="0.4.0")
    ap.add_argument("--pairs", type=int, default=7)
    ap.add_argument("--seconds", type=float, default=20.0)
    ap.add_argument("--only", nargs="*", help="materials: mono, stereo, worst")
    ap.add_argument("--report", action="store_true", help="writes Research/Reports/perf.md")
    a = ap.parse_args()
    old, new = ROOT / "build" / f"baseline_v{a.reference}" / "zygote_render.exe", Path(exe())
    rows, made = [], None
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for kind, fs, name, sets in PLAN:
            if a.only and kind not in a.only:
                continue
            seconds = a.seconds * 48000 / fs
            if made != (kind, fs):
                write_wav(d / "i.wav", material(kind, fs, seconds).astype(np.float32), float(fs))
                made = (kind, fs)
            args = [str(d / "i.wav"), str(d / "o.wav")] + sum((["--set", s] for s in sets), [])
            plain = [str(d / "i.wav"), str(d / "o.wav")] + sum((["--set", s] for s in sets if s.split("=")[0] not in NEW), [])
            run = lambda e: 100 * cpu_seconds([str(e)] + (plain if e == old else args)) / seconds
            t = [(run(old), run(new)) if k % 2 else (run(new), run(old))[::-1] for k in range(a.pairs)]
            o, n = np.min(t, 0)
            rows.append((kind, fs, name, o, n))
            print(f"{kind:7s} {fs:6d} {name:34s} v{a.reference} {o:6.2f} %   now {n:6.2f} %   {o / n:.2f}x", flush=True)
    if not a.report:
        return
    L = [f"# CPU: v{a.reference} contro questa versione\n",
         f"Renderer offline delle due versioni, {a.pairs} coppie alternate per riga. La cifra è il **tempo CPU del processo** (kernel + utente, come lo conta "
         "Windows) per secondo di audio, cioè il carico di un core, lettura e scrittura dei file comprese; si tiene il minimo di ogni versione. Il tempo in "
         "cui il processo aspetta altri programmi non conta, quindi il confronto regge anche su una macchina condivisa.\n"]
    for kind in TITLES:
        part = [r for r in rows if r[0] == kind]
        if part:
            L += [f"## {TITLES[kind]}\n", f"| Impostazione | fs (Hz) | v{a.reference} | ora | più veloce |", "|---|---|---|---|---|"]
            L += [f"| {n} | {fs} | {o:.2f} % | {c:.2f} % | {o / c:.2f}x |" for _, fs, n, o, c in part] + [""]
    (ROOT / "Research" / "Reports" / "perf.md").write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
