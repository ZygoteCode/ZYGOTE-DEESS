"""Labelled synthetic vocal corpus for ZYGOTE DEESS (docs/validation/dataset_specification.md).

Purpose: repeatable detector and processor measurements with exact ground truth, separately for
every consonant class that a de-esser must treat or must leave alone. It is NOT a substitute for
real recordings: the classifier is always checked on real speech too (PTDB-TUG) and every report
states which material a number comes from.

Phonetic model (values from the literature collected in docs/research/phonetic_acoustic_analysis.md;
each one is a parameter, so its influence is explicit):
  vowels      glottal pulse train (-12 dB/oct source, +6 dB/oct radiation), 5 cascade formants,
              jitter, shimmer and breathy noise; male / female formant scaling
  /s/ /z/     noise with a broad spectral peak at f_s (male ~4.5-7 kHz, female ~6-9 kHz) and little
              energy below ~0.6 f_s; /z/ adds voicing and voicing-modulated frication
  /sh/ /zh/   lower, broader peak (2.5-4.5 kHz), rounded-lip resonance
  /ch/ /dj/   closure, release burst, then /sh/-like frication with a fast rise
  /f/ /v/ /th/ /dh/  flat, diffuse, weak noise (non-sibilant): the classic de-esser false positive
  /t/ /k/ /p/ closure, burst (/t/ high and compact, /k/ mid, /p/ low and diffuse), aspiration
              shaped by the following vowel: /t/ is the other classic false positive
  /h/         aspiration through the vowel formants
  breath      slow, low-level, low-centroid noise (16-29 dB below speech, 200-600 ms)
Every sample carries a class label: 0 sibilant, 1 non-sibilant fricative, 2 vowel/voiced,
3 plosive transient (burst + aspiration), 4 breath, 5 silence/background.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy import signal

CLASSES = ["sibilant", "nonsibilant", "vowel", "plosive", "breath", "silence"]
SIB, NONSIB, VOWEL, PLOSIVE, BREATH, SILENCE = range(6)

VOWEL_FORMANTS = {  # adult male (Hz, bandwidth Hz); scaled for female voices
    "a": ((730, 90), (1090, 110), (2440, 160), (3400, 250), (4300, 300)),
    "e": ((530, 70), (1840, 100), (2480, 160), (3500, 250), (4400, 300)),
    "i": ((270, 60), (2290, 100), (3010, 170), (3700, 250), (4600, 300)),
    "o": ((570, 80), (840, 90), (2410, 160), (3400, 250), (4300, 300)),
    "u": ((300, 60), (870, 90), (2240, 150), (3300, 250), (4200, 300)),
}

SIBILANTS = {"s", "z", "sh", "zh", "ch", "dj"}
NONSIBILANTS = {"f", "v", "th", "dh", "h"}
STOPS = {"t", "k", "p", "d", "g", "b"}


@dataclass
class Speaker:
    name: str
    f0: float              # mean speaking F0 (Hz)
    formant_scale: float   # 1.0 male, ~1.17 female
    s_peak: float          # /s/ spectral peak (Hz)
    sh_peak: float         # /sh/ spectral peak (Hz)
    s_level: float         # /s/ rms re vowel rms (dB)
    sh_level: float        # /sh/ rms re vowel rms (dB)
    nonsib_level: float    # /f th/ rms re vowel (dB)
    tilt_db: float = 0.0   # voice brightness (dB/oct above 1 kHz added to the source)


@dataclass
class Chain:
    """Recording chain applied after synthesis."""
    mic: str = "flat"          # flat | condenser_bright | dynamic | vintage
    compress_db: float = 0.0   # gain reduction target of a fast compressor (0 = off)
    saturation: float = 0.0    # tanh drive (0 = off)
    noise_dbfs: float = -72.0  # pink background noise
    level_dbfs: float = -20.0  # vowel rms level


@dataclass
class Utterance:
    fs: float
    audio: np.ndarray
    labels: np.ndarray                     # per-sample class id
    phones: list = field(default_factory=list)   # (phone, start, end) in samples
    speaker: Speaker | None = None
    chain: Chain | None = None


# ----------------------------------------------------------------------------- helpers
def db(x):
    return 10.0 ** (np.asarray(x) / 20.0)


def rms(x):
    return float(np.sqrt(np.mean(np.square(x)) + 1e-20))


def _resonator(f, bw, fs):
    r = np.exp(-np.pi * bw / fs)
    th = 2.0 * np.pi * min(f, 0.47 * fs) / fs
    a = [1.0, -2.0 * r * np.cos(th), r * r]
    return [sum(a)], a  # unity DC gain all-pole section


def _peak_filter(x, f, bw, fs):
    b, a = _resonator(f, bw, fs)
    return signal.lfilter(b, a, x)


def _butter(x, f, fs, btype, order=2):
    f = np.clip(f, 20.0, 0.45 * fs)
    sos = signal.butter(order, f, btype=btype, fs=fs, output="sos")
    return signal.sosfilt(sos, x)


def _env(n, fs, rise, fall, shape="sin"):
    e = np.ones(n)
    nr, nf = int(max(1, rise * fs)), int(max(1, fall * fs))
    nr, nf = min(nr, n // 2), min(nf, n // 2)
    if shape == "exp":
        e[:nr] = np.linspace(0, 1, nr) ** 0.5
    else:
        e[:nr] = np.sin(0.5 * np.pi * np.arange(nr) / nr) ** 2
    e[n - nf:] = np.cos(0.5 * np.pi * np.arange(nf) / nf) ** 2
    return e


def _norm(x):
    return x / rms(x)


def _pink(rng, n):
    w = rng.normal(size=n + 4096)
    b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
    a = [1.0, -2.494956002, 2.017265875, -0.522189400]
    return signal.lfilter(b, a, w)[4096:]


# ----------------------------------------------------------------------------- sources
def glottal(rng, n, fs, f0_track, tilt_db=0.0, breathy=-28.0):
    """Impulse train at the instantaneous F0 (jitter, shimmer), shaped to a -12 dB/oct source
    with +6 dB/oct radiation, plus breathy noise synchronised to the glottal cycle."""
    phase = np.cumsum(f0_track / fs)
    pulses = np.zeros(n)
    idx = np.nonzero(np.diff(np.floor(phase)) > 0)[0] + 1
    shimmer = db(rng.normal(0.0, 0.4, size=idx.size))
    pulses[idx] = shimmer
    src = _butter(pulses, 180.0, fs, "low", 2)              # -12 dB/oct above ~180 Hz
    src = np.diff(src, prepend=0.0) * fs / (2 * np.pi * 300.0)  # radiation +6 dB/oct
    if tilt_db != 0.0:  # brightness: high shelf of tilt_db per octave above 1 kHz (2 octaves)
        sos = signal.butter(1, 1000.0, "high", fs=fs, output="sos")
        hi = signal.sosfilt(sos, src)
        src = src + (db(2 * tilt_db) - 1.0) * hi
    noise = _butter(rng.normal(size=n), 400.0, fs, "high", 2)
    cycle = 0.5 * (1 + np.cos(2 * np.pi * (phase % 1.0)))
    src = _norm(src) + db(breathy) * noise * (0.3 + 0.7 * cycle)
    return src


def vocal_tract(x, vowel, fs, scale):
    for f, bw in VOWEL_FORMANTS[vowel]:
        x = _peak_filter(x, f * scale, bw * scale, fs)
    return x


def f0_contour(rng, n, fs, f0, singing=False):
    t = np.arange(n) / fs
    if singing:
        vib = 1.0 + 0.023 * np.sin(2 * np.pi * rng.uniform(5.0, 6.5) * t + rng.uniform(0, 6.28))
        return f0 * vib * (1.0 + 0.003 * rng.normal(size=n).cumsum() / np.sqrt(n))
    slope = rng.uniform(-0.15, 0.05)
    return f0 * (1.0 + slope * t / max(t[-1], 1e-3)) * (1.0 + 0.01 * np.sin(2 * np.pi * 3 * t + rng.uniform(0, 6)))


# ----------------------------------------------------------------------------- phones
def fric_noise(rng, phone, n, fs, spk: Speaker):
    w = rng.normal(size=n + 2048)
    if phone in ("s", "z"):
        f = spk.s_peak
        y = _peak_filter(w, f, 0.45 * f, fs)
        y = _butter(y, 0.62 * f, fs, "high", 4)
        y = _butter(y, min(1.9 * f, 0.45 * fs), fs, "low", 2)
    elif phone in ("sh", "zh", "ch", "dj"):
        f = spk.sh_peak
        y = _peak_filter(w, f, 0.55 * f, fs)
        y = y + 0.35 * _peak_filter(w, 2.1 * f, 0.6 * f, fs)
        y = _butter(y, 0.55 * f, fs, "high", 4)
        y = _butter(y, min(3.0 * f, 0.45 * fs), fs, "low", 2)
    elif phone in ("f", "v"):
        y = _butter(w, 1200.0, fs, "high", 2)
        y = _butter(y, min(11000.0, 0.45 * fs), fs, "low", 1)
    elif phone in ("th", "dh"):
        y = _butter(w, 1500.0, fs, "high", 2)
        y = _butter(y, min(13000.0, 0.45 * fs), fs, "low", 1)
    else:
        raise ValueError(phone)
    return _norm(y[2048:])


def make_phone(rng, phone, spk: Speaker, fs, next_vowel="a", singing=False, dur_scale=1.0):
    """Returns (audio, labels) for one phone at its level re a vowel rms of 1."""
    def dur(lo, hi):
        return max(0.004, rng.uniform(lo, hi) * dur_scale)

    if phone in VOWEL_FORMANTS:
        d = dur(0.35, 1.1) if singing else dur(0.07, 0.24)
        n = int(d * fs)
        f0 = spk.f0 * (2 ** (rng.integers(-5, 8) / 12.0) if singing else 2 ** (rng.normal(0, 1.5) / 12.0))
        src = glottal(rng, n, fs, f0_contour(rng, n, fs, f0, singing), spk.tilt_db)
        y = _norm(vocal_tract(src, phone, fs, spk.formant_scale)) * db(rng.normal(0, 2.0))
        y *= _env(n, fs, 0.012, 0.025)
        return y, np.full(n, VOWEL)

    if phone in ("s", "z", "sh", "zh", "f", "v", "th", "dh"):
        long = singing and rng.random() < 0.4
        base = {"s": (0.09, 0.20), "z": (0.06, 0.14), "sh": (0.10, 0.20), "zh": (0.06, 0.13),
                "f": (0.08, 0.17), "v": (0.05, 0.11), "th": (0.08, 0.16), "dh": (0.03, 0.08)}[phone]
        d = dur(*base) * (rng.uniform(1.5, 2.5) if long else 1.0)
        n = int(d * fs)
        level = {"s": spk.s_level, "z": spk.s_level - 4.0, "sh": spk.sh_level, "zh": spk.sh_level - 4.0,
                 "f": spk.nonsib_level, "v": spk.nonsib_level - 4.0, "th": spk.nonsib_level - 1.0,
                 "dh": spk.nonsib_level - 6.0}[phone] + rng.normal(0, 2.0)
        y = fric_noise(rng, phone, n, fs, spk) * db(level)
        if phone in ("z", "zh", "v", "dh"):  # voiced: voice bar + voicing-modulated frication
            f0 = spk.f0 * 2 ** (rng.normal(0, 1.0) / 12.0)
            ph = np.cumsum(np.full(n, f0) / fs)
            y *= 0.55 + 0.45 * np.cos(2 * np.pi * ph)
            bar = _butter(glottal(rng, n, fs, np.full(n, f0), 0.0), 700.0, fs, "low", 2)
            y += _norm(bar) * db(rng.uniform(-14, -8))
        y *= _env(n, fs, rng.uniform(0.012, 0.035), rng.uniform(0.010, 0.030))
        cls = SIB if phone in SIBILANTS else NONSIB
        return y, np.full(n, cls)

    if phone == "h":
        n = int(dur(0.05, 0.11) * fs)
        y = _norm(vocal_tract(rng.normal(size=n), next_vowel, fs, spk.formant_scale))
        y = _butter(y, 300.0, fs, "high", 2) * db(rng.uniform(-20, -13))
        y *= _env(n, fs, 0.015, 0.015)
        return y, np.full(n, NONSIB)

    if phone in ("ch", "dj"):
        closure = np.zeros(int(dur(0.035, 0.07) * fs))
        if phone == "dj":
            closure = _norm(_butter(glottal(rng, closure.size, fs, np.full(closure.size, spk.f0)), 500.0, fs, "low", 2)) * db(-20)
        burst = _burst(rng, "t", spk, fs) * 0.7
        nf = int(dur(0.05, 0.10) * fs)
        fr = fric_noise(rng, "sh", nf, fs, spk) * db(spk.sh_level + rng.normal(1.0, 2.0))
        if phone == "dj":
            ph = np.cumsum(np.full(nf, spk.f0) / fs)
            fr *= 0.6 + 0.4 * np.cos(2 * np.pi * ph)
        fr *= _env(nf, fs, rng.uniform(0.004, 0.010), rng.uniform(0.012, 0.025))
        y = np.concatenate([closure, burst, fr])
        lab = np.concatenate([np.full(closure.size, SILENCE if phone == "ch" else VOWEL),
                              np.full(burst.size, PLOSIVE), np.full(nf, SIB)])
        return y, lab

    if phone in STOPS:
        voiced = phone in ("d", "g", "b")
        closure_n = int(dur(0.04, 0.09) * fs)
        closure = np.zeros(closure_n)
        if voiced:
            closure = _norm(_butter(glottal(rng, closure_n, fs, np.full(closure_n, spk.f0)), 500.0, fs, "low", 2)) * db(-22)
        place = {"d": "t", "g": "k", "b": "p"}.get(phone, phone)
        burst = _burst(rng, place, spk, fs) * (0.6 if voiced else 1.0)
        asp_n = int((dur(0.008, 0.02) if voiced else dur(0.025, 0.07)) * fs)
        asp = _norm(vocal_tract(rng.normal(size=asp_n), next_vowel, fs, spk.formant_scale))
        if place == "t":
            asp = asp + 0.8 * _norm(_peak_filter(rng.normal(size=asp_n), 1.05 * spk.s_peak, 0.6 * spk.s_peak, fs))
        asp = _butter(asp, 500.0, fs, "high", 2) * db(rng.uniform(-16, -8))
        asp *= np.exp(-np.arange(asp_n) / (0.35 * asp_n + 1)) * _env(asp_n, fs, 0.001, 0.008)
        y = np.concatenate([closure, burst, asp])
        lab = np.concatenate([np.full(closure_n, VOWEL if voiced else SILENCE),
                              np.full(burst.size + asp_n, PLOSIVE)])
        return y, lab

    raise ValueError(phone)


def _burst(rng, place, spk: Speaker, fs):
    n = int(rng.uniform(0.004, 0.012) * fs)
    w = rng.normal(size=n + 512)
    if place == "t":
        y = _butter(_peak_filter(w, 1.1 * spk.s_peak, 0.7 * spk.s_peak, fs), 2500.0, fs, "high", 2)
    elif place == "k":
        y = _peak_filter(w, 1.4 * spk.formant_scale * 1800.0, 600.0, fs)
    else:
        y = _butter(w, 1500.0, fs, "low", 1)
    y = _norm(y[512:]) * db(rng.uniform(-6, 4))
    return y * np.exp(-np.arange(n) / (0.3 * n + 1)) * _env(n, fs, 0.0004, 0.002)


def breath(rng, fs, spk: Speaker):
    n = int(rng.uniform(0.22, 0.55) * fs)
    y = _norm(vocal_tract(rng.normal(size=n), "a", fs, spk.formant_scale * 1.1))
    y = _butter(_butter(y, 250.0, fs, "high", 2), 4500.0, fs, "low", 2)
    return _norm(y) * db(rng.uniform(-29, -18)) * _env(n, fs, 0.08, 0.10)


# ----------------------------------------------------------------------------- words
ONSETS = [("",), ("s",), ("z",), ("sh",), ("ch",), ("dj",), ("f",), ("v",), ("th",), ("dh",), ("h",),
          ("t",), ("k",), ("p",), ("d",), ("g",), ("b",), ("s", "t"), ("s", "k"), ("s", "p"), ("t",),
          ("f",), ("s",), ("th",), ("t",), ("k",)]
CODAS = [("",), ("",), ("s",), ("z",), ("t", "s"), ("s", "t"), ("k", "s"), ("f",), ("th",), ("t",), ("k",),
         ("sh",), ("ch",), ("v",), ("d", "z"), ("p", "s"), ("f", "t"), ("s",)]


def random_word(rng, singing=False):
    syl = []
    for _ in range(rng.integers(1, 4)):
        on = ONSETS[rng.integers(len(ONSETS))]
        co = CODAS[rng.integers(len(CODAS))] if rng.random() < 0.55 else ("",)
        syl += [p for p in on if p] + [str(rng.choice(list(VOWEL_FORMANTS)))] + [p for p in co if p]
    return syl


def make_speaker(rng, sex=None, brightness=None, harsh=None):
    sex = sex or ("male" if rng.random() < 0.5 else "female")
    male = sex == "male"
    bright = brightness if brightness is not None else rng.uniform(-1.0, 1.0)
    harsh = harsh if harsh is not None else rng.uniform(0.0, 1.0)
    s_peak = (rng.uniform(4300, 6800) if male else rng.uniform(5800, 8800)) * (1.0 + 0.08 * bright)
    return Speaker(
        name=f"{sex}_{rng.integers(1e6)}",
        f0=rng.uniform(95, 140) if male else rng.uniform(175, 240),
        formant_scale=1.0 if male else rng.uniform(1.12, 1.2),
        s_peak=float(min(s_peak, 10500.0)),
        sh_peak=float((rng.uniform(2500, 3600) if male else rng.uniform(3000, 4400))),
        # Noise level re vowel (Jongman, Wayland & Wong 1998/2000 corpus): /s z/ about -10 dB,
        # /sh zh/ about -9 dB, non-sibilants about -17/-18 dB. "harsh" spans soft to problematic.
        s_level=float(-14.0 + 12.0 * harsh + rng.normal(0, 1.5)),
        sh_level=float(-13.0 + 11.0 * harsh + rng.normal(0, 1.5)),
        nonsib_level=float(rng.normal(-17.5, 2.5)),
        tilt_db=float(2.0 * bright),
    )


def apply_chain(rng, y, fs, ch: Chain):
    if ch.mic == "condenser_bright":
        y = y + (db(rng.uniform(3.0, 6.0)) - 1.0) * _butter(y, 5500.0, fs, "high", 1)
    elif ch.mic == "dynamic":
        y = _butter(y, rng.uniform(9000, 12000), fs, "low", 2)
        y = y + (db(3.0) - 1.0) * _peak_filter(_butter(y, 3500.0, fs, "high", 1), 5000.0, 3000.0, fs) * 0.5
    elif ch.mic == "vintage":
        y = _butter(_butter(y, 7500.0, fs, "low", 2), 120.0, fs, "high", 1)
    y = y * db(ch.level_dbfs) / max(rms(y[np.abs(y) > 1e-4]) if np.any(np.abs(y) > 1e-4) else 1.0, 1e-9)
    if ch.compress_db > 0:
        env = np.sqrt(signal.lfilter([1 - np.exp(-1 / (0.003 * fs))], [1, -np.exp(-1 / (0.003 * fs))], y * y) + 1e-12)
        thr = db(ch.level_dbfs - ch.compress_db)
        gain = np.minimum(1.0, (env / thr) ** (-0.75))
        gain = signal.lfilter([1 - np.exp(-1 / (0.04 * fs))], [1, -np.exp(-1 / (0.04 * fs))], gain)
        y = y * gain * db(ch.compress_db * 0.75)
    if ch.saturation > 0:
        k = 1.0 + 6.0 * ch.saturation
        y = np.tanh(k * y) / k
    y = y + _norm(_pink(rng, y.size)) * db(ch.noise_dbfs)
    return y


def synthesize(seed, seconds=4.0, fs=48000.0, singing=False, speaker=None, chain=None,
               word_list=None):
    """One utterance: phrases of random (or given) words separated by pauses and breaths."""
    rng = np.random.default_rng(seed)
    spk = speaker or make_speaker(rng)
    ch = chain or Chain(mic=str(rng.choice(["flat", "condenser_bright", "dynamic", "flat"])),
                        noise_dbfs=float(rng.uniform(-78, -62)), level_dbfs=float(rng.uniform(-26, -16)))
    parts, labs, phones = [], [], []
    pos = 0

    def add(y, lab, name):
        nonlocal pos
        parts.append(y)
        labs.append(lab)
        phones.append((name, pos, pos + y.size))
        pos += y.size

    pause = np.zeros(int(0.12 * fs))
    add(pause, np.full(pause.size, SILENCE), "sil")
    words = iter(word_list) if word_list is not None else None
    while pos < seconds * fs:
        if rng.random() < 0.18:
            b = breath(rng, fs, spk)
            add(b, np.full(b.size, BREATH), "breath")
        for _ in range(rng.integers(2, 6)):
            w = next(words, None) if words is not None else random_word(rng, singing)
            if w is None:
                break
            for i, p in enumerate(w):
                nv = next((q for q in w[i + 1:] if q in VOWEL_FORMANTS), "a")
                y, lab = make_phone(rng, p, spk, fs, next_vowel=nv, singing=singing)
                add(y, lab, p)
            gap = np.zeros(int(rng.uniform(0.0, 0.05) * fs))
            if gap.size:
                add(gap, np.full(gap.size, SILENCE), "sil")
        gap = np.zeros(int(rng.uniform(0.15, 0.45) * fs))
        add(gap, np.full(gap.size, SILENCE), "sil")
        if words is not None and phones and phones[-1][0] == "sil" and next(iter([None]), None) is None and word_list is not None and pos > seconds * fs:
            break
    audio = np.concatenate(parts)
    labels = np.concatenate(labs).astype(np.int8)
    audio = apply_chain(rng, audio, fs, ch)
    return Utterance(fs, audio.astype(np.float64), labels, phones, spk, ch)


def corpus(seeds, **kw):
    """Concatenation of utterances (each starting with a pause)."""
    utts = [synthesize(int(s), **kw) for s in seeds]
    audio = np.concatenate([u.audio for u in utts])
    labels = np.concatenate([u.labels for u in utts])
    phones, off = [], 0
    for u in utts:
        phones += [(p, a + off, b + off) for p, a, b in u.phones]
        off += u.audio.size
    return audio, labels, phones, utts
