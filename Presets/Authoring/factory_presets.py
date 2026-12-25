"""Authoring, calibration and verification of the ZYGOTE DEESS factory presets.

Every preset is designed for a source category (50 categories, docs/presets/preset_library.md)
with a stated objective. Its threshold is NOT guessed: it is searched until the preset reaches its
target sibilant reduction on labelled reference sources of its category, rendered through the
production engine:

  speech categories   real voices (PTDB-TUG, 4 of the speakers used to train the detector, 2 sentences each)
  singing categories  half real voices, half synthetic singing (zd/corpus.py): there is no labelled
                      real singing with consonants here

The real voices go through the category's own chain: louder or softer sibilants (gain on the
labelled sibilants), brighter or darker top end, microphone, compression, saturation, noise. Each
preset is then verified on 3 OTHER real voices, never used for training or calibration. Presets
have NOT been verified by listening; they are measured. Results: docs/presets/preset_verification.md.

    .venv\\Scripts\\python.exe Presets\\Authoring\\factory_presets.py [--library]     (--library: catalogue only)

Needs the local PTDB-TUG copy with its phone labels (Research/Python/align_ptdb.py).
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import hashlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from functools import lru_cache  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Research" / "Python"))
from zd import corpus as C, ptdb as R  # noqa: E402
from zd.render import exe, render  # noqa: E402

FS = 48000.0
OUT = ROOT / "Presets" / "Factory"
DOCS = ROOT / "docs" / "presets"


def specs():
    path = ROOT / "build" / "params.json"
    subprocess.run([str(exe()), "--list-params", str(path)], check=True)
    return {s["id"]: s for s in json.loads(path.read_text())}


SPECS = None

# --------------------------------------------------------------------------------------------
# Category design. src: reference source; base: parameters shared by the category's presets.
# Names of choices as in the parameter specs.
# --------------------------------------------------------------------------------------------
def cat(name, src, base, special, desc, limits):
    return {"name": name, "src": src, "base": base, "special": special, "desc": desc, "limits": limits}


SPEECH, SING = "speech", "singing"
CATEGORIES = [
    cat("Natural Male Vocal", dict(sex="male", style=SING, bright=0.0, harsh=0.5),
        dict(mode="Natural Vocal", profile="Generic"),
        ("Air Keeper", dict(vocalBrightness=80, characterPreservation=75), 3.5, "keeps the top end of the vowels intact while taming the S"),
        "an unprocessed male lead vocal with ordinary sibilance", "very bright or very harsh male voices need the Bright or Aggressive categories"),
    cat("Natural Female Vocal", dict(sex="female", style=SING, bright=0.0, harsh=0.5),
        dict(mode="Natural Vocal", profile="Generic", vocalCharacter=10),
        ("Air Keeper", dict(vocalBrightness=80, characterPreservation=75), 3.5, "keeps the top end of the vowels intact while taming the S"),
        "an unprocessed female lead vocal with ordinary sibilance", "female sibilants sit higher; very bright voices need Bright Female Vocal"),
    cat("Bright Male Vocal", dict(sex="male", style=SING, bright=0.9, harsh=0.6),
        dict(mode="Intelligent Hybrid", profile="Bright", vocalCharacter=50, freqLow=3000),
        ("Bright Vowel Guard", dict(harmonicPreservation=85, vocalBrightness=85), 4.5, "protects bright vowels whose harmonics reach the sibilant band"),
        "a bright male vocal (condenser, presence boost) whose sibilants sit high", "on dark voices it reacts late"),
    cat("Bright Female Vocal", dict(sex="female", style=SING, bright=0.9, harsh=0.6),
        dict(mode="Intelligent Hybrid", profile="Bright", vocalCharacter=60, freqLow=3500),
        ("Bright Vowel Guard", dict(harmonicPreservation=85, vocalBrightness=85), 4.5, "protects bright vowels whose harmonics reach the sibilant band"),
        "a bright female vocal with sibilants around 7-10 kHz", "on dark or male voices it reacts late"),
    cat("Dark Male Vocal", dict(sex="male", style=SING, bright=-0.9, harsh=0.5),
        dict(mode="Natural Vocal", profile="Dark", vocalCharacter=-50, freqLow=2000, freqHigh=12000),
        ("SH Focus", dict(focus=-40), 4.0, "leans on the low /sh/ region typical of dark voices"),
        "a dark male vocal (dynamic microphone, low sibilant peak)", "can touch the presence of dark vowels if Brightness is lowered"),
    cat("Dark Female Vocal", dict(sex="female", style=SING, bright=-0.8, harsh=0.5),
        dict(mode="Natural Vocal", profile="Dark", vocalCharacter=-40, freqLow=2500, freqHigh=13000),
        ("SH Focus", dict(focus=-35), 4.0, "leans on the low /sh/ region of dark voices"),
        "a dark female vocal with lower-than-usual sibilants", "bright female voices are under-treated"),
    cat("Aggressive Sibilance", dict(sex="female", style=SING, bright=0.4, harsh=1.0),
        dict(mode="Intelligent Hybrid", profile="Strong Sibilance", stage2=True),
        ("Two-Stage Tamer", dict(stage2=True, stage2Range=8, stage2Threshold=2), 8.0, "adds a narrow residual stage on the harshest events"),
        "a vocal with piercing, loud sibilants", "deep settings can start to lisp on soft passages; check with the Preserved listen mode"),
    cat("Soft Sibilance", dict(sex="male", style=SPEECH, bright=0.0, harsh=0.1),
        dict(mode="Precision Sibilance", profile="Soft Sibilance"),
        ("Only The Peaks", dict(adaptiveReduction=85), 2.0, "touches only the few sibilants that stick out"),
        "a voice whose sibilance is already moderate", "it will not tame a really harsh voice"),
    cat("Long Sibilance", dict(sex="female", style=SING, bright=0.2, harsh=0.6),
        dict(mode="Singing", profile="Long Sibilance"),
        ("Sustained S", dict(release=90, persistence=40, adaptiveRelease=70), 5.0, "holds a smooth reduction through long, held sibilants"),
        "sustained, long sibilants (held S at phrase ends, slow singing)", "on fast speech the release can feel slow"),
    cat("Short Sibilance", dict(sex="male", style=SPEECH, bright=0.2, harsh=0.6),
        dict(mode="Broadcast", profile="Short Sibilance", eventDuration=10),
        ("Snappy", dict(release=20, hold=2), 4.5, "short, fast events with quick recovery"),
        "short, intense sibilants in fast speech", "long held sibilants are released early"),
    cat("Strong S", dict(sex="female", style=SPEECH, bright=0.5, harsh=0.9),
        dict(mode="Precision Sibilance", focus=60, freqLow=4000),
        ("Pinpoint S", dict(characterPreservation=25), 6.0, "a narrow cut that follows the /s/ peak"),
        "a voice with a dominant, whistly /s/", "does little for /sh/"),
    cat("Strong SH", dict(sex="male", style=SPEECH, bright=-0.3, harsh=0.8),
        dict(mode="Precision Sibilance", focus=-60, freqLow=2000, freqHigh=9000),
        ("Pinpoint SH", dict(characterPreservation=30), 5.5, "a cut that follows the /sh/ peak"),
        "a voice with heavy /sh/ and /ch/ sounds", "does little for high /s/"),
    cat("Sibilant Singing", dict(sex="female", style=SING, bright=0.3, harsh=0.8),
        dict(mode="Singing", profile="Generic", harmonicPreservation=75),
        ("Vibrato Safe", dict(harmonicPreservation=90, vocalBrightness=75), 5.0, "keeps sung vowels and vibrato untouched"),
        "a sung vocal with prominent sibilants", "spoken passages are treated more gently than by the speech categories"),
    cat("Pop Vocal", dict(sex="female", style=SING, bright=0.5, harsh=0.6, compress=6.0),
        dict(mode="Intelligent Hybrid", profile="Bright"),
        ("Modern Tight", dict(range=12, stage2=True), 6.5, "the controlled, polished top end of modern pop"),
        "a modern pop lead vocal (bright, compressed)", "aggressive versions trade a little air for control"),
    cat("Rock Vocal", dict(sex="male", style=SING, bright=0.2, harsh=0.6, compress=6.0, saturation=0.2),
        dict(mode="Natural Vocal", profile="Generic"),
        ("Grit Keeper", dict(transientProtection=80, fricativeProtection=75), 4.5, "keeps consonant attack and grit"),
        "a rock lead vocal with some drive", "very distorted vocals belong in Saturated Vocals"),
    cat("Metal Vocal", dict(sex="male", style=SING, bright=0.3, harsh=0.7, compress=12.0, saturation=0.6),
        dict(mode="Wide Control", profile="Strong Sibilance"),
        ("Harsh Screams", dict(range=14, selectivity=25), 7.0, "wider control for noisy, distorted sibilance"),
        "harsh, distorted metal vocals", "noisy screams blur the line between sibilance and distortion; expect some top-end loss"),
    cat("Rap Vocal", dict(sex="male", style=SPEECH, bright=0.3, harsh=0.6, compress=6.0),
        dict(mode="Broadcast", profile="Short Sibilance", eventDuration=10, transientProtection=75),
        ("Fast Delivery", dict(release=18, hold=1, eventDuration=8), 5.0, "keeps up with fast syllables without eating consonants"),
        "a fast, dense rap vocal", "very slow, melodic rap may prefer the R&B presets"),
    cat("Hip-Hop Vocal", dict(sex="male", style=SPEECH, bright=0.0, harsh=0.5, compress=6.0),
        dict(mode="Natural Vocal", profile="Generic", transientProtection=75),
        ("Punch Keeper", dict(transientProtection=90), 4.0, "keeps the punch of plosives and T/K attacks"),
        "a hip-hop vocal with ordinary sibilance", "harsh, bright vocals need the Rap or Aggressive presets"),
    cat("R&B Vocal", dict(sex="female", style=SING, bright=0.4, harsh=0.5),
        dict(mode="Singing", profile="Generic", harmonicPreservation=75),
        ("Silky Runs", dict(harmonicPreservation=90, release=60), 4.0, "smooth through runs and breathy phrases"),
        "a smooth R&B vocal with runs and breathy phrases", "breathy, whispered lines are treated very lightly"),
    cat("EDM Vocal", dict(sex="female", style=SING, bright=0.8, harsh=0.7, compress=12.0),
        dict(mode="Intelligent Hybrid", profile="Bright", stage2=True),
        ("Loud And Bright", dict(range=14, stage2Range=8), 7.0, "keeps a hyper-bright vocal under control after heavy compression"),
        "a bright, heavily compressed EDM topline", "very deep settings can dull the air band"),
    cat("Acoustic Vocal", dict(sex="male", style=SING, bright=0.0, harsh=0.4),
        dict(mode="Natural Vocal", profile="Generic"),
        ("Organic", dict(characterPreservation=80, adaptiveReduction=60), 3.0, "the lightest touch for natural acoustic recordings"),
        "a natural acoustic vocal", "loud, harsh voices need more"),
    cat("Intimate Vocal", dict(sex="female", style=SPEECH, bright=0.3, harsh=0.6),
        dict(mode="Natural Vocal", profile="Generic", vocalCharacter=20),
        ("Close Mic", dict(focus=20, transientProtection=80), 4.0, "close-miked, soft delivery with strong mouth sounds"),
        "a close, soft, intimate vocal", "loud deliveries are better served by Natural presets"),
    cat("Whisper Vocal", dict(sex="female", style=SPEECH, bright=0.3, harsh=0.4, noise=-62.0),
        dict(mode="Natural Vocal", profile="Soft Sibilance", selectivity=75),
        ("Breath Aware", dict(selectivity=85, consonantProtection=80), 2.5, "treats only clear sibilants inside whispered speech"),
        "whispered vocals (no voicing, much breath)", "whispered speech lacks the voicing cue: detection is less certain, so these presets stay gentle"),
    cat("Spoken Word", dict(sex="male", style=SPEECH, bright=0.0, harsh=0.5),
        dict(mode="Broadcast", profile="Generic"),
        ("Clarity First", dict(consonantProtection=80, fricativeProtection=80), 3.5, "favours consonant clarity over reduction"),
        "spoken word performance", "music beds behind the voice are not considered"),
    cat("Podcast", dict(sex="male", style=SPEECH, bright=0.2, harsh=0.6),
        dict(mode="Broadcast", profile="Generic"),
        ("Live Zero Latency", dict(performance="Zero Latency", lookahead="Off"), 4.0, "for live or monitored recording with no added latency"),
        "podcast speech recorded on common microphones", "zero-latency variants cannot see an onset coming, so the first milliseconds of an S pass"),
    cat("Broadcast", dict(sex="male", style=SPEECH, bright=0.1, harsh=0.6, compress=6.0),
        dict(mode="Broadcast", profile="Generic", performance="Low Latency", lookahead="2 ms"),
        ("On Air", dict(performance="Zero Latency", lookahead="Off", range=8), 4.5, "zero added latency for on-air chains"),
        "broadcast speech through a compressed chain", "long reverberant rooms are not addressed"),
    cat("Voiceover", dict(sex="female", style=SPEECH, bright=0.4, harsh=0.6),
        dict(mode="Broadcast", profile="Generic"),
        ("Commercial Polish", dict(stage2=True, range=10), 6.0, "the clean, controlled top of commercial voiceover"),
        "voiceover recorded close on a condenser", "very soft reads may need a lower threshold"),
    cat("Audiobook", dict(sex="male", style=SPEECH, bright=0.0, harsh=0.4),
        dict(mode="Broadcast", profile="Generic", adaptiveReduction=60),
        ("Long Session Consistency", dict(adaptiveReduction=75, intelligibilityGuard=75), 3.5, "consistent, fatigue-free S across hours of narration"),
        "long-form narration", "character voices with unusual timbre may need adjusting"),
    cat("Streaming", dict(sex="male", style=SPEECH, bright=0.3, harsh=0.6, noise=-60.0),
        dict(mode="Broadcast", profile="Generic", performance="Zero Latency", lookahead="Off"),
        ("Game Stream Safe", dict(transientProtection=85, fricativeProtection=70), 4.0, "keeps reactions and consonants punchy on stream"),
        "live streaming speech with background noise", "the zero-latency engine misses the very start of each S"),
    cat("Female High Register", dict(sex="female", style=SING, bright=0.5, harsh=0.6),
        dict(mode="Singing", profile="Bright", harmonicPreservation=85, freqLow=3500),
        ("Head Voice Safe", dict(harmonicPreservation=95), 4.0, "keeps high sung harmonics that reach the sibilant band"),
        "a female voice singing in a high register", "low passages are treated as standard singing"),
    cat("Male High Register", dict(sex="male", style=SING, bright=0.5, harsh=0.6),
        dict(mode="Singing", profile="Generic", harmonicPreservation=80, freqLow=3000),
        ("Belt Safe", dict(harmonicPreservation=90, vocalBrightness=70), 4.0, "protects bright belted vowels"),
        "a male voice singing high (belting, tenor range)", "dark low singing is under-treated"),
    cat("Low Register", dict(sex="male", style=SING, bright=-0.6, harsh=0.5),
        dict(mode="Natural Vocal", profile="Dark", vocalCharacter=-40),
        ("Deep Voice", dict(focus=-30, freqHigh=12000), 4.0, "for deep voices with low sibilant peaks"),
        "a deep, low-register voice", "bright voices are under-treated"),
    cat("Falsetto", dict(sex="male", style=SING, bright=0.6, harsh=0.4),
        dict(mode="Singing", profile="Bright", harmonicPreservation=90, selectivity=70),
        ("Airy Falsetto", dict(harmonicPreservation=95, adaptiveReduction=60), 3.0, "keeps the breathy air of falsetto"),
        "falsetto singing (breathy, harmonically sparse)", "breath noise can be mistaken for sibilance at low Selectivity"),
    cat("Backing Vocals", dict(sex="female", style=SING, bright=0.3, harsh=0.6),
        dict(mode="Wide Control", profile="Generic", stereoMode="Linked"),
        ("Tuck Them In", dict(range=12, characterPreservation=40), 7.0, "pushes backing sibilants behind the lead"),
        "backing vocals that should sit behind the lead", "too much on a lead vocal"),
    cat("Choir", dict(sex="female", style=SING, bright=0.2, harsh=0.5),
        dict(mode="Wide Control", profile="Long Sibilance", stereoMode="Adaptive Link", selectivity=35),
        ("Ensemble Smooth", dict(release=80, persistence=40), 5.0, "smooths the spread, smeared sibilance of many voices"),
        "choirs and ensembles (sibilants smeared in time)", "single voices are better served by the vocal categories"),
    cat("Doubled Vocals", dict(sex="female", style=SING, bright=0.3, harsh=0.6),
        dict(mode="Intelligent Hybrid", profile="Generic", stereoMode="Independent"),
        ("Double Lock", dict(stereoMode="Adaptive Link", stereoLink=80), 5.5, "handles doubles whose S land at slightly different times"),
        "double-tracked vocals panned left and right", "on a mono lead the stereo options do nothing"),
    cat("Layered Vocals", dict(sex="female", style=SING, bright=0.3, harsh=0.6),
        dict(mode="Wide Control", profile="Generic", stereoMode="Adaptive Link"),
        ("Stack Control", dict(range=12, stage2=True), 7.0, "keeps big vocal stacks from building up sibilance"),
        "stacked vocal layers", "a single lead does not need this much"),
    cat("Compressed Vocals", dict(sex="male", style=SING, bright=0.3, harsh=0.6, compress=12.0),
        dict(mode="Intelligent Hybrid", profile="Strong Sibilance"),
        ("Post-Compressor", dict(range=12, stage2=True), 6.5, "after a compressor that has raised the sibilants"),
        "vocals after heavy compression (sibilance brought up)", "it does not undo the compressor; place it after the compressor"),
    cat("Saturated Vocals", dict(sex="male", style=SING, bright=0.3, harsh=0.6, compress=6.0, saturation=0.6),
        dict(mode="Wide Control", profile="Generic", selectivity=30),
        ("Drive Tamer", dict(range=12, selectivity=20), 6.0, "tames sibilance smeared by saturation"),
        "saturated or distorted vocals", "saturation adds noise to every sound: expect some top-end loss"),
    cat("Bright Condenser Recordings", dict(sex="female", style=SING, bright=0.4, harsh=0.6, mic="condenser_bright"),
        dict(mode="Intelligent Hybrid", profile="Bright", vocalCharacter=40),
        ("Large Diaphragm", dict(harmonicPreservation=80, vocalBrightness=75), 5.0, "for bright large-diaphragm condensers"),
        "recordings on bright condenser microphones", "dark microphones are under-treated"),
    cat("Dynamic Microphone Recordings", dict(sex="male", style=SPEECH, bright=-0.4, harsh=0.5, mic="dynamic"),
        dict(mode="Natural Vocal", profile="Dark", freqHigh=12000),
        ("Broadcast Dynamic", dict(focus=-20), 3.5, "for broadcast dynamics with rolled-off top"),
        "recordings on dynamic microphones (top end rolled off)", "condenser recordings need more"),
    cat("Harsh Recordings", dict(sex="female", style=SPEECH, bright=0.6, harsh=1.0, mic="condenser_bright"),
        dict(mode="Aggressive Repair", profile="Strong Sibilance"),
        ("Harsh Room", dict(range=16, stage2Range=8), 9.0, "for harsh rooms and harsh microphones"),
        "harsh-sounding recordings with piercing sibilance", "the deepest settings can lisp; listen to the Preserved signal"),
    cat("Vintage Recordings", dict(sex="male", style=SPEECH, bright=-0.3, harsh=0.6, mic="vintage", noise=-56.0),
        dict(mode="Natural Vocal", profile="Dark", freqHigh=10000, selectivity=70),
        ("Archive", dict(selectivity=80, consonantProtection=75), 3.5, "band-limited, noisy archive material"),
        "band-limited vintage or archive recordings", "tape hiss above the voice is not reduced by a de-esser"),
    cat("Repair", dict(sex="female", style=SPEECH, bright=0.5, harsh=1.0),
        dict(mode="Aggressive Repair", profile="Strong Sibilance"),
        ("Problem Spot", dict(range=14, characterPreservation=40), 8.0, "for problem recordings that need clear reduction"),
        "recordings with problematic sibilance", "repair settings are too strong for normal material"),
    cat("Extreme Repair", dict(sex="female", style=SPEECH, bright=0.8, harsh=1.0, compress=12.0),
        dict(mode="Aggressive Repair", profile="Strong Sibilance", performance="High Quality", lookahead="10 ms", stage2=True),
        ("Last Resort", dict(range=20, stage2Range=10, maxReduction=26), 12.0, "maximum reduction for unusable sibilance"),
        "severely damaged sibilance (piercing, clipped, over-compressed)", "very strong reduction; expect audible changes, check consonants"),
    cat("Mix Bus", dict(sex="female", style=SING, bright=0.3, harsh=0.5),
        dict(mode="Split-Band", profile="Generic", stereoMode="Linked", selectivity=40),
        ("Master Gentle", dict(range=4, adaptiveReduction=60), 2.0, "the lightest touch on a full mix"),
        "a full mix or vocal bus (cymbals and other high content present)", "cymbals and hi-hats can trigger it; keep it gentle"),
    cat("Dialogue", dict(sex="male", style=SPEECH, bright=0.1, harsh=0.6),
        dict(mode="Broadcast", profile="Generic", transientProtection=75),
        ("Production Dialogue", dict(stage2=True, consonantProtection=70), 5.0, "on-set dialogue with boom or lavalier"),
        "film and TV dialogue", "lavalier rustle is not addressed"),
    cat("Film Voice", dict(sex="female", style=SPEECH, bright=0.2, harsh=0.6),
        dict(mode="Natural Vocal", profile="Generic", performance="High Quality", lookahead="10 ms"),
        ("Linear Phase Post", dict(phase="Linear"), 4.5, "linear-phase processing for post-production"),
        "voice for film post-production", "the High Quality engine adds latency"),
    cat("Creative", dict(sex="female", style=SING, bright=0.3, harsh=0.6),
        dict(mode="Creative", profile="Generic"),
        ("Lisp Effect", dict(range=30, processing="Split Band", maxReduction=36), 16.0, "deliberately removes the S for a lisped, muffled effect"),
        "creative processing of vocals", "these settings deliberately damage sibilants"),
    cat("Experimental", dict(sex="male", style=SING, bright=0.3, harsh=0.6),
        dict(mode="Creative", profile="Generic", stereoMode="Side Only"),
        ("Side Sibilance Only", dict(stereoMode="Side Only", range=24), 12.0, "removes sibilance from the side channel only"),
        "experimental processing", "results depend strongly on the material"),
]

VARIANTS = [
    ("Gentle", "Gentle", 2.5, dict(range=5, intelligibilityGuard=75, naturalSibilance=-11, adaptiveReduction=55, characterPreservation=65),
     "a light touch that only softens the sharpest sibilants"),
    ("Balanced", "Moderate", 4.5, dict(range=8, intelligibilityGuard=60, naturalSibilance=-14, adaptiveReduction=40, characterPreservation=50),
     "clear, natural control of the sibilants"),
    ("Firm", "Strong", 7.0, dict(range=12, intelligibilityGuard=40, naturalSibilance=-20, adaptiveReduction=20, characterPreservation=55),
     "firm control for prominent sibilance"),
]

INTENSITY_OF_TARGET = [(2.5, "Gentle"), (4.5, "Moderate"), (8.0, "Strong"), (99.0, "Very strong")]  # by measured reduction


def to_value(pid, v):
    s = SPECS[pid]
    if s["kind"] == "choice":
        return s["choices"].index(v) if isinstance(v, str) else int(v)
    if s["kind"] == "switch":
        return 1.0 if v else 0.0
    return float(v)


CALIBRATION_VOICES = {"male": ["M02", "M04", "M07", "M10"], "female": ["F01", "F02", "F05", "F07"]}
CHECK_VOICES = {"male": ["M03", "M06", "M09", "M06"], "female": ["F03", "F06", "F09", "F03"]}   # zd/ptdb.py: TEST_SPEAKERS


def is_stereo(c):
    return c["base"].get("stereoMode") in ("Independent", "Adaptive Link", "Side Only", "Dual Mono")


def double(audio, ci):
    """A doubled voice: second channel slightly different and delayed by 9 ms."""
    other = np.roll(audio, int(0.009 * FS)) * 0.9 + 0.002 * np.random.default_rng(ci).normal(size=audio.size)
    return np.stack([audio, other])


def chain_of(src):
    return C.Chain(mic=src.get("mic", "flat"), compress_db=src.get("compress", 0.0), saturation=src.get("saturation", 0.0),
                   noise_dbfs=src.get("noise", -72.0), level_dbfs=-20.0)


@lru_cache(maxsize=4)
def synthetic_source(ci):
    c = CATEGORIES[ci]
    src = c["src"]
    spk = C.make_speaker(np.random.default_rng(10_000 + ci), sex=src["sex"], brightness=src["bright"], harsh=src["harsh"])
    parts = [C.synthesize(20_000 + ci * 10 + k, seconds=4.0, fs=FS, singing=src["style"] == SING, speaker=spk, chain=chain_of(src))
             for k in range(3)]
    audio = np.concatenate([u.audio for u in parts])
    return double(audio, ci) if is_stereo(c) else audio, np.concatenate([u.labels for u in parts])     # exact labels


@lru_cache(maxsize=4)
def real_source(ci, check=False):
    """Two sentences from each of 4 real voices of the category's sex, through the category's chain."""
    c = CATEGORIES[ci]
    src = c["src"]
    audio, labels = [], []
    for k, spk in enumerate((CHECK_VOICES if check else CALIBRATION_VOICES)[src["sex"]]):
        ids = R.pick_sentences(spk, 236, seed=77)
        st = R.stream(spk, [ids[(8 * ci + 2 * k + j) % len(ids)] for j in (0, 1)])
        x = st.audio / (np.sqrt(np.mean(st.audio[st.labels == C.VOWEL] ** 2)) + 1e-9)
        # sibilance: 0.5 = as recorded, 0..1 = -4..+4 dB on the labelled sibilants (5 ms ramps)
        sib = np.convolve((st.labels == C.SIB).astype(float), np.ones(480) / 480, "same")
        x = x * 10 ** (8.0 * (src["harsh"] - 0.5) * sib / 20)
        # brightness: -1..1 = -4..+4 dB above 4 kHz
        shelf = signal.sosfilt(signal.butter(1, 4000.0, "high", fs=FS, output="sos"), x)
        audio.append(x + (10 ** (4.0 * src["bright"] / 20) - 1) * shelf)
        labels.append(st.labels)
    audio = C.apply_chain(np.random.default_rng(ci), np.concatenate(audio), FS, chain_of(src))
    return double(audio, ci) if is_stereo(c) else audio, np.concatenate(labels)


HP3K = signal.butter(4, 3000.0, "high", fs=FS, output="sos")


def change(x, y, mask):
    return 10 * np.log10((np.sum(y[mask] ** 2) + 1e-20) / (np.sum(x[mask] ** 2) + 1e-20))


def per_sound(x, y, mask):
    """Mean dB change over the sounds marked by the mask, each weighted by its duration (at least
    15 ms long): every sibilant counts, not only the loudest ones."""
    e = np.flatnonzero(np.diff(np.concatenate([[0], mask.astype(int), [0]])))
    a, b = e[::2], e[1::2]
    keep = b - a >= 0.015 * FS
    a, b = a[keep], b[keep]
    if a.size == 0:
        return 0.0
    cx, cy = np.cumsum(np.append(0.0, x * x)), np.cumsum(np.append(0.0, y * y))
    d = 10 * np.log10((cy[b] - cy[a] + 1e-14) / (cx[b] - cx[a] + 1e-14))
    return float(np.sum(d * (b - a)) / np.sum(b - a))


def measure(source, settings, full=False):
    """Mean change of the sibilants (dB); with `full` also of what must stay untouched."""
    audio, labels = source
    r = render(audio, FS, settings, telemetry=False)
    x, y = np.atleast_2d(audio)[0], r.output[0]
    m = {"sib": per_sound(x, y, labels == C.SIB), "latency": r.latency}
    if full:
        m.update(nonsib=per_sound(x, y, labels == C.NONSIB), plosive=per_sound(x, y, labels == C.PLOSIVE),
                 vowel_hf=change(signal.sosfilt(HP3K, x), signal.sosfilt(HP3K, y), labels == C.VOWEL))
    return m


LOWEST, HIGHEST = -36.0, 12.0       # threshold range searched (dB re voice)


def calibrate(sources, settings, target):
    """Threshold giving `target` dB of mean reduction over the sources (safeguarded secant search).
    Where the curve is flat, because the intelligibility guard already holds the sibilants, the
    highest threshold within 0.25 dB of the best one: a lower one would only reach weaker sounds."""
    seen = {}

    def reduction(thr):
        if thr not in seen:
            seen[thr] = -float(np.mean([measure(s, dict(settings, threshold=thr))["sib"] for s in sources]))
        return seen[thr]

    lo, hi = LOWEST, HIGHEST                       # reduction(lo) >= target >= reduction(hi)
    x = -14.0 - 2.0 * (target - 4.0)
    x = min(max(x, -30.0), 0.0)
    for _ in range(7):
        r = reduction(round(x, 1))
        if abs(r - target) < 0.12:
            break
        if r < target:
            hi = min(hi, x)
        else:
            lo = max(lo, x)
        pts = sorted(seen.items(), key=lambda q: abs(q[1] - target))[:2]
        slope = (pts[1][1] - pts[0][1]) / (pts[1][0] - pts[0][0]) if len(pts) == 2 and pts[1][0] != pts[0][0] else -0.35
        x = pts[0][0] + (target - pts[0][1]) / min(slope, -0.08)
        if not lo + 0.2 < x < hi - 0.2:
            x = 0.5 * (lo + hi)
        if hi - lo < 0.5:
            break
    miss = {t: abs(r - target) for t, r in seen.items()}
    best = min(miss.values())
    thr = max(t for t, m in miss.items() if m <= best + (0.25 if best > 0.12 else 0.0))
    return thr, -seen[thr]


CACHE = ROOT / "Research" / "Generated" / "preset_calibration"
RENDERER = ""


def start_worker(parameter_specs):
    global SPECS, RENDERER
    SPECS = parameter_specs
    RENDERER = hashlib.sha256(exe().read_bytes()).hexdigest()
    CACHE.mkdir(parents=True, exist_ok=True)


def calibrate_preset(p):
    """calibrated() with a memory: a run that was interrupted starts again from where it was. A result is
    found again only for the same renderer, the same preset and the same voices."""
    what = json.dumps([RENDERER, p["ci"], p["params"], p["target"], CATEGORIES[p["ci"]]["src"], LOWEST, HIGHEST], sort_keys=True)
    f = CACHE / f"{hashlib.sha256(what.encode()).hexdigest()[:24]}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    r = calibrated(p)
    f.write_text(json.dumps(r), encoding="utf-8")
    return r


def calibrated(p):
    """Runs in a worker process: calibration, then verification on voices never used before."""
    ci = p["ci"]
    settings = {k: to_value(k, v) for k, v in p["params"].items()}
    sources = [real_source(ci)] + ([synthetic_source(ci)] if CATEGORIES[ci]["src"]["style"] == SING else [])
    thr, reached = calibrate(sources, settings, p["target"])
    settings["threshold"] = thr
    return thr, reached, measure(real_source(ci, True), settings, True), measure(synthetic_source(ci), settings, True)


def build_presets():
    presets = []
    for ci, c in enumerate(CATEGORIES):
        variants = [(f"{c['name']} {vn}", inten, tgt, dict(vp), vdesc) for vn, inten, tgt, vp, vdesc in VARIANTS]
        sname, sparams, starget, sdesc = c["special"]
        variants.append((f"{c['name']} {sname}", None, starget, dict(VARIANTS[1][3], **sparams), sdesc))
        for name, inten, target, vp, vdesc in variants:
            params = {"performance": "Balanced", "lookahead": "5 ms", "thresholdMode": "Relative"}
            params.update(c["base"])
            params.update(vp)
            if c["name"] in ("Aggressive Sibilance", "Repair", "Extreme Repair", "Harsh Recordings") and "Firm" in name:
                params["stage2"] = True
            presets.append({"ci": ci, "category": c, "name": name, "target": target, "params": params,
                            "variant_desc": vdesc})
    return presets


def write_library():
    """docs/presets/preset_library.md: the catalogue, from the preset files themselves."""
    presets = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(OUT.glob("*.json"))]
    others = [p for p in presets if any(p["parameters"].get(k) for k in ("leveler", "whistle", "engine"))]
    presets = [p for p in presets if p not in others]
    cats = {}
    for p in presets:
        cats.setdefault(p["category"], []).append(p)
    L = ["# Libreria dei preset di fabbrica\n",
         f"{len(presets)} preset in {len(cats)} categorie, generati, tarati e verificati da `Presets/Authoring/factory_presets.py` "
         "(i testi dei preset sono in inglese, come l'interfaccia). Ogni categoria ha quattro preset con scopi diversi: **Gentle** "
         "(tocco leggero, guardia alta), **Balanced** (controllo naturale), **Firm** (controllo deciso, livello naturale più basso) e "
         "una variante specifica della categoria (per esempio latenza zero per il podcast, sibilanti lunghe per il canto, doppie "
         "sfasate per le voci raddoppiate).\n",
         "La soglia di ogni preset è tarata per misura: su voci reali per le categorie parlate, metà su voci reali e metà su canto "
         "sintetico per quelle cantate, sempre attraverso la catena di ripresa della categoria. L'ultima colonna è la riduzione "
         "misurata su **altre** voci reali, mai usate per tarare. Verifica completa: [`preset_verification.md`](preset_verification.md). "
         "**Nessun preset è stato verificato all'ascolto.**\n",
         f"Altri {len(others)} preset usano S Leveler, De-Whistle o i motori Neural e Studio: [`leveler_presets.md`](leveler_presets.md).\n",
         "Campi di ogni preset (spec §10): nome, descrizione, modalità e parametri (inclusi lookahead e range), obiettivo "
         "(`intendedResult`), tipologia di sorgente (`intendedSource`), intensità, limitazioni, note operative (soglia e misure).\n"]
    for name, items in cats.items():
        L += [f"## {name}\n", f"Sorgente: {items[0]['intendedSource']}\n",
              "| Preset | Modo | Performance | Lookahead | Range | Soglia | Intensità | Sibilanti su voci di prova |", "|---|---|---|---|---|---|---|---|"]
        for p in items:
            q = p["parameters"]
            got = p["notes"].split("sibilants ", 1)[1].split(" dB", 1)[0]
            L.append(f"| {p['name']} | {q.get('mode', 'Natural Vocal')} | {q.get('performance', 'Balanced')} | {q.get('lookahead', '5 ms')} | "
                     f"{q.get('range', 8):.0f} dB | {q['threshold']:+.1f} dB | {p['intensity']} | {got} dB |")
        L.append(f"\nLimiti: {items[0]['limitations']}\n")
    (DOCS / "preset_library.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    global SPECS
    if "--library" in sys.argv:
        return write_library()
    SPECS = specs()
    t0 = time.time()
    presets = build_presets()
    workers = int(os.environ.get("ZYGOTE_WORKERS", "6"))
    with ProcessPoolExecutor(workers, initializer=start_worker, initargs=(SPECS,)) as pool:
        results = list(pool.map(calibrate_preset, presets, chunksize=2))

    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.json"):
        if int(old.name[:3]) <= len(presets):       # 201 and up belong to leveler_presets.py
            old.unlink()
    DOCS.mkdir(parents=True, exist_ok=True)
    rows = []
    for i, (p, (thr, reached, m, synth)) in enumerate(zip(presets, results)):
        c = p["category"]
        params = dict(p["params"], threshold=thr)
        intensity = next(label for limit, label in INTENSITY_OF_TARGET if -reached <= limit)
        mode = params.get("mode", "Natural Vocal")
        perf = params.get("performance", "Balanced")
        look = params.get("lookahead", "5 ms")
        rng = params.get("range", 8)
        json_params = {}
        for k, v in params.items():
            s = SPECS[k]
            if s["kind"] == "choice":
                json_params[k] = v if isinstance(v, str) else s["choices"][int(v)]
            elif s["kind"] == "switch":
                json_params[k] = bool(v)
            else:
                json_params[k] = float(v)
        what = p["variant_desc"][0].upper() + p["variant_desc"][1:]
        source = "real voices and synthetic singing" if c["src"]["style"] == SING else "real voices"
        doc = {
            "schema": "zygote-deess-preset", "schemaVersion": 1,
            "name": p["name"], "category": c["name"],
            "description": f"{what} for {c['desc']}. Mode {mode}, {perf} engine, lookahead {look}, range {rng} dB.",
            "intendedSource": c["desc"][0].upper() + c["desc"][1:],
            "intendedResult": f"{what}: {-reached:.1f} dB of reduction on the sibilants of the reference sources ({source} through the "
                              f"category's recording chain; design target {p['target']:.1f} dB), with non-sibilant fricatives, stop bursts "
                              f"and the vowel high band changed as little as possible.",
            "limitations": c["limits"][0].upper() + c["limits"][1:] + ". Calibrated and verified by measurement, not by listening.",
            "intensity": intensity,
            "notes": f"Threshold calibrated to {thr:+.1f} dB re voice. Measured on real voices not used for calibration: sibilants "
                     f"{m['sib']:+.1f} dB, non-sibilant fricatives {m['nonsib']:+.1f} dB, stop bursts {m['plosive']:+.1f} dB, vowel high band "
                     f"{m['vowel_hf']:+.1f} dB; latency {m['latency']} samples at 48 kHz.",
            "author": "ZygoteCode", "version": "1.1.0",
            "parameters": json_params,
        }
        fname = f"{i + 1:03d}_" + "".join(ch if ch.isalnum() else "_" for ch in p["name"]).strip("_") + ".json"
        (OUT / fname).write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
        ok = abs(-reached - p["target"]) <= max(1.0, 0.25 * p["target"])
        rows.append((p["name"], c["name"], mode, intensity, p["target"], thr, reached, m, synth, ok))

    n = len(rows)
    L = ["# Verifica dei preset di fabbrica\n",
         f"Generato da `Presets/Authoring/factory_presets.py`. {n} preset in {len(CATEGORIES)} categorie. La soglia di ogni preset è cercata "
         "finché la riduzione media sulle sibilanti raggiunge l'obiettivo sulle sorgenti di riferimento della sua categoria: voci reali "
         "(PTDB-TUG, 4 voci) per le categorie parlate; metà voci reali e metà canto sintetico per quelle cantate. Le voci reali passano "
         "nella catena della categoria (sibilanti più forti o più deboli, brillantezza, microfono, compressione, saturazione, rumore).\n",
         "La verifica usa **altre** voci reali (parlanti di prova), mai usate per addestrare il rilevatore né per tarare i preset, nella "
         "stessa catena. **Nessun preset è stato verificato all'ascolto.**\n",
         "Ogni valore è la media in dB sui singoli suoni, pesata per la durata, così conta ogni sibilante e non solo le più forti (per le "
         "vocali: energia sopra 3 kHz). Colonne: *Tarato* = riduzione sulle sorgenti di taratura; *Voci di prova* = variazione su "
         "sibilanti, fricative non sibilanti, occlusive, vocali; *Sintetico* = sibilanti della voce sintetica della categoria. OK = taratura entro "
         "max(1 dB, 25 %) dall'obiettivo.\n",
         "| # | Preset | Categoria | Modo | Intensità | Obiettivo (dB) | Soglia (dB re voce) | Tarato | Voci di prova: sibilanti | fricative | "
         "occlusive | vocali HF | Sintetico | Latenza | OK |", "|---" * 15 + "|"]
    for i, (name, catname, mode, inten, tgt, thr, reached, m, syn, ok) in enumerate(rows):
        L.append(f"| {i + 1} | {name} | {catname} | {mode} | {inten} | {tgt:.1f} | {thr:+.1f} | {reached:+.2f} | {m['sib']:+.2f} | "
                 f"{m['nonsib']:+.2f} | {m['plosive']:+.2f} | {m['vowel_hf']:+.2f} | {syn['sib']:+.2f} | {m['latency']} | {'sì' if ok else 'no'} |")
    med = lambda k, j=7: np.median([r[j][k] for r in rows])
    diff = np.array([r[7]["sib"] - r[6] for r in rows])
    L.append("")
    L.append(f"Riepilogo: obiettivo raggiunto in {sum(r[9] for r in rows)}/{n} preset. Mediane sulle voci di prova: sibilanti {med('sib'):+.2f} dB, "
             f"fricative {med('nonsib'):+.2f} dB, occlusive {med('plosive'):+.2f} dB, vocali HF {med('vowel_hf'):+.2f} dB. Differenza tra voci di prova "
             f"e taratura: mediana {np.median(diff):+.2f} dB, dal 10° al 90° percentile {np.percentile(diff, 10):+.2f} … {np.percentile(diff, 90):+.2f} dB. "
             f"Soglie da {min(r[5] for r in rows):+.1f} a {max(r[5] for r in rows):+.1f} dB re voce.")
    (DOCS / "preset_verification.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    write_library()
    print(L[-1])
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
