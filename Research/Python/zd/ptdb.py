"""PTDB-TUG as labelled test and training material for the detector.

Phone labels come from the forced alignment (align_ptdb.py); this module turns them into the class
labels of zd/corpus.py and into continuous streams, as the plugin would receive them.

Split. Speakers F0k and M0k read the same sentences, so whole PAIRS are held out: the test speakers
and their sentences never appear in training. The two sentences read by everybody (sa1, sa2) are
left out of training as well. The test pairs were fixed before looking at any result.

Class of each phone
  sibilant      S Z SH ZH CH JH
  nonsibilant   F V TH DH HH
  vowel         vowels, L R M N NG W Y, flaps
  plosive       releases of P T K B D G
  silence       voiceless closures and the quiet part of the pauses
  pauses        their loud parts are split by duration: under 60 ms a click (plosive: lips, tongue),
                longer a breath
  IGNORE        /tr dr/ and /t d h/ before Y (affricated or palatal: neither class), voiced
                closures (voiced or not depending on the speaker), limits of the loud parts of pauses,
                and the instants of a sibilant more than 18 dB below its own plateau in the high band
                (weak /z/ whose label starts before the noise does)
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
from scipy import signal

from . import corpus as C
from . import lexicon as LX
from .audio import read_wav

ALIGN = LX.ROOT / "Research" / "Generated" / "ptdb_align"
SPEECH = LX.PTDB / "extracted" / "SPEECH DATA"
TEST_PAIRS = (3, 6, 9)
TRAIN_SPEAKERS = [f"{s}{i:02d}" for i in range(1, 11) if i not in TEST_PAIRS for s in "FM"]
TEST_SPEAKERS = [f"{s}{i:02d}" for i in TEST_PAIRS for s in "FM"]
IGNORE = -1
CLICK_S = 0.060
PAD_S = 0.25


def unit_class(unit, tag=""):
    if tag or unit in ("TR", "DR", "vcl"):
        return IGNORE
    if unit in LX.SIBILANTS:
        return C.SIB
    if unit in LX.NONSIBILANTS:
        return C.NONSIB
    if unit in LX.VOWELS or unit in LX.SONORANTS or unit == "DX":
        return C.VOWEL
    if unit in LX.STOPS:
        return C.PLOSIVE
    return C.SILENCE    # cl, SIL


@lru_cache(maxsize=None)
def labels(spk):
    """{sentence: {"score", "phones"}}, without the badly aligned sentences (misread or noisy)."""
    lab = json.loads((ALIGN / f"labels_{spk}.json").read_text(encoding="utf-8"))
    s = np.array([v["score"] for v in lab.values()])
    limit = np.median(s) - 4.0 * 1.4826 * np.median(np.abs(s - np.median(s)))
    return {k: v for k, v in lab.items() if v["score"] >= limit}


def mic(spk, sentence):
    sex = "FEMALE" if spk[0] == "F" else "MALE"
    return read_wav(SPEECH / sex / "MIC" / spk / f"mic_{spk}_{sentence}.wav")


def _hf_envelope_db(x, fs):
    y = signal.sosfilt(signal.butter(4, [2500.0, 12000.0], "band", fs=fs, output="sos"), x)
    n = int(0.005 * fs)
    e = np.convolve(y * y, np.ones(n) / n, "same")
    return 10.0 * np.log10(e + 1e-14)


@dataclass
class Clip:
    fs: float
    audio: np.ndarray
    labels: np.ndarray                              # per sample: class or IGNORE
    phones: list = field(default_factory=list)      # (unit, tag, word, start, end) in samples


def clip(spk, sentence) -> Clip:
    """One sentence, trimmed to PAD_S around the speech, with per-sample class labels."""
    fs, x = mic(spk, sentence)
    ph = []
    for p in labels(spk)[sentence]["phones"]:           # silence and breaths of a pause become one segment
        if p[0] in ("SIL", "BR") and ph and ph[-1][0] == "SIL":
            ph[-1] = ph[-1][:4] + [p[4]]
        else:
            ph.append((["SIL"] if p[0] == "BR" else [p[0]]) + p[1:])
    spoken = [p for p in ph if p[0] != "SIL"]
    i0 = max(0, int((spoken[0][3] - PAD_S) * fs))
    i1 = min(x.size, int((spoken[-1][4] + PAD_S) * fs))
    env = _hf_envelope_db(x, fs)
    y = x[i0:i1].copy()
    lab = np.full(y.size, IGNORE, np.int8)
    phones = []
    quiet = np.concatenate([env[int(a * fs): int(b * fs)] for u, _, _, a, b in ph if u == "SIL"] or [env])
    floor = np.percentile(quiet, 20)
    for u, tag, w, a, b in ph:
        s, e = max(0, int(a * fs) - i0), min(y.size, int(b * fs) - i0)
        if e <= s:
            continue
        phones.append((u, tag, w, s, e))
        lab[s:e] = unit_class(u, tag)
        if u in LX.SIBILANTS:
            inside = env[i0 + s: i0 + e]
            lab[s:e][inside < np.percentile(inside, 70) - 18.0] = IGNORE
        if u == "SIL":
            loud = env[i0 + s: i0 + e] > floor + 12.0
            edges = np.flatnonzero(np.diff(np.concatenate([[0], loud.astype(int), [0]])))
            runs = [list(r) for r in zip(edges[::2], edges[1::2])]
            merged = []
            for r in runs:
                if merged and r[0] - merged[-1][1] < 0.010 * fs:
                    merged[-1][1] = r[1]
                else:
                    merged.append(r)
            margin = int(0.010 * fs)
            for r0, r1 in merged:
                lab[s + max(0, r0 - margin): min(e, s + r1 + margin)] = IGNORE
                touches = r0 < margin or r1 > (e - s) - margin      # tail or attack of a neighbour phone
                if not touches and r1 - r0 > 0.004 * fs:
                    lab[s + r0: s + r1] = C.PLOSIVE if r1 - r0 < CLICK_S * fs else C.BREATH
    n = int(0.005 * fs)
    ramp = np.sin(0.5 * np.pi * np.arange(n) / n) ** 2
    y[:n] *= ramp
    y[-n:] *= ramp[::-1]
    return Clip(fs, y, lab, phones)


def stream(spk, sentences, chain: C.Chain | None = None, seed=0, speed=1.0) -> Clip:
    """Sentences of one speaker one after the other, optionally through a recording chain. `speed`
    resamples the voice (pitch, formants, sibilant peak and tempo together): a different "speaker"."""
    clips = [clip(spk, s) for s in sentences]
    audio = np.concatenate([c.audio for c in clips])
    lab = np.concatenate([c.labels for c in clips])
    phones, off = [], 0
    for c in clips:
        phones += [(u, t, w, a + off, b + off) for u, t, w, a, b in c.phones]
        off += c.audio.size
    if speed != 1.0:
        audio = signal.resample_poly(audio, 100, int(round(100 * speed)))
        ratio = audio.size / lab.size
        lab = lab[np.minimum((np.arange(audio.size) / ratio).astype(int), lab.size - 1)]
        phones = [(u, t, w, int(a * ratio), int(b * ratio)) for u, t, w, a, b in phones]
    if chain is not None:
        audio = C.apply_chain(np.random.default_rng(seed), audio, clips[0].fs, chain)
    else:
        audio = audio * (0.5 / (np.max(np.abs(audio)) + 1e-9))
    return Clip(clips[0].fs, audio, lab, phones)


def boundary_distance(lab, t):
    """Distance in samples from each sample index in t to the nearest label change."""
    change = np.flatnonzero(np.diff(lab)) + 0.5
    if not change.size:
        return np.full(t.size, np.inf)
    pos = np.searchsorted(change, t)
    return np.minimum(np.abs(t - change[np.clip(pos - 1, 0, change.size - 1)]),
                      np.abs(change[np.clip(pos, 0, change.size - 1)] - t))


def pick_sentences(spk, count, seed=0, with_sa=False):
    pool = [s for s in labels(spk) if with_sa or not s.startswith("sa")]
    return [pool[i] for i in np.random.default_rng(seed + sum(map(ord, spk))).permutation(len(pool))[:count]]
