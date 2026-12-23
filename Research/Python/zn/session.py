"""The whole training in one go, within a total time: the studio network, its labels for the recordings without labels, the
live network that learns from both.

    python -m zn.session --minutes 21          (from Research/Python, with a Python that has torch and CUDA)

Before that a rehearsal: everything at its real size, all the material, both networks, labels and checks, but only some dozen
steps of training each. What would break after twenty minutes breaks in the first two, and since every part is timed, it says
how long the whole session is going to take.

A file Research/Generated/neural/runs/stop ends the session after the network in work has saved its best weights."""
from __future__ import annotations

import argparse
import gc
import shutil
import time

import torch

from . import train


def one(arguments):
    """Trains one network; what each part of it took."""
    t = train.Trainer(train.parser().parse_args(arguments))
    t.run()
    seconds = t.seconds
    del t
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return seconds


def rehearsal(a, common):
    """The whole session on the real device with a few steps. Prints how long the real one takes."""
    few = ["--steps", str(a.rehearsal), "--checks", "1"]
    options = train.parser().parse_args(["studio", *common])
    t0 = time.time()
    studio = one(["studio", "--name", "rehearsal_studio", *common, *a.studio.split(), *few])
    t1 = time.time()
    train.label("rehearsal_studio", a.device, options.limit, options.valid_seconds)
    labels = time.time() - t1
    live = one(["live", "--name", "rehearsal_live", "--teacher", "rehearsal_studio", *common, *a.live.split(), *few])
    for name in ("rehearsal_studio", "rehearsal_live"):
        shutil.rmtree(train.RUNS / name, ignore_errors=True)
    beside = studio["ready"] + live["ready"] + labels + options.checks * (studio["check"] + live["check"])
    print(f"rehearsal passed in {time.time() - t0:.0f} s. Studio {1000 * studio['step']:.0f} ms a step, live {1000 * live['step']:.0f} ms a step.\n"
          f"{a.minutes:.0f} min of training: {60 * a.minutes * a.share / studio['step']:.0f} steps of the studio network, {60 * a.minutes * (1 - a.share) / live['step']:.0f} of the live one; "
          f"beside it {beside:.0f} s (loading {studio['ready'] + live['ready']:.0f}, labels {labels:.0f}, {options.checks} checks each {studio['check'] + live['check']:.0f}).\n"
          f"The session takes {a.minutes + beside / 60:.1f} minutes.", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=21.0, help="of training, both networks together")
    p.add_argument("--share", type=float, default=0.42, help="part of it for the studio network")
    p.add_argument("--device", default="cuda")
    p.add_argument("--tag", default="")
    p.add_argument("--rehearsal", type=int, default=60, help="steps of each network in the rehearsal; 0: none")
    p.add_argument("--only-rehearsal", action="store_true")
    p.add_argument("--studio", default="", help="more options for the studio network, in one string")
    p.add_argument("--live", default="", help="more options for the live network, in one string")
    p.add_argument("--teacher-f1", type=float, default=0.90, help="the studio network teaches only if it is at least this good on the validation voices")
    p.add_argument("extra", nargs="*", help="more options for zn.train, after --")
    a = p.parse_args()
    t0 = time.time()
    common = ["--device", a.device, *a.extra]
    stop = train.RUNS / "stop"
    stop.unlink(missing_ok=True)
    if a.rehearsal or a.only_rehearsal:
        rehearsal(a, common)
        if a.only_rehearsal:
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
