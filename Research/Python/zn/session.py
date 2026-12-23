"""The whole training in one go, within a total time: the studio network, its labels for the recordings without labels, the
live network that learns from both.

    python -m zn.session --minutes 21          (from Research/Python, with a Python that has torch and CUDA)

Before that a preflight: both networks at their real size, a dozen steps each on a little of the material with the memory
of all of it occupied, labels and checks included. What would break after twenty minutes breaks in the first one.

A file Research/Generated/neural/runs/stop ends the session after the network in work has saved its best weights."""
from __future__ import annotations

import argparse
import gc
import shutil
import time

import torch

from . import train


def one(arguments):
    a = train.parser().parse_args(arguments)
    t = train.Trainer(a)
    t.run()
    del t
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def preflight(a, common):
    """The whole session in miniature on the real device."""
    size = sum((train.STORE / f"{n}.npz").stat().st_size for n in train.LABELLED + train.PLAIN + train.NEVER) / 2 ** 20
    small = ["--steps", "14", "--checks", "2", "--limit", "500000", "--valid-seconds", "60", "--ballast", f"{size:.0f}"]
    one(["studio", "--name", "preflight_studio", *common, *a.studio.split(), *small])
    train.label("preflight_studio", a.device, 500000)
    one(["live", "--name", "preflight_live", "--teacher", "preflight_studio", *common, *a.live.split(), *small])
    for name in ("preflight_studio", "preflight_live"):
        shutil.rmtree(train.RUNS / name, ignore_errors=True)
    print("preflight passed", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=21.0, help="of training, both networks together")
    p.add_argument("--share", type=float, default=0.42, help="part of it for the studio network")
    p.add_argument("--device", default="cuda")
    p.add_argument("--tag", default="")
    p.add_argument("--preflight", choices=["yes", "no", "only"], default="yes")
    p.add_argument("--studio", default="", help="more options for the studio network, in one string")
    p.add_argument("--live", default="", help="more options for the live network, in one string")
    p.add_argument("--teacher-f1", type=float, default=0.90, help="the studio network teaches only if it is at least this good on the validation voices")
    p.add_argument("extra", nargs="*", help="more options for zn.train, after --")
    a = p.parse_args()
    t0 = time.time()
    common = ["--device", a.device, *a.extra]
    stop = train.RUNS / "stop"
    stop.unlink(missing_ok=True)
    if a.preflight != "no":
        preflight(a, common)
        if a.preflight == "only":
            return
    one(["studio", "--minutes", f"{a.minutes * a.share}", "--name", "studio" + a.tag, *common, *a.studio.split()])
    if not stop.exists():
        good = torch.load(train.RUNS / ("studio" + a.tag) / "best.pt", map_location="cpu", weights_only=True)["quality"]
        teacher = []
        if good >= a.teacher_f1:
            train.label("studio" + a.tag, a.device)
            teacher = ["--teacher", "studio" + a.tag]
        else:
            print(f"the studio network is too weak to teach (F1 {good:.3f}): the live one learns from the labels alone", flush=True)
        gc.collect()
        if a.device == "cuda":
            torch.cuda.empty_cache()
        one(["live", "--minutes", f"{a.minutes * (1 - a.share)}", "--name", "live" + a.tag, *teacher, *common, *a.live.split()])
    print(f"session: {(time.time() - t0) / 60:.1f} min in all", flush=True)


if __name__ == "__main__":
    main()
