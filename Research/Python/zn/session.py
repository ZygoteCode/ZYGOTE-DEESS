"""The whole training in one go, within a total time: the studio network, its labels for the recordings without labels, the
live network that learns from both.

    python -m zn.session --minutes 21          (from Research/Python, with a Python that has torch and CUDA)

A file Research/Generated/neural/runs/stop ends the session after the network in work has saved its best weights."""
from __future__ import annotations

import argparse
import gc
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


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=21.0, help="of training, both networks together")
    p.add_argument("--share", type=float, default=0.42, help="part of it for the studio network")
    p.add_argument("--device", default="cuda")
    p.add_argument("--tag", default="")
    p.add_argument("extra", nargs="*", help="more options for zn.train, after --")
    a = p.parse_args()
    t0 = time.time()
    common = ["--device", a.device, *a.extra]
    stop = train.RUNS / "stop"
    one(["studio", "--minutes", f"{a.minutes * a.share}", "--name", "studio" + a.tag, *common])
    if not stop.exists():
        train.label("studio" + a.tag, a.device)
        gc.collect()
        if a.device == "cuda":
            torch.cuda.empty_cache()
        one(["live", "--minutes", f"{a.minutes * (1 - a.share)}", "--name", "live" + a.tag, "--teacher", "studio" + a.tag, *common])
    print(f"session: {(time.time() - t0) / 60:.1f} min in all", flush=True)


if __name__ == "__main__":
    main()
