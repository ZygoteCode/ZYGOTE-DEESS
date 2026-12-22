"""ZYGOTE DEESS on real songs (bus and master use): does it leave cymbals and hi-hats alone?

MUSDB18 7-second excerpts with their stems (zd/musdb.py). Per song:
  drums alone   share of the time the engine treats as sibilance, and the change above 2 kHz
  full mix      reduction while the singer's stem holds a sibilant ("work") and while it holds none
                (cymbals, hi-hats, guitars: "false"), as a share of the time with more than 1 dB
The singer's sibilants come from the vocal stem alone, through the same engine (default settings),
which on vocals is the detector validated on real voices.

    .venv\\Scripts\\python.exe Research\\Python\\validate_music.py [--train] [--program exe] [--set id=v ...]
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import musdb as M  # noqa: E402
from zd.render import render  # noqa: E402


def song(args):
    track, settings, program = args
    s, fs = M.load(track)
    dec = int(fs / 1000)
    hp = signal.butter(4, 2000.0, "high", fs=fs, output="sos")
    vox = render(s["vocals"], fs, {}, decimation=dec, program=program)
    vs = vox.telemetry[:, vox.columns.index("event_active")] > 0.5
    drums = render(s["drums"], fs, settings, decimation=dec, program=program)
    d_act = drums.telemetry[:, drums.columns.index("event_active")] > 0.5
    hx, hy = (signal.sosfilt(hp, v[0]) for v in (s["drums"], drums.output))
    d_change = 10 * np.log10((np.sum(hy ** 2) + 1e-12) / (np.sum(hx ** 2) + 1e-12))
    mix = render(s["mixture"], fs, settings, decimation=dec, program=program)
    gr = np.maximum.reduce([mix.telemetry[:, mix.columns.index(c)] for c in ("gr_s", "gr_sh", "gr_stage2", "gr_broadband")] + [np.maximum(0, mix.telemetry[:, mix.columns.index("leveler_gain")])])
    lat = mix.latency // dec
    gr = np.roll(gr, -lat)                                   # rows are input time; gr applies latency later
    n = min(gr.size, vs.size)
    vocal_s = np.convolve(vs[:n].astype(float), np.ones(15) / 15, "same") > 0   # 7 ms of tolerance around the singer's S
    hf_mix = np.convolve(signal.sosfilt(hp, s["mixture"][0]) ** 2, np.ones(dec) / dec, "same")[::dec][:n]
    audible = hf_mix > 1e-7
    return dict(drums_active=float(np.mean(d_act)), drums_change=float(d_change),
                false=float(np.mean((gr[:n] > 1.0) & ~vocal_s & audible)), work=float(np.mean(gr[:n][vocal_s & audible])) if np.any(vocal_s & audible) else np.nan,
                s_time=float(np.mean(vocal_s)))


def run(split, settings, program=None, workers=6):
    with ProcessPoolExecutor(workers) as pool:
        return list(pool.map(song, [(t, settings, program) for t in M.tracks(split)]))


def summary(res):
    f = lambda k: float(np.nanmean([r[k] for r in res]))
    return dict(drums_active=100 * f("drums_active"), drums_change=f("drums_change"), false=100 * f("false"), work=f("work"))


def report():
    """Research/Reports/music.md: the 50 test songs, the previous release against this build."""
    import json
    from zd.render import ROOT, exe
    spec = {x["id"]: x for x in json.loads((ROOT / "build" / "params_now.json").read_text(encoding="utf-8"))}

    def preset(name):
        d = json.loads(next((ROOT / "Presets" / "Factory").glob(f"*_{name}.json")).read_text(encoding="utf-8"))
        return {k: float(spec[k]["choices"].index(v)) if spec[k]["kind"] == "choice" else (1.0 if v is True else 0.0 if v is False else float(v))
                for k, v in d["parameters"].items()}
    import subprocess
    subprocess.run([str(exe()), "--list-params", str(ROOT / "build" / "params_now.json")], check=True)
    spec = {x["id"]: x for x in json.loads((ROOT / "build" / "params_now.json").read_text(encoding="utf-8"))}
    ref = str(ROOT / "build" / "baseline_v0.3.0" / "zygote_render.exe")
    L = ["# ZYGOTE DEESS su canzoni vere: bus e master\n",
         f"{len(M.tracks('test'))} canzoni di prova di MUSDB18 (estratti di 7 s, tracce separate), mai usate per progettare. Le sibilanti del cantante "
         "vengono dalla sua traccia isolata. *Batteria da sola*: tempo trattato come sibilanza e variazione sopra 2 kHz. *Mix*: tempo ridotto di "
         "più di 1 dB senza una sibilante cantata (piatti, hi-hat, strumenti) e riduzione media durante le sibilanti del cantante.\n",
         "| Versione, impostazione | Batteria da sola: tempo trattato | Batteria: sopra 2 kHz | Mix: ridotto senza S cantate | Mix: lavoro sulle S |", "|---|---|---|---|---|"]
    for setting, st in (("di serie", {}), ("Mix Bus Balanced", preset("Mix_Bus_Balanced")), ("Mix Bus Firm", preset("Mix_Bus_Firm"))):
        for version, prog in (("0.3.0", ref), ("0.4.0", None)):
            s = summary(run("test", st, prog))
            L.append(f"| {version}, {setting} | {s['drums_active']:.2f} % | {s['drums_change']:+.2f} dB | {s['false']:.2f} % | {s['work']:.2f} dB |")
    (ROOT / "Research" / "Reports" / "music.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", action="store_true")
    ap.add_argument("--program")
    ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--report", action="store_true", help="test songs, previous release against this build, Research/Reports/music.md")
    a = ap.parse_args()
    if a.report:
        return report()
    settings = {k: float(v) for k, v in (s.split("=") for s in a.set)}
    res = run("train" if a.train else "test", settings, a.program)
    s = summary(res)
    print(f"{len(res)} songs: drums alone treated {s['drums_active']:.2f} % of the time, change above 2 kHz {s['drums_change']:+.2f} dB | "
          f"full mix: reduced > 1 dB without a sung S {s['false']:.2f} % of the time, mean reduction during the singer's S {s['work']:.2f} dB")


if __name__ == "__main__":
    main()
