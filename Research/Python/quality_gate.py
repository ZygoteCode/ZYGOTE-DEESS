"""No-regression gate for changes that DO change the sound.

Every measure of the reference release against this build, on training material only (the test
speakers and singers are kept for the final reports). For each measure a direction and a noise
margin decide: better, same or WORSE. A change is accepted only with no WORSE line.

  reduced     share of the energy above 2 kHz of each sound that loses 1 dB or more, by phone (time would count the silence before
              the burst of an affricate as much as its noise); in the pauses, share of the time. Measured on the audio, over 4 ms
  detection   the same while the engine says that it hears a sibilant: judged only between two builds of the same engine (an event
              of Classic is open, also while it does little; Neural answers with a share of the reduction)
  effect      change above 2 kHz (vowels above 3 kHz) of each sound, default settings and three others
  onset       change above 3 kHz in the first 10 ms of each sibilant
  evenness    sibilant level against the vowels within 1.5 s: spread in a voice, range of the medians
  whistles    long sibilants with a narrow peak, and clean ones made worse
  singing     VocalSet training singers, vowels only: time treated as sibilant, time changed > 1 dB
  music       (added when the material exists) drums and cymbals without voice, full mixes

    .venv\\Scripts\\python.exe Research\\Python\\quality_gate.py [--reference 0.3.0] [--quick]
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import singing_rows as SG  # noqa: E402
import validate_leveler as V  # noqa: E402
from zd import corpus as C, lexicon as LX, ptdb as R  # noqa: E402
from zd.audio import read_wav  # noqa: E402
from zd.render import ROOT, exe, render  # noqa: E402

FS = 48000.0
HP2K = signal.butter(4, 2000.0, "high", fs=FS, output="sos")
HP3K = signal.butter(4, 3000.0, "high", fs=FS, output="sos")
SETTINGS = {  # every setting with a network (0.6.0; --engine), against the same setting of the reference
    "default": {},
    "zero latency": {"performance": 0},
    "high quality": {"performance": 3, "mode": 5},
    "easy": {"leveler": 1, "whistle": 1},
    "easy, zero latency": {"leveler": 1, "whistle": 1, "performance": 0},
    # 0.5.0: the S Leveler hears each sibilant to its end (200 ms of latency), against the EASY setting of the reference
    "easy, listen ahead 300 ms": {"leveler": 1, "whistle": 1, "levelerLookahead": 1},
}
NEW_IN = {"levelerLookahead": "0.5.0", "engine": "0.6.0"}  # controls the reference does not have: left out when it renders
GROUPS = [("/s z sh/", {"S", "Z", "SH", "ZH"}), ("/ch j/", {"CH", "JH"}), ("/t/", {"T"}), ("/k p/", {"K", "P"}), ("/f th/", {"F", "TH"}),
          ("/v dh/", {"V", "DH"}), ("/h/", {"HH"}), ("/tr dr/", {"TR", "DR"}), ("vowels", LX.VOWELS)]
TEST_SINGERS = {"female7", "female8", "female9", "male9", "male10", "male11"}


def for_program(settings, program):
    """The settings a program understands: a baseline renders without the controls added after it."""
    if "baseline_v" not in str(program):
        return settings
    version = str(program).split("baseline_v")[1].split("\\")[0].split("/")[0]
    return {k: v for k, v in settings.items() if k not in NEW_IN or NEW_IN[k] <= version}


def decision(r, settings, sibilants=()):
    """When the engine treats what sounds as a sibilant, one value per millisecond of the input. Classic: its events. Neural and
    Studio: the answer that decides the gain, which comes some milliseconds later; how many, the sibilants themselves tell."""
    if not settings.get("engine"):
        return r.telemetry[:, r.columns.index("event_active")] > 0.5
    p = r.telemetry[:, r.columns.index("p_aligned")] > 0.5
    if not sibilants:
        return p
    late = [np.mean([np.mean(p[i // 48 + k: j // 48 + k]) for i, j in sibilants]) for k in range(0, 175)]
    k = int(np.argmax(late))
    return np.append(p[k:], np.zeros(k, bool))


def voice_job(args):
    spk, count, program, name, settings = args
    settings = for_program(settings, program)
    st = R.stream(spk, R.pick_sentences(spk, count, seed=41))
    x = 0.1 * st.audio / np.sqrt(np.mean(st.audio[st.labels == C.VOWEL] ** 2))
    r = render(x, FS, settings, decimation=48, program=program)
    y = r.output[0]
    active = decision(r, settings, [(i, j) for u, t, w, i, j in st.phones if u in {"S", "Z", "SH"} and not t and j - i > 1900])
    out = {}
    h2x, h2y = (np.cumsum(np.append(0, signal.sosfilt(HP2K, v) ** 2)) for v in (x, y))
    h3x, h3y = (np.cumsum(np.append(0, signal.sosfilt(HP3K, v) ** 2)) for v in (x, y))
    energy = np.diff(h2x[:: 48])
    active = np.append(active, np.zeros(max(0, energy.size - active.size), bool))[: energy.size]
    ch = lambda cx, cy, i, j: 10 * np.log10((cy[j] - cy[i] + 1e-14) / (cx[j] - cx[i] + 1e-14))
    for g, units in GROUPS:
        seg = [(i, j) for u, t, w, i, j in st.phones if u in units and not t and j - i > 480]
        cx, cy = (h3x, h3y) if g == "vowels" else (h2x, h2y)
        out[("effect", g)] = [ch(cx, cy, i, j) for i, j in seg]
        # detection: the engine's decision 5 ms inside the segment edges (1 ms telemetry rows)
        inner = [slice((i + 240) // 48, max((i + 240) // 48 + 1, (j - 240) // 48)) for i, j in seg]
        out[("detected", g)] = [float(np.sum(energy[k] * active[k]) / (np.sum(energy[k]) + 1e-20)) for k in inner]
    pause = [(i, j) for u, t, w, i, j in st.phones if u in ("SIL", "BR") and j - i > 960]
    out[("detected", "pauses")] = [float(np.mean(active[i // 48: j // 48])) for i, j in pause]
    four = lambda c: c[4:] - c[:-4]
    lost = 10 * np.log10((four(h2y[:: 48]) + 1e-14) / (four(h2x[:: 48]) + 1e-14)) <= -1.0
    lost = np.concatenate([lost[:1], lost, lost[-2:]])[: energy.size]       # the 4 ms around each millisecond
    for g, units in GROUPS:
        inner = [slice((i + 240) // 48, max((i + 240) // 48 + 1, (j - 240) // 48)) for u, t, w, i, j in st.phones if u in units and not t and j - i > 480]
        out[("reduced", g)] = [float(np.sum(energy[k] * lost[k]) / (np.sum(energy[k]) + 1e-20)) for k in inner]
    out[("reduced", "pauses")] = [float(np.mean(lost[i // 48: j // 48])) for i, j in pause]
    sib = [(i, j) for u, t, w, i, j in st.phones if u in {"S", "Z", "SH"} and not t and j - i > 1900]
    out[("onset", "")] = [ch(h3x, h3y, i, i + 480) for i, j in sib]
    vow = st.labels == C.VOWEL
    vp, vn = np.cumsum(np.append(0, np.where(vow, y * y, 0))), np.cumsum(np.append(0, vow))
    lev = []
    for i, j in sib:
        a, b = max(0, i - 72000), min(x.size, j + 72000)
        if vn[b] - vn[a] > 7200:
            lev.append(10 * np.log10((h2y[j] - h2y[i]) / (j - i) + 1e-14) - 10 * np.log10((vp[b] - vp[a]) / (vn[b] - vn[a])))
    out[("levels", "")] = lev
    out[("whistle", "")] = [(V.prominence(y[i + 300: j - 300]), V.prominence(x[i + 300: j - 300]), j - i) for i, j in sib if j - i > 2600]
    return spk, name, program, out


def singer_job(args):
    singer, count, program, name, settings = args
    settings = for_program(settings, program)
    audio, rate = [], None
    for p in SG.files(singer, count):
        fs, x = read_wav(p)
        x = x if x.ndim == 1 else x[0]
        rate = rate or fs
        if fs == rate:
            audio.append(x[: int(15 * fs)] / (np.max(np.abs(x)) + 1e-9) * 0.5)
    x = np.concatenate(audio)
    r = render(x, rate, settings, decimation=int(rate / 1000), program=program)
    active = decision(r, settings)
    hp = signal.butter(4, 2000.0, "high", fs=rate, output="sos")
    n = int(0.010 * rate)
    frames = lambda v: np.mean(signal.sosfilt(hp, v)[: v.size // n * n].reshape(-1, n) ** 2, 1)
    ref, out = frames(x), frames(r.output[0])
    heard = ref > 1e-7
    d = 10 * np.log10((out[heard] + 1e-14) / (ref[heard] + 1e-14))
    return singer, name, program, {("singing", "active"): [float(np.mean(active))], ("singing", "changed"): [float(np.mean(np.abs(d) > 1.0))]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reference", default="0.5.0")
    ap.add_argument("--engine", type=int, default=1, help="1: Neural, 2: Studio, 0: Classic")
    ap.add_argument("--quick", action="store_true", help="fewer sentences, for a first look")
    ap.add_argument("--only", nargs="*", help="only these settings (development); the full gate decides")
    ap.add_argument("--test", action="store_true", help="final report: the test speakers and singers, once, after the design is frozen")
    ap.add_argument("--count", type=int, help="sentences per voice (default 6; 3 with --quick)")
    a = ap.parse_args()
    for name in list(SETTINGS):
        SETTINGS[name] = dict(SETTINGS[name], engine=a.engine)
        if a.only and name not in a.only:
            del SETTINGS[name]
    t0 = time.time()
    ref = ROOT / "build" / f"baseline_v{a.reference}" / "zygote_render.exe"
    progs = [str(ref), str(exe())]
    count = a.count or (3 if a.quick else 6)
    singers = sorted(TEST_SINGERS) if a.test else [s for s in SG.SINGERS if s not in TEST_SINGERS]
    # The networks were trained on the other training speakers: only these four have never been heard by them.
    speakers = R.TEST_SPEAKERS if a.test else (["F05", "M05", "F08", "M08"] if a.engine else R.TRAIN_SPEAKERS)
    jobs = [(s, count, p, n, st) for s in speakers for p in progs for n, st in SETTINGS.items()]
    sjobs = [(s, 2 if a.quick else 4, p, n, st) for s in singers for p in progs for n, st in SETTINGS.items() if n in ("default", "easy")]
    with ProcessPoolExecutor(6) as pool:
        res = list(pool.map(voice_job, jobs, chunksize=2)) + list(pool.map(singer_job, sjobs))
        limit = V.noise_limit()
    data = {}
    for who, name, prog, out in res:
        for k, v in out.items():
            data.setdefault((name, prog) + k, {}).setdefault(who, []).extend(v)
    lx, ly = limit
    rows = []

    def add(label, key, f, better, margin, fmt="{:+.3f}"):
        vals = []
        for prog in progs:
            d = data.get(key[:1] + (prog,) + key[1:])
            vals.append(None if d is None else f(d))
        if None in vals or not all(np.isfinite(vals)):
            return
        r0, r1 = vals
        delta = r1 - r0
        verdict = "info" if better == 0 else ("same" if abs(delta) <= margin else ("better" if delta * better > 0 else "WORSE"))
        rows.append((label, fmt.format(r0), fmt.format(r1), f"{delta:+.3f}", verdict))

    pooled = lambda d: float(np.mean(np.concatenate([np.asarray(v, float) for v in d.values()])))
    for name in SETTINGS:
        for g, _ in GROUPS:
            # An affricate begins as a stop: how much of it counts as a sibilant is a choice, and its change in dB is reported.
            better = {"/s z sh/": +1, "/ch j/": 0}.get(g, -1)
            # The S Leveler leaves a sibilant that is right as it is: how much of them it reduces says nothing about how well.
            levels = SETTINGS[name].get("leveler") and g == "/s z sh/"
            add(f"{name}: reduced {g} (%)", (name, "reduced", g), lambda d: 100 * pooled(d), 0 if levels else better, 0.5, "{:.2f}")
            add(f"{name}: detected {g} (%)", (name, "detected", g), lambda d: 100 * pooled(d), 0 if a.engine else better, 0.5, "{:.2f}")
        add(f"{name}: reduced pauses (%)", (name, "reduced", "pauses"), lambda d: 100 * pooled(d), -1, 0.2, "{:.2f}")
        add(f"{name}: detected pauses (%)", (name, "detected", "pauses"), lambda d: 100 * pooled(d), 0 if a.engine else -1, 0.2, "{:.2f}")
        for g, _ in GROUPS:
            better = 0 if g in ("/s z sh/", "/ch j/") else +1   # the work on sibilants is reported, the cost elsewhere judged
            add(f"{name}: change {g} (dB)", (name, "effect", g), pooled, better, 0.02)
        add(f"{name}: first 10 ms of /s z sh/ (dB)", (name, "onset", ""), pooled, -1, 0.03)
        add(f"{name}: sibilants, spread in a voice (dB)", (name, "levels", ""), lambda d: float(np.mean([V.spread(np.array(v)) for v in d.values()])), -1, 0.1)
        add(f"{name}: sibilants, range of the medians (dB)", (name, "levels", ""),
            lambda d: float(np.ptp([np.median(v) for v in d.values()])), -1, 0.1)

        def whistling(d):
            w = np.array([t for v in d.values() for t in v])
            return 100 * float(np.mean(w[:, 0] > np.interp(w[:, 2] - 600, lx, ly) + 3.0))
        add(f"{name}: long sibilants that whistle (%)", (name, "whistle", ""), whistling, -1, 1.0, "{:.1f}")
    for name in [n for n in ("default", "easy") if n in SETTINGS]:
        add(f"{name}: singing, time treated as sibilant (%)", (name, "singing", "active"), lambda d: 100 * pooled(d), -1, 0.02, "{:.3f}")
        add(f"{name}: singing, time changed by more than 1 dB (%)", (name, "singing", "changed"), lambda d: 100 * pooled(d), -1, 0.02, "{:.3f}")
    engine = ("Classic", "Neural", "Studio")[a.engine]
    L = [f"# v{a.reference} contro il motore {engine} di questa build\n",
         (f"{len(speakers)} voci di prova ({', '.join(speakers)}) × {count} frasi e {len(singers)} cantanti di prova, mai usati per progettare né "
          "per tarare. Ogni misura ha una direzione e un margine di rumore." if a.test else
          f"{len(speakers)} voci di addestramento × {count} frasi, {len(singers)} cantanti di addestramento. Solo materiale di progetto.") + "\n",
         "| Misura | v" + a.reference + " | ora | Δ | esito |", "|---|---|---|---|---|"]
    L += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {'**WORSE**' if r[4] == 'WORSE' else r[4]} |" for r in rows]
    worse = [r for r in rows if r[4] == "WORSE"]
    L.append(f"\n{len(rows)} misure: {sum(r[4] == 'better' for r in rows)} migliori, {sum(r[4] == 'same' for r in rows)} uguali, "
             f"{len(worse)} peggiori, {sum(r[4] == 'info' for r in rows)} solo informative. {time.time() - t0:.0f} s")
    (ROOT / "Research" / "Generated").mkdir(parents=True, exist_ok=True)
    (ROOT / "Research" / "Generated" / "quality_gate.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    if a.test and not a.only and not a.quick:
        name = "no_regression.md" if a.engine == 0 else f"engine_{engine.lower()}.md"
        (ROOT / "Research" / "Reports" / name).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    sys.exit(1 if worse else 0)


if __name__ == "__main__":
    main()
