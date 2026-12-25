"""Factory presets 201 and up: S Leveler, De-Whistle and the two neural engines (0.6.0).

They add to the 200 presets of factory_presets.py, which stay as they are (both stages off, Classic
engine). There is no threshold to calibrate: the wanted level is the setting itself, and with the neural
engines one threshold suits every voice well enough to start from. Each preset is measured on the 6
test voices (PTDB-TUG, as recorded, never used to train the detector or to design the two stages) with
the same measures as Research/Python/validate_leveler.py; the figures go into the preset's own text and
into docs/presets/leveler_presets.md. NOT verified by listening.

    .venv\\Scripts\\python.exe Presets\\Authoring\\leveler_presets.py [--train]

--train: only prints the figures on the 14 training voices (design), writes nothing.
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Research" / "Python"))
sys.path.insert(0, str(ROOT / "Presets" / "Authoring"))
import validate_leveler as V  # noqa: E402  (sets the BLAS threads before numpy is loaded)
import numpy as np  # noqa: E402
from factory_presets import DOCS, OUT, specs, to_value  # noqa: E402
import factory_presets as F  # noqa: E402
from zd import ptdb as R  # noqa: E402

FIRST = 201
LEVELER = {"leveler": True, "mode": "Natural Vocal", "performance": "Balanced", "lookahead": "10 ms"}
WHISTLE = {"whistle": True, "mode": "Natural Vocal", "performance": "Balanced", "lookahead": "10 ms"}
NEURAL = {"engine": "Neural", "mode": "Natural Vocal", "performance": "Balanced", "lookahead": "5 ms"}
STUDIO = dict(NEURAL, engine="Studio")

# name, category, what it does, source, limits, parameters
PRESETS = [
    ("S Leveler Natural", "S Leveler", "Evens the S and keeps a third of the natural difference between loud and soft ones",
     "Any voice, spoken or sung, that has to keep its own way of speaking",
     "The loudest S stay a little louder than the others, on purpose; S Leveler Even removes more of the difference",
     dict(LEVELER, levelerTarget=-11, levelerEvenness=65, levelerLift=2)),
    ("S Leveler Even", "S Leveler", "Every S at the same level against the voice, loud ones down and soft ones up",
     "Any voice whose S jump out at random, or several voices that must match",
     "Very soft S are raised by 3 dB at most, together with the noise under them",
     dict(LEVELER, levelerTarget=-12, levelerEvenness=100, levelerLift=3)),
    ("S Leveler Soft", "S Leveler", "Every S well below the voice, for bright mixes and bright microphones",
     "Bright or heavily compressed voices, and voices that will be brightened later",
     "Two or three dB lower than this and an S starts to sound like TH",
     dict(LEVELER, levelerTarget=-15, levelerEvenness=100, levelerLift=2)),
    ("S Leveler Present", "S Leveler", "Every S clear and close to the voice: loud ones a little down, dull ones up",
     "Dark, distant or lisping voices whose S get lost",
     "Raises the noise under the soft S by up to 6 dB; needs a clean recording",
     dict(LEVELER, levelerTarget=-7, levelerEvenness=100, levelerLift=6)),
    ("S Leveler and De-Whistle", "S Leveler", "Every S at the same level, without its whistle: both stages at full strength",
     "Any voice; the place to start from on the EASY page",
     "10 ms of latency; for monitoring use S Leveler Live",
     dict(LEVELER, levelerTarget=-12, levelerEvenness=100, levelerLift=3, whistle=True)),
    ("S Leveler Podcast", "S Leveler", "The same slightly soft S for every speaker, without whistles",
     "Podcast and interview voices, one instance per speaker with the same setting",
     "One instance on a mix of several speakers follows whoever speaks",
     dict(LEVELER, mode="Broadcast", levelerTarget=-13, levelerEvenness=100, levelerLift=4, whistle=True)),
    ("S Leveler Lead Vocal", "S Leveler", "Evens the S of a sung lead, keeps a little of their difference and takes the edge off whistles",
     "Sung lead vocal, before or after the compressor",
     "The real singing available for the measurements contains vowels only, so the figures come from speech",
     dict(LEVELER, mode="Singing", levelerTarget=-12, levelerEvenness=80, levelerLift=2, whistle=True, whistleAmount=60)),
    ("S Leveler Live", "S Leveler", "Every S at the same level with no latency at all",
     "Live voice and monitoring while recording",
     "Without lookahead the first milliseconds of a loud S pass before the gain arrives",
     dict(LEVELER, performance="Zero Latency", lookahead="Off", levelerTarget=-12, levelerEvenness=100, levelerLift=2)),
    ("De-Whistle Only", "De-Whistle", "Takes the whistle out of the S and leaves everything else as it is",
     "A voice that whistles on S and needs no other de-essing",
     "Whistles below 2.5 kHz or above 12 kHz are out of reach",
     dict(WHISTLE, range=0)),
    ("De-Whistle and De-Ess", "De-Whistle", "The default de-esser, plus the whistle",
     "A voice whose S are both too loud and whistling",
     "The threshold is the default one: a much softer or harsher voice needs its own, or the S Leveler",
     dict(WHISTLE)),
    ("De-Whistle Gentle", "De-Whistle", "Halves the whistle inside the S and leaves everything else as it is",
     "A voice with a slight whistle that belongs to its character",
     "A strong whistle stays audible",
     dict(WHISTLE, range=0, whistleAmount=50)),
    ("De-Whistle Live", "De-Whistle", "Lowers the whistle with no latency at all",
     "Live voice and monitoring while recording",
     "Without lookahead the first milliseconds of a whistle pass before the cut opens: about half as effective as De-Whistle Only",
     dict(WHISTLE, performance="Zero Latency", lookahead="Off", range=0)),
    # 0.5.0: Listen Ahead (300 ms). Every S heard to its end: one exact gain each, first milliseconds included.
    ("S Leveler Post Production", "S Leveler", "Every S at the same level, each one heard to its end before it leaves: one exact gain per S, no whistles",
     "Mixing and post-production of any voice, when 300 ms of latency do not matter",
     "300 ms of latency: not for live use or monitoring while recording",
     dict(LEVELER, levelerTarget=-12, levelerEvenness=100, levelerLift=3, whistle=True, levelerLookahead="300 ms")),
    ("S Leveler Dialogue Post", "S Leveler", "Film and TV dialogue: every S slightly soft and even, heard to its end, no whistles",
     "Dialogue editing and mixing, one instance per character or per microphone",
     "300 ms of latency; a mix of several voices is levelled as one voice",
     dict(LEVELER, mode="Broadcast", levelerTarget=-13, levelerEvenness=100, levelerLift=3, whistle=True, levelerLookahead="300 ms")),
    ("S Leveler Vocal Post", "S Leveler", "Sung lead in the mix: even S, a little of their difference kept, heard to their end",
     "Lead vocal at mixdown, after the compressor",
     "300 ms of latency; the real singing available for the measurements contains vowels only",
     dict(LEVELER, mode="Singing", levelerTarget=-12, levelerEvenness=85, levelerLift=2, whistle=True, whistleAmount=70, levelerLookahead="300 ms")),
    # 0.6.0: the engines whose sibilants are found by a network.
    ("Neural Vocal Gentle", "Neural", "Takes the loudest S down a little, each with one gain from its first millisecond",
     "Any voice, spoken or sung, that needs little", "A whistle inside an S stays as it is: add De-Whistle",
     dict(NEURAL, threshold=-4)),
    ("Neural Vocal Natural", "Neural", "Clear, natural control of the S, the same from the first millisecond to the last",
     "Any voice, spoken or sung; the place to start from with the Neural engine", "A whistle inside an S stays as it is: add De-Whistle",
     dict(NEURAL, threshold=-10)),
    ("Neural Vocal Firm", "Neural", "Firm control of the S with /t/, /k/ and /f/ left alone",
     "Bright, close or compressed voices with a strong S", "For a voice whose S are loud and soft at random the S Leveler is the better tool",
     dict(NEURAL, threshold=-20, range=12, naturalSibilance=-16)),
    ("Neural Live", "Neural", "Control of the S with no latency at all, already in their first 10 ms",
     "Live voice and monitoring while recording", "After digital silence the first 10 ms of an S pass: nothing tells it from a T yet",
     dict(NEURAL, performance="Zero Latency", lookahead="Off", threshold=-10)),
    ("Neural Podcast", "Neural", "Even, slightly soft S for speech",
     "Podcast, interview and voice-over, one instance per speaker", "One instance on a mix of several speakers follows whoever speaks",
     dict(NEURAL, mode="Broadcast", threshold=-12)),
    ("Neural S Leveler", "Neural", "Every S at the same level against the voice, without its whistle",
     "Any voice whose S jump out at random", "10 ms of latency; very soft S are raised by 3 dB at most",
     dict(LEVELER, engine="Neural", levelerTarget=-12, levelerEvenness=100, levelerLift=3, whistle=True)),
    ("Studio Vocal Natural", "Studio", "Every S heard to its end before it is treated: natural control, start and end to the millisecond",
     "Any voice at mixdown; the place to start from with the Studio engine", "About 170 ms of latency: not for live use or monitoring while recording",
     dict(STUDIO, threshold=-10)),
    ("Studio Vocal Firm", "Studio", "Every S heard to its end: firm control that leaves every other consonant alone",
     "Bright, close or compressed voices with a strong S, at mixdown", "About 170 ms of latency: not for live use or monitoring while recording",
     dict(STUDIO, threshold=-20, range=12, naturalSibilance=-16)),
    ("Studio Dialogue", "Studio", "Film and TV dialogue: even, slightly soft S, every one heard to its end",
     "Dialogue editing and mixing, one instance per character or per microphone", "About 170 ms of latency; a mix of several voices is treated as one voice",
     dict(STUDIO, mode="Broadcast", threshold=-12)),
    ("Studio S Leveler", "Studio", "Every S heard to its end and brought to the same level, without its whistle",
     "Mixing and post-production of any voice whose S jump out at random", "About 170 ms of latency; very soft S are raised by 3 dB at most",
     dict(LEVELER, engine="Studio", levelerTarget=-12, levelerEvenness=100, levelerLift=3, whistle=True)),
]


def figures(res, limit, name):
    """Means over the voices: spread of the S, change on S and on the other sounds, whistling S."""
    lx, ly = limit
    level = [r[2][name][0] for r in res]
    ref = [r[2]["originale"][0] for r in res]
    peak, peak0 = (np.concatenate([r[2][k][2] for r in res]) for k in (name, "originale"))
    long = np.isfinite(peak0)
    threshold = np.interp(np.concatenate([r[1] for r in res]) - 600, lx, ly)[long] + 3.0
    cost = [float(np.concatenate([r[2][name][1][k] for r in res]).mean()) for k in range(len(V.OTHERS))]
    med = np.array([np.median(v) for v in level])
    return dict(before=np.mean([V.spread(v) for v in ref]), after=np.mean([V.spread(v) for v in level]),
                sib=float(np.concatenate([a - b for a, b in zip(level, ref)]).mean()), low=med.min(), high=med.max(),
                whistling0=100 * np.mean(peak0[long] > threshold), whistling=100 * np.mean(peak[long] > threshold),
                t=cost[0], fth=cost[2], vowel=cost[4])


def main():
    train = "--train" in sys.argv
    t0 = time.time()
    F.SPECS = S = specs()
    settings = {"originale": None, **{p[0]: {k: to_value(k, v) for k, v in p[5].items()} for p in PRESETS}}
    speakers = R.TRAIN_SPEAKERS if train else R.TEST_SPEAKERS
    with ProcessPoolExecutor(6) as pool:
        limit = pool.submit(V.noise_limit)
        res = list(pool.map(V.voice, [(s, 6 if train else 20, settings) for s in speakers]))
        limit = limit.result()
    count = sum(len(r[1]) for r in res)
    rows = []
    for k, (name, category, what, source, limits, params) in enumerate(PRESETS):
        m = figures(res, limit, name)
        rows.append((name, params, m))
        intensity = "Gentle" if m["sib"] > -2.5 else "Moderate" if m["sib"] > -4.5 else "Strong"
        q = {}
        for pid, v in params.items():
            q[pid] = v if S[pid]["kind"] == "choice" else bool(v) if S[pid]["kind"] == "switch" else float(v)
        how = [f"{params['engine']} engine"] if "engine" in params else []
        if "threshold" in params:
            how.append(f"Threshold {params['threshold']:+.0f} dB re the voice")
        if params.get("leveler"):
            how.append(f"S Level {params['levelerTarget']:+.0f} dB, Evenness {params['levelerEvenness']:.0f} %, Lift Soft S {params['levelerLift']:.0f} dB")
        if params.get("whistle"):
            how.append(f"De-Whistle {params.get('whistleAmount', 100):.0f} %")
        doc = {
            "schema": "zygote-deess-preset", "schemaVersion": 1, "name": name, "category": category,
            "description": f"{what}. {'; '.join(how)}. Mode {params['mode']}, performance {params['performance']}, lookahead {params['lookahead']}.",
            "intendedSource": source,
            "intendedResult": f"{what}. On 6 real voices never used to design it the S of a voice go from a spread of {m['before']:.1f} dB to {m['after']:.1f} dB, "
                              f"the median S of the voices lies between {m['low']:.1f} and {m['high']:.1f} dB re the voice, and "
                              f"{m['whistling']:.0f} % of the long S whistle instead of {m['whistling0']:.0f} %.",
            "limitations": limits + ". Verified by measurement, not by listening.",
            "intensity": intensity,
            "notes": f"{'The threshold is' if 'threshold' in params else 'Needs no calibration: the level is'} set against the voice. Same voices: sibilants {m['sib']:+.1f} dB, /f th/ {m['fth']:+.1f} dB, "
                     f"/t/ {m['t']:+.1f} dB, vowels above 2 kHz {m['vowel']:+.1f} dB.",
            "author": "ZygoteCode", "version": "1.0.0", "parameters": q,
        }
        if not train:
            (OUT / (f"{FIRST + k:03d}_" + "".join(ch if ch.isalnum() else "_" for ch in name) + ".json")).write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    L = ["# Preset S Leveler, De-Whistle e motori neurali\n",
         f"{len(PRESETS)} preset ({FIRST}–{FIRST + len(PRESETS) - 1}), generati e misurati da `Presets/Authoring/leveler_presets.py`. Si aggiungono ai 200 di "
         "[`preset_library.md`](preset_library.md), rimasti identici (entrambi gli stadi spenti, motore Classic). Non c'è una soglia da tarare: il livello voluto è "
         "l'impostazione stessa, uguale per ogni voce; quelli con i motori Neural e Studio e una soglia partono da un valore che va bene per quasi tutte.\n",
         f"Misure su {count} sibilanti di {len(speakers)} voci reali {'di addestramento' if train else 'mai usate per addestrare il rilevatore né per progettare i due stadi'} "
         f"({', '.join(speakers)}), come registrate; livelli sopra 2 kHz rispetto alle vocali vicine. *Dentro una voce*: distanza tra il 10° e il 90° percentile. "
         "**Nessun preset è stato verificato all'ascolto.**\n",
         "| # | Preset | S Level | Evenness | Lift | De-Whistle | Motore | Dentro una voce (dB) | Mediane delle voci (dB) | S che fischiano | S | /f th/ | /t/ | vocali |",
         "|---" * 14 + "|"]
    for k, (name, p, m) in enumerate(rows):
        lev = p.get("leveler")
        L.append(f"| {FIRST + k} | {name} | {str(p['levelerTarget']) + ' dB' if lev else '—'} | {str(p['levelerEvenness']) + ' %' if lev else '—'} | "
                 f"{str(p['levelerLift']) + ' dB' if lev else '—'} | {str(p.get('whistleAmount', 100)) + ' %' if p.get('whistle') else '—'} | "
                 f"{p['mode']}, {p['performance']}, {p['lookahead']} | {m['before']:.1f} → {m['after']:.1f} | {m['low']:.1f} … {m['high']:.1f} | "
                 f"{m['whistling0']:.0f} % → {m['whistling']:.0f} % | {m['sib']:+.1f} | {m['fth']:+.2f} | {m['t']:+.2f} | {m['vowel']:+.2f} |")
    if not train:
        L += ["", "## Per chi sono e limiti\n"] + [f"- **{n}** — {s}. {lim}." for n, _, _, s, lim, _ in PRESETS]
        (DOCS / "leveler_presets.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        F.write_library()
    print("\n".join(L[4:]))
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
