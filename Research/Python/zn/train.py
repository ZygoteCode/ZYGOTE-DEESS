"""Trains a ZNSE network within a fixed time.

    python -m zn.train studio --minutes 10                      the network that hears each sibilant to its end
    python -m zn.train studio --label                           lets it label the recordings without labels
    python -m zn.train live --minutes 10 --teacher studio       the real-time network, from the labels and from the other one

(from Research/Python, with a Python that has torch; the material comes from extract_neural.py). The clock decides: the
learning rate follows the time spent, the run ends when the time is over, everything it needs is saved in
Research/Generated/neural/runs/<name>. A file `stop` in that folder ends a run at once with its best weights."""
from __future__ import annotations

import argparse
import json
import math
import time

import torch

from . import evaluate, loss as Z, nets
from .data import STORE, Scenes, Store
from .muon import optimisers

RUNS = STORE / "runs"
LABELLED = ["ptdb.train", "vctk.train"]
PLAIN = ["vctk.plain", "tsp.plain", "songs.plain"]
NEVER = ["sung", "noise"]
VALID = ["ptdb.valid", "vctk.valid"]


class Trainer:
    def __init__(self, a):
        self.a = a
        self.dev = torch.device(a.device)
        torch.manual_seed(a.seed)
        torch.set_num_threads(a.threads)
        if self.dev.type == "cuda":
            torch.cuda.set_per_process_memory_fraction(a.memory)   # the desktop keeps the rest
        a.batch = a.batch or (96 if a.net == "live" else 48)
        a.frames = a.frames or (1536 if a.net == "live" else 1280)
        torch.backends.cudnn.benchmark = True
        self.dir = RUNS / (a.name or a.net)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.net = (nets.live(a.width or 40) if a.net == "live" else nets.studio(a.width or 80)).to(self.dev)
        if a.init:
            self.net.load_state_dict(torch.load(RUNS / a.init / "best.pt", map_location=self.dev, weights_only=True)["net"])
        self.mean = nets.build(self.net.config).to(self.dev)
        self.mean.load_state_dict(self.net.state_dict())
        self.mean.eval()
        self.amp = self.dev.type == "cuda"
        pools = LABELLED + (PLAIN if a.teacher else []) + NEVER
        self.store = Store(pools, self.dev, a.limit)
        self.valid_store = Store(VALID, self.dev, a.limit)
        if a.teacher:
            load_teacher(self.store, a.teacher)
        self.valid = [evaluate.material(self.valid_store, [p], a.valid_seconds) for p in VALID]
        self.scenes = Scenes(self.store, a.seed)
        self.voices = LABELLED + (PLAIN if a.teacher else [])
        self.anchor = {w: self.store.anchors(self.voices, w) for w in ("onsets", "others", "any")}
        self.never = self.store.anchors(NEVER, "any")
        self.opts = optimisers(self.net, a.lr, a.adam)
        self.base = [[g["lr"] for g in o.param_groups] for o in self.opts]
        self.scaler = torch.amp.GradScaler("cuda", enabled=self.amp)
        self.log = open(self.dir / "log.txt", "a", encoding="utf-8")
        self.say(f"{a.net}: {nets.count(self.net) / 1e3:.0f} k parameters, {nets.operations(self.net) / 1e3:.0f} k multiplications per ms, "
                 f"{self.store.frames / 3.6e6:.1f} h of sound in {self.store.bytes() / 2 ** 20:.0f} MB, {self.anchor['onsets'].numel()} sibilants")

    def say(self, text):
        print(text, flush=True)
        self.log.write(text + "\n")
        self.log.flush()

    def batch(self):
        B, T, s, st = self.a.batch, self.a.frames, self.scenes, self.store
        n = [int(B * f) for f in (0.55, 0.20, 0.10)]
        alone = B - sum(n)     # sounds without any sibilant, on their own
        centre = torch.cat([s.pick(self.anchor[w], c) for w, c in zip(("onsets", "others", "any"), n)] + [s.pick(self.never, alone)])
        first = st.windows(centre, T, s.rng)
        # The second sound of a scene: another voice, a singer on vowels, the environment, percussion.
        v, q = int(B * 0.45), int(B * 0.12)
        other = st.windows(torch.cat([s.pick(self.anchor["onsets"], v), s.pick(self.never, B - v - q)]), T, s.rng)
        drums = s.percussion(q, T)
        second = {k: torch.cat([other[k], drums[k]]) for k in drums}
        order = torch.randperm(B, generator=s.rng, device=self.dev)
        second = {k: t[order] for k, t in second.items()}
        x, target = s.make(first, second)
        if "teacher" in first:
            # The limits of a sibilant are known to a few milliseconds: where the studio network heard the same recording,
            # with nothing mixed in, the presence is the average of the label and of what it heard.
            on = target["on"].float()
            heard = target["alone"][:, None] & (target["cls"] != 6)
            target["soft"] = torch.where(heard, 0.5 * on + 0.5 * first["teacher"][..., 0].float() / 255, on)
        return x, target

    def rate(self, done):
        """Short warm-up, then a cosine over the time budget."""
        return min(1.0, done / 0.04 + 0.05) * (0.5 + 0.5 * math.cos(math.pi * min(1.0, done)))

    def step(self, done):
        for o, base in zip(self.opts, self.base):
            for g, lr in zip(o.param_groups, base):
                g["lr"] = lr * self.rate(done)
        with torch.no_grad():
            x, target = self.batch()
        L = len(self.net.lags)
        which = [0] if L == 1 else sorted({nets.LAGS.index(3)} | set(torch.randperm(L)[: self.a.lags].tolist()))
        with torch.autocast(self.dev.type, torch.float16, enabled=self.amp):
            out = self.net(x, which)
        parts = Z.losses(out.float(), target, [self.net.lags[i] for i in which])
        total = Z.combine(parts)
        for o in self.opts:
            o.zero_grad(set_to_none=True)
        self.scaler.scale(total).backward()
        for o in self.opts:
            self.scaler.unscale_(o)
        torch.nn.utils.clip_grad_norm_(self.net.parameters(), 5.0)
        for o in self.opts:
            self.scaler.step(o)
        self.scaler.update()
        return parts

    @torch.no_grad()
    def average(self, step):
        k = 1 - min(0.999, (1 + step) / (12 + step))
        a, b = list(self.mean.state_dict().values()), list(self.net.state_dict().values())
        f = [(p, q) for p, q in zip(a, b) if p.is_floating_point()]
        torch._foreach_lerp_([p for p, _ in f], [q for _, q in f], k)

    def check(self):
        rows = {}
        for lag in ([0] if len(self.mean.lags) == 1 else [self.mean.lags.index(k) for k in (-1, 3, 13)]):
            for name, m in zip(VALID, self.valid):
                rows[(self.mean.lags[lag], name)] = evaluate.report(self.mean, m, lag)
        return rows

    def run(self):
        a = self.a
        budget = a.minutes * 60
        t0 = time.time()
        step, best, shown = 0, 1e9, {}
        next_check = budget / a.checks if a.steps == 0 else None
        while True:
            now = time.time() - t0
            done = now / budget if a.steps == 0 else step / a.steps
            if done >= 1.0 or (self.dir / "stop").exists():
                break
            try:
                parts = self.step(done)
            except torch.cuda.OutOfMemoryError:
                a.batch = a.batch * 3 // 4
                torch.cuda.empty_cache()
                self.say(f"not enough memory on the card: batch {a.batch}")
                if a.batch < 8:
                    raise
                continue
            self.average(step)
            step += 1
            for k, v in parts.items():
                shown[k] = shown.get(k, 0.0) + v.detach()
            due = (now > next_check) if next_check else step % max(1, a.steps // a.checks) == 0
            if due:
                if next_check:
                    next_check += budget / a.checks
                rows = self.check()
                v = evaluate.score(rows.values())
                n = shown.pop("count", None)
                self.say(f"step {step}, {time.time() - t0:.0f} s, {(time.time() - t0) / step * 1000:.0f} ms/step: " + " ".join(f"{k} {float(t) / self.since(step):.3f}" for k, t in shown.items()) + f" | score {v:.4f}")
                for (lag, name), r in rows.items():
                    self.say(f"   lag {lag:+3d} {name:11s} {evaluate.line(r)}")
                shown = {}
                self.last = step
                if v < best:
                    best = v
                    self.save("best.pt", best, step)
        if step and not (self.dir / "best.pt").exists():
            self.save("best.pt", best, step)
        self.save("last.pt", best, step)
        top = f", {torch.cuda.max_memory_allocated() / 2 ** 30:.1f} GB on the card" if self.amp else ""
        self.say(f"finished: {step} steps in {time.time() - t0:.0f} s, {step * a.batch * a.frames / 3.6e6:.0f} h of scenes, best score {best:.4f}{top}")

    last = 0

    def since(self, step):
        return max(1, step - self.last)

    def save(self, name, best, step):
        torch.save({"net": self.mean.state_dict(), "config": self.net.config, "best": best, "step": step, "arguments": vars(self.a)}, self.dir / name)


def load(name, device="cpu"):
    s = torch.load(RUNS / name / "best.pt", map_location=device, weights_only=True)
    net = nets.build(s["config"]).to(device)
    net.load_state_dict(s["net"])
    return net.eval()


def label(name, device, limit=None, block=600_000):
    """The studio network listens to every recording and writes down what it hears, millisecond by millisecond."""
    net = load(name, device)
    out = {}
    for pool in LABELLED + PLAIN:
        s = Store([pool], torch.device(device), limit)
        parts = []
        for a in range(0, s.frames, block):
            # Ten minutes at a time, with what the network needs on both sides.
            i, j = max(0, a - net.past), min(s.frames, a + block + net.future)
            o = evaluate.outputs(net, evaluate.inputs(s, torch.arange(i, j, device=s.device))[0], 0)[a - i: a - i + min(block, s.frames - a)]
            mu, sc = nets.level(o)
            parts.append(torch.stack([torch.sigmoid(o[:, 0]) * 255, (mu + 45.0) * 4, (sc - 0.35) * 25], 1).round().clamp(0, 255).to(torch.uint8).cpu())
        out[pool] = torch.cat(parts)
        print(pool, out[pool].shape[0], "ms;", f"{100 * float((out[pool][:, 0] > 127).float().mean()):.1f} % sibilant", flush=True)
    torch.save(out, RUNS / name / "labels.pt")


def load_teacher(store, name):
    """Soft labels for every voice; for the recordings without labels also the hard ones: where p > 1/2 a sibilant sounds,
    and nothing is said about the instants the studio network is not sure of."""
    t = torch.load(RUNS / name / "labels.pt", weights_only=True)
    full = torch.zeros(store.frames, 3, dtype=torch.uint8, device=store.device)
    at = 0
    for i, pool in enumerate(store.names):
        m = store.pool == i
        n = int(store.length[m].sum())
        if pool in t:
            v = t[pool][:n].to(store.device)
            full[at: at + n] = v
            if pool in PLAIN:
                p = v[:, 0].float() / 255
                on = p > 0.5
                edge = torch.diff(torch.cat([on.new_zeros(1), on]).int())
                idx = torch.arange(n, device=store.device)
                start = torch.cummax(torch.where(edge == 1, idx, torch.full_like(idx, -1)), 0).values
                back = torch.diff(torch.cat([on, on.new_zeros(1)]).int()).flip(0)
                stop = (n - 1) - torch.cummax(torch.where(back == -1, idx, torch.full_like(idx, -1)), 0).values.flip(0)
                since, left = idx - start, stop - idx
                short = (since + left + 1) < 15           # not a sibilant, and not trusted either
                on = on & ~short
                store.since[at: at + n] = torch.where(on, since, torch.full_like(since, -1)).to(store.since.dtype)
                store.left[at: at + n] = torch.where(on, left, torch.full_like(left, -1)).to(store.left.dtype)
                cls = torch.where(on, torch.zeros_like(idx), torch.full_like(idx, 6))
                unsure = ((p > 0.15) & (p < 0.85)) | (short & (p > 0.5))
                store.cls[at: at + n] = torch.where(unsure, torch.full_like(cls, -1), cls).to(store.cls.dtype)
        at += n
    store.teacher = full


def parser():
    p = argparse.ArgumentParser()
    p.add_argument("net", choices=["live", "studio"])
    p.add_argument("--minutes", type=float, default=10)
    p.add_argument("--steps", type=int, default=0, help="a fixed number of steps instead of a time (dry runs)")
    p.add_argument("--batch", type=int, default=0, help="0: 96 live, 48 studio")
    p.add_argument("--frames", type=int, default=0, help="milliseconds of a scene; 0: 1536 live, 1280 studio")
    p.add_argument("--memory", type=float, default=0.74, help="share of the card's memory it may use")
    p.add_argument("--threads", type=int, default=2)
    p.add_argument("--width", type=int, default=0)
    p.add_argument("--lags", type=int, default=3, help="lags trained in a step, besides the 3 ms of the default")
    p.add_argument("--lr", type=float, default=0.08)
    p.add_argument("--adam", type=float, default=3e-3)
    p.add_argument("--device", default="cuda")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--checks", type=int, default=12)
    p.add_argument("--limit", type=int, default=None, help="milliseconds of every pool (dry runs)")
    p.add_argument("--valid-seconds", type=int, default=1500)
    p.add_argument("--teacher", default="")
    p.add_argument("--init", default="")
    p.add_argument("--name", default="")
    p.add_argument("--label", action="store_true")
    return p


def main():
    a = parser().parse_args()
    if a.label:
        return label(a.name or a.net, a.device, a.limit)
    Trainer(a).run()


if __name__ == "__main__":
    main()
