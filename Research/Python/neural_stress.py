"""Where does an engine break? The four voices no network is trained on, through the things that happen to recordings.

One threshold per engine (the one at which it takes 3 dB from the clean voices), one voice per track. For every condition:
what the sibilants lose (against the clean ones: a detector that breaks loses its grip), the first 10 ms, and what bursts, soft
fricatives and vowels lose. Then sounds without a single sibilant: the share of time in which the high band is changed.

    ZYGOTE_RENDER=... .venv/Scripts/python.exe Research/Python/neural_stress.py [--only NAME ...] [--count 6]
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from fractions import Fraction  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchmark_rivals as B  # noqa: E402
import singing_rows as SG  # noqa: E402
from zd.audio import read_wav  # noqa: E402
from zd.render import render  # noqa: E402

VOICES = ("F05", "M05", "F08", "M08")
FS = 48000
ENGINES = {"Classic": {"engine": 0}, "Neural": {"engine": 1}, "Studio": {"engine": 2}}


def lowpass(x, hz):
    return signal.sosfiltfilt(signal.butter(8, hz, "low", fs=FS, output="sos"), x)


def shelf(x, hz, db):
    """High shelf, one pole on both sides."""
    low = signal.lfilter(*signal.butter(1, hz, "low", fs=FS), x)
    return low + (x - low) * 10 ** (db / 20)


def noise(x, snr, pink=False, seed=0):
    n = np.random.default_rng(seed).normal(size=x.size)
    if pink:
        n = signal.lfilter([0.049922, -0.095993, 0.050612, -0.004408], [1, -2.494956, 2.017265, -0.522189], n)
    loud = np.sqrt(np.mean(x[np.abs(x) > 0.02 * np.abs(x).max()] ** 2))
    return x + n * loud / np.sqrt(np.mean(n ** 2)) * 10 ** (-snr / 20)


def room(x, rt, wet_db, seed=1):
    rng = np.random.default_rng(seed)
    t = np.arange(int(rt * FS)) / FS
    h = rng.normal(size=t.size) * 10 ** (-3 * t / rt)
    h = signal.lfilter(*signal.butter(1, 6000, "low", fs=FS), h)
    h[: int(0.008 * FS)] = 0
    y = signal.fftconvolve(x, h)[: x.size]
    return x + y * np.sqrt(np.mean(x ** 2) / np.mean(y ** 2)) * 10 ** (wet_db / 20)


def compress(x, ratio=6.0, above=-24.0):
    env = np.sqrt(signal.lfilter([1 - 0.9995], [1, -0.9995], x ** 2)) + 1e-9
    top = np.sqrt(np.mean(x ** 2)) * 2
    over = np.maximum(0, 20 * np.log10(env / top) - above)
    y = x * 10 ** (-over * (1 - 1 / ratio) / 20)
    return y * np.sqrt(np.mean(x ** 2) / np.mean(y ** 2))


def other_voice(x, spk, gain):
    o = {"F05": "M05", "M05": "F05", "F08": "M08", "M08": "F08"}[spk]
    y, phones, _ = B.material((o,), 8)
    y = np.resize(np.roll(y, 9000), x.size)
    return x + y * gain


def stems(names, first, count):
    """Some stems of real songs (MUSDB18 training excerpts, only measured), added up, mono, one song after the other."""
    from zd import musdb
    parts = []
    for t in musdb.tracks("train")[first: first + count]:
        d, fs = musdb.load(t)
        parts.append(sum(d[n].mean(0) for n in names))
    return np.concatenate(parts), int(fs)


def song_bed(x, spk, gain):
    y, fs = stems(("other", "bass", "drums"), VOICES.index(spk) * 3, 3)
    y = np.resize(signal.resample_poly(y, 160, 147) if fs == 44100 else y, x.size)
    return x + y * gain * np.sqrt(np.mean(x ** 2) / np.mean(y ** 2))


def gate(x, open_db=-34.0, hold_ms=60, close_ms=20):
    """A noise gate without lookahead: opens within 1 ms when 5 ms are above open_db against the loudest ones, holds, closes."""
    p = np.sqrt(signal.lfilter(np.ones(240) / 240, 1, x ** 2))[47::48]
    over = p > 10 ** (open_db / 20) * np.percentile(p, 99.5)
    i = np.arange(p.size)
    age = i - np.maximum.accumulate(np.where(over, i, -10 ** 6))
    g = np.clip(1.0 - (age - hold_ms) / close_ms, 0.0, 1.0)
    return x * np.interp(np.arange(x.size), 48.0 * (i + 1), g, left=0.0)


def breaks(x, seconds=12.0, level=-60.0):
    """The track of a song: a break with the hum of the room (dBFS) in every pause. And the way back without the breaks."""
    p = signal.lfilter(np.ones(2400) / 2400, 1, x ** 2)
    quiet = np.concatenate([[0], (p < 1e-4 * np.percentile(p, 99)).astype(np.int8), [0]])
    a, b = np.flatnonzero(np.diff(quiet) == 1), np.flatnonzero(np.diff(quiet) == -1)
    cuts = [int(q) for i, j in zip(a, b) if j - i > 0.1 * FS and 0.5 * FS < (q := (i + j) // 2) < x.size - 0.5 * FS]
    cuts = [q for k, q in enumerate(cuts) if k == 0 or q - cuts[k - 1] > FS]
    n, edges = int(seconds * FS), [0, *cuts, x.size]
    z = np.concatenate([np.append(x[i:j], np.zeros(n)) for i, j in zip(edges[:-1], edges[1:])])
    hum = signal.sosfilt(signal.butter(1, [60, 500], "bandpass", fs=FS, output="sos"), np.random.default_rng(3).normal(size=z.size))
    z += hum / np.sqrt(np.mean(hum ** 2)) * 10 ** (level / 20)
    starts = [i + k * n for k, i in enumerate(edges[:-1])]
    return z, lambda v: np.concatenate([v[s: s + j - i] for s, i, j in zip(starts, edges[:-1], edges[1:])])


def cut(x, phones, seconds=0.25):
    """Every sibilant after a pause cut out by hand: nothing at all before it, and then it is there."""
    z = x.copy()
    for u, tag, _, i, _ in phones:
        if u in B.SIB and not tag:
            z[max(0, i - int(seconds * FS)): i] = 0.0
    return z


CONDITIONS = {
    "clean": lambda x, s: x,
    "band ends at 12 kHz": lambda x, s: lowpass(x, 12000),
    "band ends at 8 kHz": lambda x, s: lowpass(x, 7800),
    "band ends at 5.5 kHz": lambda x, s: lowpass(x, 5500),
    "bright: +9 dB from 6 kHz": lambda x, s: shelf(x, 6000, 9),
    "dull: -9 dB from 5 kHz": lambda x, s: shelf(x, 5000, -9),
    "white noise, 40 dB below": lambda x, s: noise(x, 40),
    "white noise, 25 dB below": lambda x, s: noise(x, 25),
    "pink noise, 20 dB below": lambda x, s: noise(x, 20, True),
    "small room": lambda x, s: room(x, 0.35, -8),
    "large room": lambda x, s: room(x, 1.8, -12),
    "strong compression": lambda x, s: compress(x),
    "clipped": lambda x, s: np.clip(x, -0.35 * np.abs(x).max(), 0.35 * np.abs(x).max()),
    "50 dB quieter, 16 bits": lambda x, s: np.round(x * 10 ** (-50 / 20) * 32768) / 32768,
    "DC offset": lambda x, s: x + 0.1,
    "another voice, 10 dB below": lambda x, s: other_voice(x, s, 0.316),
    "music, 12 dB below": lambda x, s: song_bed(x, s, 0.25),
    "behind a noise gate": lambda x, s: gate(x),
    "nothing for 250 ms before every S": cut,
    "breaks of 12 s, hum at -60 dBFS": lambda x, s: breaks(x),
    # The same voice at the other sample rates of a session. The networks learn at 48 kHz only.
    "32 kHz": 32000,
    "44.1 kHz": 44100,
    "88.2 kHz": 88200,
    "96 kHz": 96000,
    "176.4 kHz": 176400,
    "192 kHz": 192000,
}


def at_rate(x, hz):
    """The recording at another sample rate, and the way back to 48 kHz for the measures."""
    r = Fraction(hz, FS)

    def back(v):
        v = signal.resample_poly(v, r.denominator, r.numerator)[: x.size]
        return np.pad(v, (0, x.size - v.size))

    return signal.resample_poly(x, r.numerator, r.denominator), back


def balance(args):
    """The threshold at which these settings take 3 dB from the sibilants of the clean voices."""
    sets, count = args
    data = [B.material((s,), count) for s in VOICES]
    lo, hi = -40.0, 10.0
    for _ in range(9):
        t = 0.5 * (lo + hi)
        d = np.mean([B.sibilant_change(x, render(x, FS, dict(sets, threshold=t), telemetry=False).output[0], p) for x, p, _ in data])
        lo, hi = (t, hi) if d < B.TARGET else (lo, t)
    return dict(sets, threshold=0.5 * (lo + hi))


def job(args):
    cond, spk, count, engines = args
    x, phones, labels = B.material((spk,), count)
    what, fs, back = CONDITIONS[cond], FS, lambda v: v
    if isinstance(what, int):
        fs = what
        z, back = at_rate(x, fs)
    elif what is cut:
        z = cut(x, phones)
    else:
        z = what(x, spk)
        z, back = z if isinstance(z, tuple) else (z, back)
        z = z.astype(np.float64)
    out = {}
    for name, sets in engines.items():
        y = render(z, fs, sets, telemetry=False).output[0]
        # What the engine did to the band, measured where the clean recording says the sounds are.
        out[name] = B.measure(back(z), back(y), phones, labels)
    return cond, spk, out


def negative(args):
    kind, k, engines = args
    if kind == "drums":
        x, fs = stems(("drums",), 20 + k * 8, 8)
    elif kind == "instruments":
        x, fs = stems(("other", "bass"), 20 + k * 8, 8)
    else:
        singer = ["female2", "female5", "male2", "male6"][k]
        files = [p for p in sorted((SG.DATA / singer / "long_tones").rglob("*.wav")) if not p.name.startswith("._") and p.parent.name not in SG.SKIP][-6:]
        parts = [read_wav(p) for p in files]
        fs = parts[0][0]
        x = np.concatenate([q if q.ndim == 1 else q[0] for f, q in parts if f == fs])
    x = x / np.abs(x).max() * 0.5
    hp = signal.butter(4, 2000.0, "high", fs=fs, output="sos")
    n = int(0.01 * fs)
    fr = lambda v: np.mean(signal.sosfilt(hp, v)[: v.size // n * n].reshape(-1, n) ** 2, 1)
    ref, out = fr(x), {}
    for name, sets in engines.items():
        d = 10 * np.log10((fr(render(x, fs, sets, telemetry=False).output[0]) + 1e-13) / (ref + 1e-13))
        out[name] = (100 * np.mean(np.abs(d[ref > 1e-7]) > 1.0), 100 * np.mean(np.abs(d[ref > 1e-7]) > 0.3))
    return kind, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=6)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--set", nargs="*", default=[], help="for all engines")
    ap.add_argument("--engines", nargs="*", default=list(ENGINES))
    a = ap.parse_args()
    extra = {k: float(v) for k, v in (s.split("=") for s in a.set)}
    t0 = time.time()
    names = [c for c in CONDITIONS if not a.only or any(o.lower() in c.lower() for o in a.only)]
    with ProcessPoolExecutor(a.workers) as pool:
        engines = dict(zip(a.engines, pool.map(balance, [(dict(ENGINES[e], **extra), a.count) for e in a.engines])))
        print("thresholds:", ", ".join(f"{e} {s['threshold']:.1f}" for e, s in engines.items()), flush=True)
        res = list(pool.map(job, [(c, s, a.count, engines) for c in names for s in VOICES]))
        neg = [] if a.only else list(pool.map(negative, [(k, i, engines) for k in ("drums", "instruments", "sung vowels") for i in range(4)]))
    keys = [("sibilants", "S"), ("onset", "first 10"), ("/t/", "/t/"), ("/f th/", "/f th/"), ("vowels", "vowels"), ("spread", "spread")]
    print("| condition | " + " | ".join(f"{t}: {' / '.join(e[0] for e in engines)}" for _, t in keys) + " |")
    for c in names:
        r = [o for q, _, o in res if q == c]
        print(f"| {c} | " + " | ".join(" / ".join(f"{np.mean([o[e][k] for o in r]):+.2f}" for e in engines) for k, _ in keys) + " |")
    for kind in ("drums", "instruments", "sung vowels"):
        r = [o for q, o in neg if q == kind]
        if r:
            print(f"{kind}: time changed by more than 1 dB: " + ", ".join(f"{e} {np.mean([o[e][0] for o in r]):.2f} % (more than 0.3 dB: {np.mean([o[e][1] for o in r]):.2f} %)" for e in engines))
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
