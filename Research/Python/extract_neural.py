"""Training material of the ZNSE networks: every recording becomes 24 bytes per millisecond.

The audio goes once through the front end of the plug-in (Tools/FeatureTool, the C++ code itself) and only what the
networks hear is kept: 22 band levels in steps of half a decibel, the level of the voice, the memory of its sibilants, and
the labels. An hour of voice takes 90 MB instead of 700, everything fits in the memory of the graphics card, and mixing,
equalising, reverberation and gain become additions on the levels (zn/data.py). No audio is read during training.

Pools (Research/Generated/neural/<pool>.npz, local only):
  ptdb.train      PTDB-TUG, 12 training speakers, phone labels; as recorded and at another speed (pitch, formants, tempo)
  ptdb.valid      speakers F05 M05 F08 M08 of the training set, which choose the networks (as in fit_classifier.py --dev)
  vctk.train      VCTK, sentences 1-24, phone labels (align_vctk.py)
  vctk.valid      6 other VCTK voices
  vctk.plain      VCTK, the other sentences, no labels: the studio network labels them for the live one
  tsp.plain       TSP, 24 speakers, no labels
  books.plain     LibriVox, some 700 readers in 17 languages, 12 seconds of each, no labels
  sung            VocalSet, 14 training singers, vowels only: nothing in them is a sibilant
  songs.plain     the same singers, songs with words (Caro mio ben, Dona nobis pacem, Row your boat): real sung
                  consonants, Italian and Latin too, no labels
  noise           environment sounds (DNS Challenge 5, Freesound part, CC0): nothing in them is a sibilant
  sounds          cymbals, shakers, keys, zips, paper, rain (FSD50K, CC0 clips only): what is most easily taken for one

Never used here: the PTDB test speakers F03 M03 F06 M06 F09 M09, the VocalSet test singers, 8 VCTK voices (TEST_VCTK),
vocadito, the Choral Singing Dataset, MUSDB18.

    python Research/Python/extract_neural.py [pool ...] [--workers 4]        (needs soundfile for FLAC and MP3)
    python Research/Python/extract_neural.py --prior                         mean sibilant spectrum, for NeuralFrontEnd.h
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import singing_rows as SG  # noqa: E402
from zd import corpus as C, lexicon as LX, ptdb as R  # noqa: E402
from zd.scoring import SING_TRAIN  # noqa: E402

ROOT = LX.ROOT
OUT = ROOT / "Research" / "Generated" / "neural"
TOOL = Path(os.environ.get("ZYGOTE_FEATURES", ROOT / "build" / "neural" / "Tools" / "zygote_features.exe"))
REPAIR = ROOT.parent / "ZYGOTE-REPAIR" / "ML" / "data"
VCTK, TSP = REPAIR / "vctk", REPAIR / "tsp" / "48k"
NOISE = [REPAIR / "dns5_freesound", REPAIR / "dns5_freesound_1"]
BOOKS, FSD = REPAIR / "librivox", REPAIR / "fsd50k_cc0"
FS, HOP = 48000, 48
COLUMNS = 34
VALID_PTDB = ["F05", "M05", "F08", "M08"]
TEST_VCTK = ["p226", "p229", "p237", "p248", "p251", "p294", "p311", "p335"]
VALID_VCTK = ["p232", "p244", "p262", "p283", "p306", "p345"]
SIBILANT_UNITS = {"S": 0, "Z": 1, "SH": 2, "ZH": 3, "CH": 4, "JH": 5}
UNLABELLED = -2       # class code: nothing is known about this instant


def share(name, parts):
    return int(hashlib.md5(name.encode()).hexdigest(), 16) % parts


def features(clips):
    """The front end of the plug-in over a list of (audio, rate); a list of (frames, 34) arrays."""
    data = b"".join(np.array([int(fs), x.size], np.int32).tobytes() + np.asarray(x, np.float32).tobytes() for x, fs in clips)
    r = subprocess.run([str(TOOL)], input=data, stdout=subprocess.PIPE, check=True)
    out, at = [], 0
    for _ in clips:
        n = int(np.frombuffer(r.stdout, np.int32, 1, at)[0])
        out.append(np.frombuffer(r.stdout, np.float32, n * COLUMNS, at + 4).reshape(n, COLUMNS))
        at += 4 + 4 * n * COLUMNS
    return out


def pack(f, labels=None, phones=()):
    """One stream as bytes. labels: class per sample or None; phones: (unit, tag, word, start, end) in samples."""
    n = f.shape[0]
    q = lambda v: np.clip(np.round((v + 120.0) * 2.0), 0, 255).astype(np.uint8)
    d = {"bands": q(f[:, :22]), "voice": q(f[:, 22]), "memory": np.clip(np.round((f[::8, 23:33] + 80.0) * 2.5), 0, 255).astype(np.uint8),
         "trust": np.round(f[::8, 33] * 255).astype(np.uint8)}
    centre = np.arange(n) * HOP + HOP // 2
    if labels is None:
        d["cls"] = np.full(n, UNLABELLED, np.int8)
    else:
        d["cls"] = labels[np.minimum(centre, labels.size - 1)].astype(np.int8)
    # Milliseconds since the start and to the end of the sibilant a frame belongs to; -1 outside.
    since, left, kind = np.full(n, -1, np.int16), np.full(n, -1, np.int16), np.full(n, -1, np.int8)
    for u, tag, w, i, j in phones:
        if u in SIBILANT_UNITS:
            a, b = int(np.searchsorted(centre, i)), int(np.searchsorted(centre, j))
            if b > a:
                since[a:b], left[a:b] = np.arange(b - a), np.arange(b - a)[::-1]
                kind[a:b] = SIBILANT_UNITS[u]
    d.update(since=since, left=left, kind=kind)
    return d


# ------------------------------------------------------------------ pools
def groups(items, rng):
    """Recordings one after the other, 1 to 12 at a time: a network has to work from its first second and after minutes."""
    items = list(items)
    rng.shuffle(items)
    out = []
    while items:
        k = int(rng.choice([1, 2, 3, 6, 12]))
        out.append(items[:k])
        items = items[k:]
    return out


def ptdb(args):
    spk, speeds, seed = args
    rng = np.random.default_rng(seed)
    pool = [s for s in R.labels(spk) if not s.startswith("sa")]
    out = []
    for speed in speeds:
        clips, meta = [], []
        for g in groups(pool, rng):
            v = 1.0 if speed == 1 else float(rng.choice([rng.uniform(0.86, 0.95), rng.uniform(1.06, 1.18)]))
            c = R.stream(spk, g, speed=v)
            x = c.audio * 10 ** (rng.uniform(-14.0, 0.0) / 20)
            clips.append((x, FS))
            meta.append(c)
        out += [pack(f, c.labels, c.phones) for f, c in zip(features(clips), meta)]
    return out


def label_samples(audio, phones):
    """Class per sample from the phones, as zd/ptdb.py does."""
    env = R._hf_envelope_db(audio, float(FS))
    lab = np.full(audio.size, R.IGNORE, np.int8)
    ph = []
    for u, tag, w, a, b in phones:
        s, e = max(0, int(a * FS)), min(audio.size, int(b * FS))
        if e <= s:
            continue
        ph.append((u, tag, w, s, e))
        lab[s:e] = R.unit_class("SIL" if u == "BR" else u, tag)
        if u in LX.SIBILANTS:
            inside = env[s:e]
            lab[s:e][inside < np.percentile(inside, 70) - 18.0] = R.IGNORE
        if u == "BR":
            lab[s:e] = R.IGNORE
    return lab, ph


def read(path):
    import soundfile as sf
    x, fs = sf.read(str(path), dtype="float32", always_2d=True)
    x = x[:, 0].astype(np.float64)
    if fs != FS:
        g = np.gcd(int(fs), FS)
        x = signal.resample_poly(x, FS // g, fs // g)
    return x


def vctk_labelled(args):
    spk, speeds, seed = args
    lab = json.loads((ROOT / "Research" / "Generated" / "vctk_align" / "labels.json").read_text())
    good = {k: v for k, v in lab.get(spk, {}).items() if v["score"] > -55.0}
    rng = np.random.default_rng(seed)
    out = []
    for speed in speeds:
        clips, meta = [], []
        for g in groups(sorted(good), rng):
            audio, labels, phones, off = [], [], [], 0
            for stem in g:
                x = read(VCTK / spk / f"{stem}.flac")
                p = good[stem]["phones"]
                spoken = [q for q in p if q[0] not in ("SIL", "BR")]
                a, b = max(0.0, spoken[0][3] - 0.25), min(x.size / FS, spoken[-1][4] + 0.25)
                x = x[int(a * FS): int(b * FS)]
                l, ph = label_samples(x, [[u, t, w, s - a, e - a] for u, t, w, s, e in p])
                audio.append(x / (np.max(np.abs(x)) + 1e-9) * 0.5)
                labels.append(l)
                phones += [(u, t, w, s + off, e + off) for u, t, w, s, e in ph]
                off += x.size
            x, l = np.concatenate(audio), np.concatenate(labels)
            if speed != 1:
                v = float(rng.choice([rng.uniform(0.86, 0.95), rng.uniform(1.06, 1.18)]))
                x = signal.resample_poly(x, 100, int(round(100 * v)))
                r = x.size / l.size
                l = l[np.minimum((np.arange(x.size) / r).astype(int), l.size - 1)]
                phones = [(u, t, w, int(s * r), int(e * r)) for u, t, w, s, e in phones]
            clips.append((x * 10 ** (rng.uniform(-14.0, 0.0) / 20), FS))
            meta.append((l, phones))
        out += [pack(f, l, ph) for f, (l, ph) in zip(features(clips), meta)]
    return out


def plain(args):
    """Recordings without labels, one voice (or kind of sound) per job."""
    files, seed, top, each = (*args, 20)[:4]
    rng = np.random.default_rng(seed)
    clips = []
    for g in groups(files, rng):
        parts = []
        for f in g:
            try:
                x = read(f)[: int(each * FS)]
            except Exception:
                continue
            m = np.max(np.abs(x)) if x.size else 0.0
            if m > 1e-4 and x.size > FS // 2:
                parts.append(x / m * 0.5)
        if parts:
            clips.append((np.concatenate(parts) * 10 ** (rng.uniform(-14.0, 0.0) / 20), FS))
        if sum(c[0].size for c in clips) > top * FS:
            break
    return [pack(f) for f in features(clips)] if clips else []


BOOK_SECONDS = 12


def books(args):
    """Twelve seconds of every reader of the public-domain audiobooks: 17 languages, Italian among them, every kind of room
    and microphone. Recordings with a loud background or nothing above 9 kHz are left out."""
    import soundfile as sf
    files, seed = args
    rng = np.random.default_rng(seed)
    clips = []
    for f in files:
        try:
            i = sf.info(str(f))
            n = int(BOOK_SECONDS * i.samplerate)
            x, fs = sf.read(str(f), frames=n, start=int(rng.uniform(0.25, 0.75) * max(0, i.frames - n)), dtype="float32", always_2d=True)
        except Exception:
            continue
        x = x[:, 0].astype(np.float64)
        if x.size < n or np.max(np.abs(x)) < 1e-3:
            continue
        if fs != FS:
            g = np.gcd(int(fs), FS)
            x = signal.resample_poly(x, FS // g, fs // g)
        clips.append((x / np.max(np.abs(x)) * 0.5 * 10 ** (rng.uniform(-14.0, 0.0) / 20), FS))
    out = []
    for f in features(clips) if clips else []:
        total = 10 * np.log10((10 ** (f[:, :22] / 10)).sum(1))
        loud, floor = np.percentile(total, [95, 5])
        if loud - floor > 36 and np.percentile(f[:, 19], 98) > loud - 50:       # band 19: 10 kHz
            out.append(pack(f))
    return out


# Sounds that a de-esser on a mix or in a room takes for a sibilant.
HISSING = ["Cymbal", "Crash_cymbal", "Hi-hat", "Snare_drum", "Drum_kit", "Tabla", "Tambourine", "Rattle", "Rattle_(instrument)", "Strum", "Scratching_(performance_technique)", "Keys_jangling",
           "Zipper_(clothing)", "Crumpling_and_crinkling", "Scissors", "Computer_keyboard", "Typing", "Writing", "Tearing", "Packing_tape_and_duct_tape", "Frying_(food)", "Rain", "Raindrop",
           "Clapping", "Applause", "Finger_snapping", "Crackle", "Coin_(dropping)", "Chink_and_clink", "Cutlery_and_silverware", "Camera", "Wind_chime", "Water_tap_and_faucet"]
VOICES = ("voice", "speech", "speak", "sing", "respiratory", "breath", "laugh", "giggle", "chuckle", "cough", "sneeze", "sigh", "gasp", "whisper", "shout", "yell", "scream", "cheer", "crowd", "chatter", "conversation", "hiss", "cry")


def sounds():
    clips = json.loads((FSD / "clips.json").read_text(encoding="utf-8"))
    by = {}
    for k, v in sorted(clips.items(), key=lambda kv: share(kv[0], 1 << 30)):
        if v["kind"] != "speaker" and not any(w in l.lower() for l in v["labels"] for w in VOICES):
            for l in v["labels"]:
                if l in HISSING:
                    by.setdefault(l, []).append(FSD / v["kind"] / f"{k}.flac")
                    break
    return [p for v in by.values() for p in v[:24] if p.exists()]


def jobs(pool):
    vctk = sorted(p.name for p in VCTK.iterdir() if p.is_dir()) if VCTK.exists() else []
    train = [s for s in vctk if s not in TEST_VCTK + VALID_VCTK]
    if pool == "ptdb.train":
        return ptdb, [(s, (1, 2), 100 + i) for i, s in enumerate(R.TRAIN_SPEAKERS) if s not in VALID_PTDB]
    if pool == "ptdb.valid":
        return ptdb, [(s, (1,), 200 + i) for i, s in enumerate(VALID_PTDB)]
    if pool == "vctk.train":
        return vctk_labelled, [(s, (1, 2), 300 + i) for i, s in enumerate(train)]
    if pool == "vctk.valid":
        return vctk_labelled, [(s, (1,), 500 + i) for i, s in enumerate(VALID_VCTK)]
    if pool == "vctk.plain":
        number = lambda p: int(re.search(r"_(\d+)_mic", p.stem).group(1))
        return plain, [([p for p in sorted((VCTK / s).glob("*_mic1.flac")) if number(p) > 24], 600 + i, 95) for i, s in enumerate(train)]
    if pool == "tsp.plain":
        return plain, [(sorted(d.glob("*.wav")), 800 + i, 400) for i, d in enumerate(sorted(p for p in TSP.iterdir() if p.is_dir()))]
    if pool == "sung":
        return plain, [(SG.files(v, 60), 900 + i, 420) for i, v in enumerate(SING_TRAIN)]
    if pool == "songs.plain":
        return plain, [(sorted(p for p in (SG.DATA / v / "excerpts").rglob("*.wav") if not p.name.startswith("._")), 950 + i, 600) for i, v in enumerate(SING_TRAIN)]
    if pool == "books.plain":
        first = {}
        for p in sorted(BOOKS.rglob("*.mp3"), key=lambda p: share(p.name, 1 << 30)):
            first.setdefault(p.stem.split("_")[0], p)           # one piece of every reader
        files = list(first.values())
        return books, [(files[i::16], 1100 + i) for i in range(16)]
    if pool == "sounds":
        files = sounds()
        return plain, [(files[i::8], 1200 + i, 300, 5) for i in range(8)]
    if pool == "noise":
        files = [p for d in NOISE if d.exists() for p in sorted(d.rglob("*.wav"))]
        kind = lambda p: p.name.split("_Freesound")[0].rstrip("0123456789_")
        by = {}
        for p in sorted(files, key=lambda q: share(q.name, 1 << 30)):
            by.setdefault(kind(p), []).append(p)
        picked = [p for v in by.values() for p in v[:40]]
        return plain, [(picked[i::12], 1000 + i, 420) for i in range(12)]
    raise SystemExit(f"unknown pool {pool}")


POOLS = ["ptdb.train", "ptdb.valid", "vctk.train", "vctk.valid", "vctk.plain", "tsp.plain", "books.plain", "sung", "songs.plain", "noise", "sounds"]


def build(name, workers):
    t = time.time()
    f, args = jobs(name)
    with ProcessPoolExecutor(workers) as pool:
        parts = list(pool.map(f, args))
    streams = [s for part in parts for s in part]
    who = [i for i, part in enumerate(parts) for _ in part]      # in the labelled pools: the voice
    # The memory is sampled every 8 ms: streams start at multiples of 8 so that one index serves all.
    d, start = {}, []
    at = 0
    for s in streams:
        k = s["cls"].size // 8 * 8
        start.append((at, k))
        at += k
        for key, v in s.items():
            d.setdefault(key, []).append(v[: k // 8] if key in ("memory", "trust") else v[:k])
    d = {k: np.concatenate(v) for k, v in d.items()}
    d["start"], d["length"] = (np.array([s[i] for s in start], np.int64) for i in (0, 1))
    d["who"] = np.array(who, np.int16)
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez(OUT / f"{name}.npz", **d)
    size = sum(v.nbytes for v in d.values()) / 1e6
    print(f"{name}: {len(start)} streams, {at / 3.6e6:.2f} h, {size:.0f} MB, sibilants {np.sum(d['since'] == 0)}; {time.time() - t:.0f} s", flush=True)


def prior():
    """Mean spectrum of the sibilants of the training voices, dB re the voice, for NeuralFrontEnd.h."""
    z = np.load(OUT / "ptdb.train.npz")
    m = z["cls"] == C.SIB
    x = z["bands"][m][:, 12:].astype(np.float32) / 2 - z["voice"][m].astype(np.float32)[:, None] / 2
    print("bands 2-16 kHz, dB re the voice:", ", ".join(f"{v:.1f}" for v in x.mean(0)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pools", nargs="*")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--prior", action="store_true")
    a = ap.parse_args()
    if a.prior:
        return prior()
    for p in a.pools or POOLS:
        build(p, a.workers)


if __name__ == "__main__":
    main()
