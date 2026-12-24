"""Trains a ZNSE network within a fixed time.

    python -m zn.train studio --minutes 10                      the network that hears each sibilant to its end
    python -m zn.train studio --label                           lets it label the recordings without labels
    python -m zn.train live --minutes 10 --teacher studio       the real-time network, from the labels and from the other one

(from Research/Python, with a Python that has torch; the material comes from extract_neural.py). The clock decides: the
learning rate follows the time spent, the run ends when the time is over, everything it needs is saved in
Research/Generated/neural/runs/<name>. A file `stop` in runs/ or in that folder ends a run at
once, with a last check, and saves it."""
from __future__ import annotations

import argparse
import gc
import math
import queue
import threading
import time

import torch

from . import evaluate, judge, loss as Z, nets
from .data import DOUBT, EARLY, GATE, IGNORE, OTHER, ROOT, SIB, STORE, Scenes, Store
from .muon import optimisers

RUNS = ROOT / "Research" / "Generated" / "neural" / "runs"
LABELLED = ["ptdb.train", "vctk.train"]
PLAIN = ["vctk.plain", "tsp.plain", "songs.plain", "books.plain"]
NEVER = ["sung", "noise", "sounds"]
VALID = ["ptdb.valid", "vctk.valid"]
SIZE = {"live": {"width": 40, "slow": 64, "maps": 6}, "studio": {"width": 64, "slow": 112, "maps": 8}}      # of the real networks
EVERY = {3: 2, -1: 3, 13: 3, 8: 4}       # every how many milliseconds a lag is read in training: the most used most often
SURE, LONG = 0.8, 30        # a sibilant written down by the studio network counts if it is that certain on average and lasts that many ms


class Ahead:
    """Makes the next scenes while the card still computes the last ones. For the computer, telling the card what to do takes as
    long as doing it takes the card, and the scenes are half of it. They are the same scenes in the same order as without this."""

    def __init__(self, make, depth):
        self.ready, self.over = queue.Queue(depth), False
        self.thread = threading.Thread(target=self.work, args=(make,), daemon=True)
        self.thread.start()

    @torch.no_grad()
    def work(self, make):
        while not self.over:
            try:
                made = make()
            except BaseException as error:      # raised again where the scene is wanted
                made = error
            while not self.over:
                try:
                    self.ready.put(made, timeout=0.2)
                    break
                except queue.Full:
                    pass

    def __call__(self):
        made = self.ready.get()
        if isinstance(made, BaseException):
            raise made
        return made

    def close(self):
        self.over = True
        self.thread.join()
        while not self.ready.empty():
            self.ready.get_nowait()


class Trainer:
    def __init__(self, a):
        began = time.time()
        self.a = a
        for name, value in (v.split("=") for v in a.loss):      # trials of another loss
            if name in Z.WEIGHTS:
                Z.WEIGHTS[name] = float(value)
            else:
                setattr(Z, name.upper(), type(getattr(Z, name.upper()))(float(value)))
        self.dev = torch.device(a.device)
        torch.manual_seed(a.seed)
        torch.set_num_threads(a.threads)
        self.amp = self.dev.type == "cuda"
        if self.amp:
            gc.collect()
            torch.cuda.empty_cache()        # what an earlier part of the session has left
            free, whole = torch.cuda.mem_get_info()
            if free < 0.95 * a.memory * whole:
                raise SystemExit(f"nothing started: only {free / 2 ** 30:.1f} GB of the card are free, somebody else is using it")
            torch.cuda.set_per_process_memory_fraction(a.memory)   # the desktop keeps the rest
            torch.cuda.reset_peak_memory_stats()
            torch.backends.cudnn.benchmark = True
        a.batch = a.batch or (96 if a.net == "live" else 48)
        a.frames = a.frames or (1536 if a.net == "live" else 1280)
        self.dir = RUNS / (a.name or a.net)
        self.dir.mkdir(parents=True, exist_ok=True)
        for old in ("best.pt", "last.pt", "labels.pt", "stop"):       # a run never ends up with the weights of another one
            (self.dir / old).unlink(missing_ok=True)
        self.log = open(self.dir / "log.txt", "w", encoding="utf-8")
        self.net = build(a).to(self.dev)
        if a.init:
            self.net.load_state_dict(torch.load(RUNS / a.init / "best.pt", map_location=self.dev, weights_only=True)["net"])
        self.mean = nets.build(self.net.config).to(self.dev)
        self.mean.load_state_dict(self.net.state_dict())
        self.mean.eval()
        self.store = Store(LABELLED + (PLAIN if a.teacher else []) + NEVER, self.dev, a.limit)
        self.store.early = a.early
        if a.teacher:
            load_teacher(self.store, a.teacher)
        self.scenes = Scenes(self.store, a.seed, gate=a.gate)
        self.quality = 0.0
        self.dice = torch.Generator()
        self.dice.manual_seed(a.seed + 2)
        voices = LABELLED + (PLAIN if a.teacher else [])
        self.anchor = {w: self.store.anchors(LABELLED if w == "others" else voices, w) for w in ("onsets", "others", "any")}
        self.never = self.store.anchors(NEVER, "any")
        self.opts = optimisers(self.net, a.lr, a.adam, fused=self.amp)
        self.base = [[g["lr"] for g in o.param_groups] for o in self.opts]
        self.scaler = torch.amp.GradScaler("cuda", init_scale=4096.0, enabled=self.amp)
        self.both = [(p, q) for p, q in zip(self.mean.state_dict().values(), self.net.state_dict().values()) if p.is_floating_point()]
        ahead = a.ahead if a.ahead >= 0 else 2 * self.amp
        self.ahead = Ahead(self.batch, ahead) if ahead else None
        self.scene = self.ahead or self.batch
        self.seconds = {"ready": time.time() - began}       # what each part of the run takes, beside the training itself
        self.say(f"{a.net}: ready in {self.seconds['ready']:.0f} s, {nets.count(self.net) / 1e3:.0f} k parameters, {nets.operations(self.net) / 1e3:.0f} k multiplications per ms, "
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
        beats = max(1, B // 25)      # and percussion on its own in place of some of them
        first = joined({k: t[: B - beats] for k, t in first.items()}, s.percussion(beats, T))
        # The second sound of a scene: another voice, a singer on vowels, the environment, percussion.
        v, q = int(B * 0.45), int(B * 0.12)
        other = st.windows(torch.cat([s.pick(self.anchor["onsets"], v), s.pick(self.never, B - v - q)]), T, s.rng)
        second = joined(other, s.percussion(q, T))
        order = torch.randperm(B, generator=s.rng, device=self.dev)
        second = {k: t[order] for k, t in second.items()}
        x, target = s.make(first, second)
        if "heard" in first:
            # In a recording without labels, with nothing mixed in, the presence is what the studio network heard, doubts
            # included. A recording with labels keeps them as they are: averaged with what was heard there, every stop the studio
            # network takes for a sibilant would be taught as half a one.
            # Under the noise or the room of this scene, or behind its gate: not there any more.
            drowned = ((target["since"] < 10 ** 6) & ~target["on"]) | target["closed"]
            target["soft"] = torch.where(first["pseudo"] & target["alone"][:, None] & ~drowned, first["heard"].float() / 255, target["on"].float())
        return x, target

    def rate(self, done):
        """Short warm-up, then straight down to zero over the time budget."""
        return min(1.0, done / 0.02 + 0.05) * max(0.0, 1.0 - done)

    def step(self, done):
        for o, base in zip(self.opts, self.base):
            for g, lr in zip(o.param_groups, base):
                g["lr"] = lr * self.rate(done)
        with torch.no_grad():
            x, target = self.scene()
        read = []
        with torch.autocast(self.dev.type, torch.float16, enabled=self.amp):
            h = self.net.features(x)
            for i, k in enumerate(self.net.lags):
                every = 1 if len(self.net.lags) == 1 else EVERY.get(k, 6)
                first = int(torch.randint(0, every, (1,), generator=self.dice))
                read.append((k, first, every, self.net.answer(h[:, first::every], i)))
        parts = Z.losses(read, target)
        for o in self.opts:
            o.zero_grad(set_to_none=True)
        self.scaler.scale(Z.combine(parts)).backward()
        for o in self.opts:      # each on its own: a corrupt gradient of one must not reach the other through a common norm
            self.scaler.unscale_(o)
            torch.nn.utils.clip_grad_norm_([p for g in o.param_groups for p in g["params"]], 5.0)
        for o in self.opts:
            self.scaler.step(o)
        self.scaler.update()
        return parts

    @torch.no_grad()
    def average(self, step):
        """Average of the weights over the last tenth of the run so far."""
        k = 1 - min(0.999, (1 + step) / (12 + step))
        torch._foreach_lerp_([p for p, _ in self.both], [q for _, q in self.both], k)

    @torch.no_grad()
    def settle(self, batches):
        """The running statistics of the normalisation were gathered while the weights moved, each batch by other weights than the
        averaged ones: they are measured anew, for the averaged weights, as a plain mean over fresh scenes."""
        norms = [m for m in self.mean.modules() if isinstance(m, torch.nn.modules.batchnorm._BatchNorm)]
        for m in norms:
            m.reset_running_stats()
            m.momentum = None
            m.train()
        for _ in range(batches):
            x, _ = self.scene()
            with torch.autocast(self.dev.type, torch.float16, enabled=self.amp):
                self.mean.features(x)
        for m in norms:
            m.momentum = 0.02
            m.eval()

    def check(self):
        """What the averaged network makes of the plug-in, on voices that are not trained on."""
        lags = [0] if len(self.mean.lags) == 1 else [-1, 3, 13]
        return {(k, pool): r for k in lags for pool, r in judge.reports(self.mean, VALID, k, self.a.valid_seconds).items()}

    def run(self):
        a = self.a
        budget = a.minutes * 60
        due = [i / a.checks for i in range(1, a.checks)]     # and once more at the very end
        best, step, shown, count = 1e9, 0, {}, 0
        t0, paused = time.time(), 0.0                        # checks do not count as training
        told = t0
        while True:
            done = (time.time() - t0 - paused) / budget if a.steps == 0 else step / a.steps
            stop = (RUNS / "stop").exists() or (self.dir / "stop").exists()
            if done >= 1.0 or stop or (due and done >= due[0]):
                if self.amp:
                    torch.cuda.synchronize()
                t1 = time.time()
                trained = t1 - t0 - paused
                self.settle(48 if self.amp else 12)
                rows = self.check()
                v = judge.score(rows.values())
                self.say(f"step {step}, {trained:.0f} s, {trained / max(1, step) * 1000:.0f} ms/step: " + " ".join(f"{k} {float(t) / max(1, count):.3f}" for k, t in shown.items())
                         + f" | scale {self.scaler.get_scale():.0f} | score {v:.4f}")
                for (k, name), r in rows.items():
                    self.say(f"   lag {k:+3d} {name:11s} {judge.line(r)}")
                if not math.isfinite(v):
                    raise SystemExit("the network is broken: its answers are not numbers")
                if v < best:
                    best = v
                    self.quality = min(r["f1"] for r in rows.values())
                    self.save("best.pt", best, step)
                self.save("last.pt", best, step)
                shown, count = {}, 0
                due = due[1:]
                self.seconds["check"] = time.time() - t1
                paused += time.time() - t1
                if done >= 1.0 or stop:
                    break
                continue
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
            count += 1
            for k, v in parts.items():
                shown[k] = shown.get(k, 0.0) + v.detach()
            if time.time() - told > 30:      # the only time the computer waits for the card
                told = time.time()
                self.say(f"   {100 * done:3.0f} %, step {step}, {1000 * (told - t0 - paused) / step:.0f} ms/step, presence {float(shown['presence']) / count:.3f}")
        top = f", {torch.cuda.max_memory_allocated() / 2 ** 30:.1f} GB on the card" if self.amp else ""
        self.say(f"finished: {step} steps, {time.time() - t0:.0f} s in all, {step * a.batch * a.frames / 3.6e6:.0f} h of scenes, best score {best:.4f}{top}")
        self.seconds["step"] = (time.time() - t0 - paused) / max(1, step)
        self.log.close()
        if self.ahead:
            self.ahead.close()

    def save(self, name, best, step):
        t = self.dir / (name + ".tmp")
        torch.save({"net": self.mean.state_dict(), "config": self.net.config, "best": best, "step": step, "quality": self.quality, "arguments": vars(self.a)}, t)
        t.replace(self.dir / name)


def joined(a, b):
    """Windows a, then windows b, which may lack what only recordings have."""
    return {k: torch.cat([t, b[k] if k in b else torch.zeros((b["L"].shape[0], *t.shape[1:]), dtype=t.dtype, device=t.device)]) for k, t in a.items()}


def build(a):
    size = [SIZE[a.net][n] if getattr(a, n) is None else getattr(a, n) for n in ("width", "slow", "maps")]
    return (nets.studio if a.net == "studio" else nets.live)(*size)


def load(name, device="cpu"):
    s = torch.load(RUNS / name / "best.pt", map_location=device, weights_only=True)
    net = nets.build(s["config"]).to(device)
    net.load_state_dict(s["net"])
    return net.eval()


def label(name, device, limit=None, seconds=600, block=600_000):
    """The studio network listens to the recordings without labels and writes down, millisecond by millisecond, how likely it is that
    a sibilant sounds and which kind of sound it would be otherwise.

    Its logit is first turned into true log-odds (judge.calibration): it was trained on scenes full of starts and of hard cases,
    and what it calls an even chance comes true one time in four in a recording. A probability that is true on average teaches the
    same thing as a label, with less chance in it; one that is not teaches doubts nobody has."""
    began = time.time()
    net = load(name, device)
    _, (slope, offset) = judge.answers(net, VALID, net.lags[0], seconds)
    out = {}
    for pool in PLAIN:
        s = Store([pool], torch.device(device), limit)
        parts = []
        for a in range(0, s.frames, block):
            # Ten minutes at a time, with what the network needs on both sides.
            i, j = max(0, a - net.past), min(s.frames, a + block + net.future)
            o = evaluate.outputs(net, evaluate.inputs(s, torch.arange(i, j, device=s.device)), 0)[a - i: a - i + min(block, s.frames - a)]
            p = (torch.sigmoid(slope * o[:, 0] + offset) * 255).round()
            parts.append(torch.stack([p.to(torch.uint8), (o[:, nets.KIND].argmax(1) + 1).to(torch.uint8)], 1).cpu())
        out[pool] = torch.cat(parts)
        del s
        print(pool, out[pool].shape[0], "ms;", f"{100 * float((out[pool][:, 0] > 127).float().mean()):.1f} % sibilant", flush=True)
    torch.save(out, RUNS / name / "labels.pt")
    print(f"labels: {time.time() - began:.0f} s, logit x {slope:.2f} {offset:+.2f}", flush=True)


def load_teacher(store, name):
    """Puts what the studio network heard (label()) in the place of the labels that some recordings lack.

    A sibilant counts if the network is SURE of it on average and it lasts LONG ms: on voices with labels that leaves out one true
    sibilant in sixteen and more than half of what is none, a stop that hisses or an /f/. What is left out is not judged at all.
    Where nothing sounds like a sibilant, its guess of the kind of sound gives stops and soft fricatives the weight they have in a
    recording with labels."""
    t = torch.load(RUNS / name / "labels.pt", weights_only=True)
    store.heard = torch.zeros(store.frames, dtype=torch.uint8, device=store.device)
    at = 0
    for i, pool in enumerate(store.names):
        n = int(store.length[store.pool == i].sum())
        if pool in t:
            p, kind = t[pool][:n].to(store.device).unbind(1)
            store.heard[at: at + n] = p
            on = p > 127
            idx = torch.arange(n, device=store.device)
            none, off = torch.full_like(idx, -1), on.new_zeros(1)
            begins, ends = on & ~torch.cat([off, on[:-1]]), on & ~torch.cat([on[1:], off])
            start = torch.cummax(torch.where(begins, idx, none), 0).values
            stop = (n - 1) - torch.cummax(torch.where(ends.flip(0), idx, none), 0).values.flip(0)
            total = torch.cat([idx.new_zeros(1), torch.cumsum(p, 0)])
            length = stop - start + 1
            certain = (total[(stop + 1).clamp(0, n)] - total[start.clamp(min=0)]).float() > SURE * 255 * length
            since, left = idx - start - store.early, stop - idx        # windows() adds those milliseconds again
            inside = on & certain & (length - store.early >= LONG) & (since >= 0)
            cls = torch.where(p < DOUBT[0], kind.to(store.cls.dtype), torch.full_like(store.cls[at: at + n], OTHER))
            cls = torch.where(on, torch.full_like(cls, IGNORE), cls)
            store.cls[at: at + n] = torch.where(inside, torch.full_like(cls, SIB), cls)
            store.since[at: at + n] = torch.where(inside, since, none).to(store.since.dtype)
            store.left[at: at + n] = torch.where(inside, left, none).to(store.left.dtype)
        at += n
    store.pseudo = torch.tensor([m in PLAIN for m in store.names], device=store.device)[store.pool]


def parser():
    p = argparse.ArgumentParser()
    p.add_argument("net", choices=["live", "studio"])
    p.add_argument("--minutes", type=float, default=10)
    p.add_argument("--steps", type=int, default=0, help="a fixed number of steps instead of a time (dry runs)")
    p.add_argument("--batch", type=int, default=0, help="0: 96 live, 48 studio")
    p.add_argument("--frames", type=int, default=0, help="milliseconds of a scene; 0: 1536 live, 1280 studio")
    p.add_argument("--memory", type=float, default=0.74, help="share of the card's memory it may use")
    p.add_argument("--threads", type=int, default=2)
    p.add_argument("--ahead", type=int, default=-1, help="scenes made ahead of time; -1: two on a card, none on a processor")
    p.add_argument("--width", type=int, help="of the fast layers; without these three: the real networks (SIZE)")
    p.add_argument("--lr", type=float, default=0.08)
    p.add_argument("--adam", type=float, default=3e-3)
    p.add_argument("--device", default="cuda")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--checks", type=int, default=4, help="how often the judge is asked, the end included")
    p.add_argument("--slow", type=int, help="width of the slow stack (0: none)")
    p.add_argument("--maps", type=int, help="maps of the band detector in front (0: none)")
    p.add_argument("--limit", type=int, default=None, help="milliseconds of every pool (dry runs)")
    p.add_argument("--valid-seconds", type=int, default=600)
    p.add_argument("--early", type=int, default=EARLY, help="a sibilant counts from this many ms before its label")
    p.add_argument("--gate", type=float, default=GATE, help="share of the scenes behind a noise gate, and of those with a pause cut out by hand")
    p.add_argument("--loss", nargs="*", default=[], help="name=value: another weight, caution or q (trials)")
    p.add_argument("--teacher", default="")
    p.add_argument("--init", default="")
    p.add_argument("--name", default="")
    p.add_argument("--label", action="store_true")
    return p


def main():
    a = parser().parse_args()
    if a.label:
        return label(a.name or a.net, a.device, a.limit, a.valid_seconds)
    Trainer(a).run()


if __name__ == "__main__":
    main()
