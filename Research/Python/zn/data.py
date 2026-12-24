"""Training scenes made on the graphics card from band levels (extract_neural.py), a few milliseconds per hundred seconds
of sound. The whole collection stays in the card's memory; nothing is read or decoded while training.

A third-octave level is the logarithm of a power, so what happens to a recording on its way to a de-esser is arithmetic:

    equaliser, microphone       add a curve over the bands
    compressor                  add one number per instant, the same for all bands
    two sounds together         add powers (the cross term averages out within a band and a millisecond)
    room                        convolve powers with exponential decays, one per band
    background noise            add powers that fluctuate like noise in a band of that width
    noise gate                  add one number per instant once more, down to nothing in the pauses

The labels follow by the same arithmetic: how loud each sibilant is after all this, and which share of every band is its."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

ROOT = Path(__file__).resolve().parents[3]
STORE = ROOT / "Research" / "Generated" / "neural_v2"     # with the limits of sharpen_labels.py
CENTRES = torch.tensor([125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000, 12500, 16000.0])
OCTAVE = torch.log2(CENTRES / 1000.0)
FLOOR = -120.0
PRIOR = torch.tensor([-33.0, -30.0, -27.0, -24.0, -22.0, -22.0, -23.0, -26.0, -31.0, -40.0])  # NeuralFrontEnd::kSibilantPrior
SIB, NONSIB, VOWEL, PLOSIVE, BREATH, SILENCE = range(6)
OTHER = 6               # not a sibilant, kind unknown: singing on vowels, environment sounds, percussion
IGNORE, UNLABELLED = -1, -2
NEVER = ("sung", "noise", "sounds")  # pools without a single sibilant
EARLY = 4               # ms: a sibilant counts from this long before its labelled start (Store.windows)
GATE = 0.06             # share of the scenes behind a noise gate, and as many with a pause cut out by hand (Scenes.gate)
DOUBT = (25, 230)       # between these (of 255) the studio network does not know whether a sibilant sounds
KEYS = {"bands": torch.uint8, "voice": torch.uint8, "memory": torch.uint8, "trust": torch.uint8, "cls": torch.int8, "since": torch.int16, "left": torch.int16}


def db(p):
    return 10.0 * torch.log10(p.clamp(min=1e-12))


def power(l):
    return torch.exp(l * 0.2302585093)


class Store:
    """Pools one after the other in the memory of the device."""

    def __init__(self, pools, device, limit=None):
        self.device = device
        files = [np.load(STORE / f"{name}.npz") for name in pools]
        index, at = [], 0
        for z in files:
            start, length = z["start"], z["length"]
            if limit is not None and start[-1] + length[-1] > limit:
                keep = max(1, int(np.searchsorted(start + length, limit)))
                start, length = start[:keep], length[:keep]
            index.append((start, length, at, int(start[-1] + length[-1])))
            at += index[-1][3]
        # Straight into the memory of the card, one array of one pool at a time: the computer never holds two copies.
        for k, t in KEYS.items():
            step = 8 if k in ("memory", "trust") else 1
            shape = files[0][k].shape[1:]
            whole = torch.empty((at // step, *shape), dtype=t, device=device)
            for name, z, (_, _, a, n) in zip(pools, files, index):
                if k == "cls" and name in NEVER:
                    whole[a: a + n] = OTHER
                else:
                    whole[a // step: (a + n) // step] = torch.from_numpy(z[k][: n // step]).to(device)
            setattr(self, k, whole)
        self.start = torch.cat([torch.from_numpy(s) + a for s, _, a, _ in index]).to(device)
        self.length = torch.cat([torch.from_numpy(l) for _, l, _, _ in index]).to(device)
        self.pool = torch.cat([torch.full((s.size,), i) for i, (s, _, _, _) in enumerate(index)]).to(device)
        self.names = list(pools)
        self.frames = at
        self.heard = None       # by the studio network, in the recordings without labels (train.load_teacher)
        self.early = EARLY

    def bytes(self):
        return sum(getattr(self, k).numel() * getattr(self, k).element_size() for k in KEYS)

    def anchors(self, pools, want):
        """Frames around which windows are cut. want: "onsets", "others" (bursts, soft fricatives, breaths) or "any"."""
        member = torch.isin(self.pool, torch.tensor([self.names.index(p) for p in pools if p in self.names], device=self.device))
        inside = torch.zeros(self.frames + 1, dtype=torch.int8, device=self.device)
        inside[self.start[member]] += 1
        inside[self.start[member] + self.length[member]] -= 1
        inside = torch.cumsum(inside[:-1], 0, dtype=torch.int8) > 0       # 64 bits per millisecond would fill the card
        if want == "onsets":
            return torch.nonzero(inside & (self.since == 0))[:, 0]
        if want == "others":
            c = self.cls
            first = torch.cat([torch.ones(1, dtype=torch.bool, device=self.device), c[1:] != c[:-1]])
            return torch.nonzero(inside & first & ((c == PLOSIVE) | (c == NONSIB) | (c == BREATH)))[:, 0]
        some = torch.arange(0, self.frames, 97, device=self.device)
        return some[inside[some]]

    def windows(self, centre, T, rng):
        """Windows of T frames that contain `centre`, inside its recording as far as that is long enough."""
        s = torch.searchsorted(self.start, centre, right=True) - 1
        first, last = self.start[s], self.start[s] + self.length[s] - T
        a = centre - (torch.rand(centre.shape, generator=rng, device=self.device) * T).long()
        a = torch.maximum(torch.minimum(a, last), first) // 8 * 8
        index = a[:, None] + torch.arange(T, device=self.device)
        valid = index < (self.start[s] + self.length[s])[:, None]
        index = index.clamp(max=self.frames - 1)
        w = {k: getattr(self, k)[index // 8 if k in ("memory", "trust") else index] for k in KEYS}
        out = {"L": w["bands"].float() / 2 + FLOOR, "r": w["voice"].float() / 2 + FLOOR, "M": w["memory"].float() / 2.5 - 80.0,
               "trust": w["trust"].float() / 255, "cls": w["cls"].long(), "since": w["since"].long(), "left": w["left"].long()}
        out["L"] = torch.where(valid[..., None], out["L"], torch.full_like(out["L"], FLOOR))
        out["cls"] = torch.where(valid, out["cls"], torch.full_like(out["cls"], UNLABELLED))
        out["since"] = torch.where(valid, out["since"], torch.full_like(out["since"], -1))
        out["left"] = torch.where(valid, out["left"], torch.full_like(out["left"], -1))
        out["valid"] = valid
        if self.early:
            # Where exactly a sibilant starts nobody can say to the millisecond, and a network asked for it answers with a doubt
            # that costs the first milliseconds of every one. The label marks the middle of the rise: the last few milliseconds
            # before it are already its noise, and a gain that moves there is not heard. They are counted as part of it, so the
            # doubt about the instant falls before the start and only the doubt about what it is remains. Not so after a stop or
            # an /f/ ("cats", "books"): what sounds there is their noise, loud and to be left alone.
            since, left, inside = out["since"], out["left"], out["since"] >= 0
            own = (out["cls"] == PLOSIVE) | (out["cls"] == NONSIB)
            front, begins = since == 0, torch.zeros_like(inside)      # the first millisecond of every sibilant, moving back
            since = torch.where(inside, since + self.early, since)
            for j in range(1, self.early + 1):
                taken = F.pad(front[:, 1:], (0, 1)) & ~inside & ~own & valid
                begins = begins | (front & ~F.pad(taken[:, :-1], (1, 0)))
                left = torch.where(taken, F.pad(left[:, 1:], (0, 1)) + 1, left)
                since = torch.where(taken, torch.full_like(since, self.early - j), since)
                front = taken
            out["since"] = torch.where(begins | front, torch.zeros_like(since), since)       # 0: here it begins, always
            out["left"] = left
            out["cls"] = torch.where((since >= 0) & ~inside, torch.full_like(out["cls"], SIB), out["cls"])
        if self.heard is not None:
            out["heard"] = self.heard[index]            # probability of a sibilant, of 255
            out["pseudo"] = self.pseudo[s][:, None]     # this recording has no labels of its own
        return out


def exponential(p, a):
    """y[t] = a y[t-1] + (1 - a) p[t] along dimension 1, in log2(T) parallel steps; a: batch x 1 x bands."""
    y, k = p * (1 - a), 1
    while k < p.shape[1]:
        y = y + a ** k * F.pad(y, (0, 0, k, 0))[:, :-k]
        k *= 2
    return y


class Scenes:
    def __init__(self, store, seed=0, strength=1.0, gate=GATE):
        self.store, self.dev, self.strength, self.gated = store, store.device, strength, gate
        self.rng = torch.Generator(self.dev)
        self.rng.manual_seed(seed)
        self.choice = torch.Generator()     # for what the computer has to know: asking the card would make it wait
        self.choice.manual_seed(seed + 1)
        self.octave = OCTAVE.to(self.dev)
        self.prior = PRIOR.to(self.dev)
        self.width = (0.2316 * CENTRES * 0.001).to(self.dev)  # independent values per millisecond in a band

    def u(self, *shape, lo=0.0, hi=1.0):
        return lo + (hi - lo) * torch.rand(shape, generator=self.rng, device=self.dev)

    def n(self, *shape):
        return torch.randn(shape, generator=self.rng, device=self.dev)

    def percussion(self, B, T):
        """Hats, cymbals, snares: noise that starts within a millisecond and decays, again and again in time. Alone it is
        what de-essers on a mix take for a sibilant."""
        t = torch.arange(T, device=self.dev).float()[None, :, None]
        L = torch.zeros(B, T, 22, device=self.dev)
        for _ in range(2):
            period = self.u(B, 1, 1, lo=90.0, hi=600.0)
            phase = (t + 600.0 * self.u(B, 1, 1)) % period
            decay = torch.exp(self.u(B, 1, 1, lo=math.log(4.0), hi=math.log(220.0)))
            at, wide = self.u(B, 1, 1, lo=1.0, hi=3.8), self.u(B, 1, 1, lo=0.5, hi=2.5)
            shape = -4.3 * ((self.octave - at) / wide) ** 2
            L = L + power(shape - 4.343 * phase / decay + 6.0 * self.n(B, 1, 1))
        L = db(L * torch.exp(self.n(B, T, 22) / torch.sqrt(1.0 + self.width))).clamp(min=-90.0)
        level = db(power(L).sum(-1).mean(1, keepdim=True)).expand(B, T)
        none = torch.full((B, T), -1, device=self.dev)
        return {"L": L, "r": level, "M": self.prior.expand(B, T, 10).clone(), "trust": torch.zeros(B, T, device=self.dev),
                "cls": torch.full((B, T), OTHER, device=self.dev), "since": none, "left": none.clone(), "valid": torch.ones(B, T, dtype=torch.bool, device=self.dev)}

    def pick(self, anchors, count):
        return anchors[torch.randint(0, anchors.numel(), (count,), generator=self.rng, device=self.dev)]

    # ---------------------------------------------------------------- one recording
    def chain(self, w):
        """Microphone, equaliser and compressor of one recording."""
        B, T, _ = w["L"].shape
        k = self.strength
        o = self.octave
        curve = 1.2 * k * self.n(B, 1) * o * (self.u(B, 1) < 0.8)
        for _ in range(2):
            at, wide = self.u(B, 1, lo=-3.0, hi=4.2), self.u(B, 1, lo=0.4, hi=1.6)
            curve = curve + 3.0 * k * self.n(B, 1) * torch.exp(-0.5 * ((o - at) / wide) ** 2)
        top = self.u(B, 1, lo=2.6, hi=4.0)
        curve = curve - (self.u(B, 1) < 0.15 * k) * self.u(B, 1, lo=9.0, hi=30.0) * torch.relu(o - top)
        low = self.u(B, 1, lo=-3.0, hi=-1.5)
        curve = curve - (self.u(B, 1) < 0.3 * k) * self.u(B, 1, lo=6.0, hi=24.0) * torch.relu(low - o)
        # Breaths, brought up as a singer's producer does: the recordings hold hardly any loud one.
        breath = F.avg_pool1d((w["cls"] == BREATH).float()[:, None], 21, 1, 10)[:, 0]
        L = w["L"] + curve[:, None] + ((self.u(B, 1) < 0.25 * k) * self.u(B, 1, hi=16.0) * breath)[..., None]
        # The level of the voice moves with its loudest part, the vowels.
        P = power(w["L"] - w["r"][..., None])
        voiced = torch.sigmoid(0.5 * (db(P[..., :11].sum(-1)) - db(P[..., 12:].sum(-1)) - 3)) * w["valid"]
        mean = (P * voiced[..., None]).sum(1) + 1e-6
        shift = db((mean * power(curve)).sum(1)) - db(mean.sum(1))
        r = w["r"] + shift[:, None]
        M = w["M"] + (curve[:, 12:] - shift[:, None])[:, None]
        # Compressor: level against the voice, smoothed over some milliseconds, slope above a threshold.
        on = (self.u(B, 1) < 0.45 * k).float()
        ratio, knee = self.u(B, 1, lo=0.2, hi=0.8), self.u(B, 1, lo=-22.0, hi=-4.0)
        size = int(torch.randint(5, 40, (1,), generator=self.choice))
        env = db(F.avg_pool1d(F.pad(power(L).sum(-1)[:, None], (size - 1, 0), mode="replicate"), size, 1)[:, 0]) - r
        gain = -on * ratio * torch.relu(env - knee)
        L = L + gain[..., None]
        moved = (gain * voiced).sum(1) / (voiced.sum(1) + 1e-3)
        r = r + moved[:, None]
        sibilant = db(power(M).sum(-1))
        M = M + (-on * ratio * torch.relu(sibilant - knee) - moved[:, None])[..., None]
        return dict(w, L=L, r=r, M=M)

    def gate(self, level, starts):
        """A noise gate behind the microphone in some scenes, a pause cut out by hand in as many. level: batch x time, dB of the whole
        sound against the voice; starts: how often a cut ends at an instant, against the others. Returns the gain (a power) and
        where nothing is left.

        The gate opens within a millisecond when 5 ms are above the threshold, up to 5 ms early if it looks ahead, holds, and closes.
        The cut ends where a sound begins, mostly some milliseconds before. A sibilant behind either starts as abruptly as a stop: a
        network that never heard that took it for one and left its beginning alone. Stops, /f/ and vowels start there as well, or it
        would learn that after silence there is always an S."""
        B, T = level.shape
        t = torch.arange(T, device=self.dev)
        kind = self.u(B, 1)
        threshold, hold = self.u(B, 1, lo=-36.0, hi=-10.0), torch.exp(self.u(B, 1, lo=math.log(5.0), hi=math.log(150.0)))
        release = torch.exp(self.u(B, 1, lo=math.log(3.0), hi=math.log(150.0)))
        depth = torch.where(self.u(B, 1) < 0.6, 90.0, self.u(B, 1, lo=10.0, hi=40.0))
        look = int(torch.randint(0, 6, (1,), generator=self.choice))
        over = db(F.avg_pool1d(F.pad(power(level)[:, None], (4, 0)), 5, 1)[:, 0]) > threshold
        over = torch.cat([over[:, look:], over[:, -1:].expand(-1, look)], 1)
        age = t - torch.cummax(torch.where(over, t, -10 ** 6), 1).values       # milliseconds since it was last above
        gate = power(-depth * ((age - hold) / release).clamp(0, 1))
        opens = over & F.pad(age[:, :-1] > hold, (1, 0))
        end = torch.log(starts / -torch.log(self.u(B, T).clamp(1e-9, 1 - 1e-7))).argmax(1, keepdim=True)     # drawn in proportion to starts
        end = end + self.u(B, 1, lo=-20.0, hi=8.0).long()
        hand = ((t >= end) | (t < end - self.u(B, 1, lo=80.0, hi=1500.0))).float()
        part = self.u(B, T)                                                     # it opens somewhere within a millisecond
        k = self.gated * self.strength
        gain = torch.where(kind < k, torch.where(opens, part, gate), torch.where(kind < 2 * k, torch.where(t == end, part, hand), 1.0))
        return gain, gain < 0.01

    @staticmethod
    def cut(inside, since, left, closed):
        """The sibilants a gate leaves: one that was cut starts where the gate opens and ends where it closes."""
        T = inside.shape[1]
        t = torch.arange(T, device=inside.device)
        still = inside & ~closed
        begins, ends = still & ((since == 0) | F.pad(~still[:, :-1], (1, 0))), still & ((left == 0) | F.pad(~still[:, 1:], (0, 1)))
        first = torch.cummax(torch.where(begins, t, -1), 1).values
        last = T - 1 - torch.cummax(torch.where(ends.flip(1), t, -1), 1).values.flip(1)       # T: it does not end in here
        touched = (closed & inside).any(1, keepdim=True)
        return still, torch.where(touched & still & (first >= 0), t - first, since), torch.where(touched & still & (last < T), last - t, left)

    # ---------------------------------------------------------------- a scene
    def make(self, a, b=None):
        """a: windows of voices with labels; b: windows of a second sound, or None."""
        a = self.chain(a)
        B, T, _ = a["L"].shape
        k = self.strength
        r = a["r"]
        alone = torch.ones(B, dtype=torch.bool, device=self.dev)
        direct = power(a["L"] - r[..., None])
        in_a = a["since"] >= 0
        # Power of the sibilants alone (the high bands while a sibilant sounds).
        S = direct[..., 12:] * in_a[..., None]
        cls = a["cls"].clone()
        known = cls != UNLABELLED
        extra = torch.zeros(B, T, 22, device=self.dev)
        events = [(in_a, a["since"], a["left"], direct[..., 12:])]
        if b is not None:
            b = self.chain(b)
            on = (self.u(B, 1, 1) < 0.35 * k).float()
            alone = on[:, 0, 0] == 0
            below = self.u(B, 1, lo=-3.0, hi=26.0)
            shift = power(-below)[..., None] * on
            other = power(b["L"] - b["r"][..., None]) * shift
            extra = extra + other
            in_b = (b["since"] >= 0) & (on[..., 0] > 0)
            S = S + other[..., 12:] * in_b[..., None]
            events.append((in_b, b["since"], b["left"], other[..., 12:]))
            r = r + db(1.0 + shift[..., 0])
        doubt = torch.zeros(B, T, dtype=torch.bool, device=self.dev)
        if "heard" in a:
            # In a mixture a doubt cannot be taught as a probability (what sounds there is not what the studio network heard),
            # and taught as its nearer side it would call three soft fricatives in ten a sibilant: it is not judged.
            unsure = lambda w: w["pseudo"] & (w["heard"] > DOUBT[0]) & (w["heard"] < DOUBT[1])
            doubt = unsure(a) & ~alone[:, None]
            if b is not None:
                doubt = doubt | (unsure(b) & (on[..., 0] > 0))
        P = direct + extra
        # Room: the power of each band decays exponentially after the direct sound.
        wet = (self.u(B, 1, 1) < 0.25 * k).float() * power(self.u(B, 1, 1, lo=-24.0, hi=-6.0))
        tau = self.u(B, 1, 1, lo=15.0, hi=170.0) * (1.0 - 0.10 * torch.relu(self.octave - 1.0) * self.u(B, 1, 1))
        late = exponential(P, torch.exp(-1.0 / tau)) * torch.exp(self.n(B, T, 22) * (1.0 / torch.sqrt(1.0 + self.width)))   # it fluctuates as noise does
        P = P + wet * 3.0 * late
        tail = wet * 3.0 * exponential(S, torch.exp(-1.0 / tau[..., 12:]))
        # Background: noise with its own slope, fluctuating as noise does in bands this narrow and frames this short.
        level = -72.0 + 40.0 * self.u(B, 1, 1) ** 2 * k + self.n(B, 1, 1)
        noise = power(level + self.n(B, 1, 1) * 2.0 * self.octave - 4.0)
        noise = noise * torch.exp(self.n(B, T, 22) * (1.0 / torch.sqrt(1.0 + self.width)))
        P = P + noise
        begin = F.pad(cls[:, 1:] != cls[:, :-1], (1, 0)).float() + 1e-4         # where a hand would cut: at the start of a sound
        for inside, s, _, _ in events:
            begin = begin + 4.0 * (inside & (s == 0))
        gain, closed = self.gate(db(P.sum(-1)), begin)
        P, S, tail = P * gain[..., None], S * (gain * ~closed)[..., None], tail * gain[..., None]
        events = [(*self.cut(inside, s, l, closed), pw * gain[..., None]) for inside, s, l, pw in events]
        cls, known = torch.where(closed, torch.full_like(cls, SILENCE), cls), known | closed
        scale = (r - a["r"])[..., None]
        L = db(P) - scale                      # against the level of the mixed voice, if the plug-in measured it perfectly
        S, tail = (db(v) - scale for v in (S, tail))
        # It does not: a constant error, sometimes a large one.
        error = 1.2 * self.n(B, 1) + (self.u(B, 1) < 0.08 * k) * 6.0 * self.n(B, 1)
        L, S, tail = L - error[..., None], S - error[..., None], tail - error[..., None]
        M = a["M"] - scale - error[..., None] + 1.0 * self.n(B, 1, 10)
        forget = self.u(B, 1) < 0.10 * k
        M = torch.where(forget[..., None], self.prior.expand_as(M), M)
        trust = torch.where(forget, torch.zeros_like(a["trust"]), a["trust"])
        x = torch.cat([((L + 25) / 20).clamp(-3, 3), ((M + 25) / 20).clamp(-3, 3), trust[..., None]], -1)
        # ------------------------------------------------ what the network should say
        high = power(L[..., 12:])
        share = (power(S) / high.clamp(min=1e-9)).clamp(0, 1)
        after = power(tail).sum(-1) / high.sum(-1).clamp(min=1e-9)
        sounding = torch.zeros(B, T, dtype=torch.bool, device=self.dev)
        heard = torch.zeros(B, T, device=self.dev)
        lam = torch.zeros(B, T, 10, device=self.dev)
        complete = torch.zeros(B, T, dtype=torch.bool, device=self.dev)
        since = torch.full((B, T), 10 ** 6, device=self.dev)
        left = torch.full((B, T), 10 ** 6, device=self.dev)
        for inside, s, l, pw in events:
            e, full = self.per_event(inside, s, l, pw)
            everything, _ = self.per_event(inside, s, l, P[..., 12:])
            # Is this sibilant heard at all under the rest? Asked of the whole of it: its first milliseconds are always the
            # softest, and judged one by one they would teach that a sibilant in a noisy room starts late.
            heard = torch.where(inside, torch.maximum(heard, e.sum(-1) / everything.sum(-1).clamp(min=1e-9)), heard)
            sounding = sounding | inside
            lam = lam + e * inside[..., None]
            complete = complete | (inside & full)
            since = torch.where(inside, torch.minimum(since, s), since)
            left = torch.where(inside, torch.minimum(left, l), left)
        lam = db(lam) - scale - error[..., None]
        lab = known & (cls != IGNORE)
        if b is not None:
            # A second sound without labels leaves the classes of the first alone only while it is much softer.
            loud = (db(extra.sum(-1)) - db(direct.sum(-1)) > -12.0) & (on[..., 0] > 0)
            cls = torch.where(loud & ~sounding, torch.full_like(cls, IGNORE), cls)
        target = {"on": sounding, "level": db(power(lam).sum(-1)), "spectrum": lam, "share": share, "complete": complete,
                  "since": since, "left": left, "cls": cls, "high": db(high.sum(-1)), "alone": alone, "closed": closed}
        # Not judged: unlabelled instants, sibilants buried under something else, the ring of a sibilant in the room.
        buried = sounding & (heard < 0.20) & (heard > 0.04)
        target["on"] = sounding & (heard >= 0.04)
        target["judged"] = a["valid"] & (lab | sounding) & ~buried & ~(~sounding & (after > 0.25)) & ~doubt
        return x, target

    def per_event(self, inside, since, left, P):
        """Mean power per band of the sibilant every frame belongs to, and whether all of it is in the window."""
        B, T, H = P.shape
        n = torch.cumsum((inside & (since == 0)).long(), 1)
        n = torch.where(inside, n, torch.zeros_like(n)).clamp(max=39)
        total = torch.zeros(B, 40, H, device=self.dev).scatter_add_(1, n[..., None].expand(-1, -1, H), P * inside[..., None])
        count = torch.zeros(B, 40, device=self.dev).scatter_add_(1, n, inside.float())
        ends = torch.zeros(B, 40, device=self.dev).scatter_add_(1, n, (inside & (left == 0)).float())
        mean = total / count.clamp(min=1)[..., None]
        whole = (ends > 0) & (torch.arange(40, device=self.dev) > 0)  # number 0: already sounding when the window opens
        return mean.gather(1, n[..., None].expand(-1, -1, H)), whole.gather(1, n)
