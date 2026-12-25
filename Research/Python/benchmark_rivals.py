"""ZYGOTE DEESS against the de-essers on the market, at equal work, on real voices.

Every processor gets the SAME job: its main control is searched (bisection) until the mean
reduction of the sibilants /s z sh/ is 3 dB on calibration voices; then everything else is measured
on other voices. All of them run as VST3 plug-ins in the same offline host (Tools/HostTool), in
stereo at 48 kHz with blocks of 512 samples, every other control at its default unless stated.

  cost       change above 2 kHz of /t/, /k p/, /f th/; above 3 kHz of the vowels; /ch j/ apart
  evenness   level of each sibilant against the vowels within 1.5 s: spread inside a voice
             (10th-90th percentile) and range of the medians of the voices
  lisp risk  sibilants pushed below -17 dB re the voice that were above it
  whistles   long sibilants with a narrow peak (Research/Python/validate_leveler.py)
  onset      change above 3 kHz in the first 10 ms of each sibilant; and, sibilant by sibilant, against the rest of it (rms)
  latency    measured on the audio

Material: PTDB-TUG as recorded (vowels at -20 dBFS). Calibration on 4 training speakers; the
measurements on the 6 test speakers (default) or, while ZYGOTE DEESS is being developed, on 6 other
training speakers (--dev), so that no design decision is taken on the test voices.

    .venv\\Scripts\\python.exe Research\\Python\\benchmark_rivals.py [--dev] [--only NAME ...]

Report: Research/Reports/rivals.md (test voices only).
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from functools import lru_cache  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_leveler as V  # noqa: E402
from zd import corpus as C, lexicon as LX, ptdb as R  # noqa: E402
from zd.hosted import HOST, airwindows_state, host_render  # noqa: E402
from zd.render import ROOT  # noqa: E402

FS = 48000.0
TARGET = -3.0
VST3 = Path("C:/Program Files/Common Files/VST3")
CALIBRATION = ["F01", "M02", "F05", "M07"]
DEV = ["F02", "M04", "F07", "M08", "F10", "M10"]
HP2K = signal.butter(4, 2000.0, "high", fs=FS, output="sos")
HP3K = signal.butter(4, 3000.0, "high", fs=FS, output="sos")
SIB = {"S", "Z", "SH"}
GROUPS = [("/t/", {"T"}), ("/k p/", {"K", "P"}), ("/f th/", {"F", "TH"}), ("/ch j/", {"CH", "JH"})]
CURRENT = ROOT / "build" / "release" / "Source" / "ZygoteDeess_artefacts" / "Release" / "VST3" / "ZYGOTE DEESS.vst3"
NEURAL, STUDIO = {"Engine": 0.5}, {"Engine": 1.0}     # normalised: Classic, Neural, Studio
EASY = {"S Leveler": 1.0, "De-Whistle": 1.0}


def airwindows(intense):
    path = ROOT / "build" / "aw_default_state.bin"
    if not path.exists():
        subprocess.run([str(HOST), "--state", str(RIVALS["Airwindows DeEss"]["path"]), str(path)], check=True)
    return airwindows_state(path.read_bytes(), "DeEss", {0: intense})


# name: plug-in, the control searched for equal work (normalised 0..1), fixed settings, notes
RIVALS = {
    "ZYGOTE DEESS 0.6.0, Classic": dict(path=CURRENT, knob="Threshold", note="all defaults: Classic engine (the one of 0.5.0), Natural Vocal, Balanced, lookahead 5 ms"),
    "ZYGOTE DEESS 0.6.0, Neural": dict(path=CURRENT, knob="Threshold", sets=NEURAL, note="Neural engine, everything else at its default: lookahead 5 ms"),
    "ZYGOTE DEESS 0.6.0, Neural, Zero Latency": dict(path=CURRENT, knob="Threshold", sets=dict(NEURAL, Performance=0.0), note="as above, no latency at all"),
    "ZYGOTE DEESS 0.6.0, Neural, lookahead 15 ms": dict(path=CURRENT, knob="Threshold", sets=dict(NEURAL, Lookahead=5 / 9),
                                                        note="as above, with the latency of FabFilter Pro-DS and iZotope RX"),
    "ZYGOTE DEESS 0.6.0, Studio": dict(path=CURRENT, knob="Threshold", sets=STUDIO, note="Studio engine, everything else at its default: for mixing and mastering"),
    "ZYGOTE DEESS 0.6.0, Neural, S Leveler + De-Whistle": dict(path=CURRENT, knob="S Level", sets=dict(EASY, **NEURAL), note="EASY page, everything else at its default"),
    "ZYGOTE DEESS 0.6.0, Studio, S Leveler + De-Whistle": dict(path=CURRENT, knob="S Level", sets=dict(EASY, **STUDIO), note="EASY page with the Studio engine"),
    "ZYGOTE DEESS 0.6.0, Classic, S Leveler + De-Whistle, Listen Ahead": dict(path=CURRENT, knob="S Level", sets=dict(EASY, **{"Listen Ahead": 1.0}),
                                                                               note="EASY page with Listen Ahead (300 ms), Classic engine: the best of 0.5.0"),
    "FabFilter Pro-DS": dict(path=VST3 / "FabFilter/FabFilter Pro-DS.vst3", knob="Threshold", note="defaults: Single Vocal, Wide Band, lookahead 12 ms"),
    "iZotope RX 12 De-ess": dict(path=VST3 / "iZotope/RX 12 De-ess.vst3", knob="Threshold", note="defaults: Classic, cutoff 2.5 kHz, Fast"),
    "iZotope RX 12 De-ess, Spectral": dict(path=VST3 / "iZotope/RX 12 De-ess.vst3", knob="Threshold", sets={"Algorithm": 1.0},
                                            note="Spectral algorithm, cutoff 2.5 kHz"),
    "oeksound soothe2": dict(path=VST3 / "oeksound/soothe2_x64.vst3", knob="depth", note="defaults (soft mode, emphasis at 5 kHz); a resonance suppressor, not a de-esser"),
    "iZotope Nectar 4 DeEsser": dict(path=VST3 / "iZotope/Nectar 4 DeEsser.vst3", knob="DEESSER: Threshold", note="defaults: 2.5 kHz"),
    "Accusonus ERA 6 De-Esser": dict(path=VST3 / "Accusonus/ERA6_DeEsser.vst3", knob="Processing", note="defaults: Normal mode"),
    "IK Multimedia De Esser": dict(path=VST3 / "IK Multimedia/De Esser v6.vst3", knob="De-Ess", note="defaults"),
    "TDR Nova": dict(path=ROOT / "Research/Competitors/tdr_nova/TDR Nova (no installer)/VST3/x64/TDR Nova.vst3", knob="Band 4 Threshold",
                     sets={"Band 4 Dyn": 0.5}, note="band 4 (high shelf at 6 kHz, 2:1, 4/23 ms) made dynamic: its own de-essing set-up"),
    "Airwindows DeEss": dict(path=ROOT / "Research/Competitors/airwindows/Airwindows Consolidated.vst3", knob="Intense (state)",
                             note="Airwindows Consolidated running DeEss; Max DS and Frequency at their defaults"),
}


@lru_cache(maxsize=4)
def material(speakers, count):
    """Real voices one after the other (vowels at -20 dBFS), their phones and labels."""
    audio, phones, labels, off = [], [], [], 0
    for spk in speakers:
        st = R.stream(spk, R.pick_sentences(spk, count, seed=31))
        g = 0.1 / np.sqrt(np.mean(st.audio[st.labels == C.VOWEL] ** 2))
        audio.append(g * st.audio)
        labels.append(st.labels)
        phones += [(u, t, spk, a + off, b + off) for u, t, w, a, b in st.phones]
        off += st.audio.size
    return np.concatenate(audio), phones, np.concatenate(labels)


def run(name, x, value):
    r = RIVALS[name]
    sets = dict(r.get("sets", {}))
    state = None
    if r["knob"] == "Intense (state)":
        state = airwindows(value)
    else:
        sets[r["knob"]] = value
    return host_render(x, FS, r["path"], sets=sets, state=state)


def sibilant_change(x, y, phones):
    hx, hy = np.cumsum(np.append(0, signal.sosfilt(HP2K, x) ** 2)), np.cumsum(np.append(0, signal.sosfilt(HP2K, y) ** 2))
    d = [10 * np.log10((hy[j] - hy[i] + 1e-14) / (hx[j] - hx[i] + 1e-14)) for u, t, s, i, j in phones if u in SIB and not t and j - i > 960]
    return float(np.mean(d))


def calibrate(name):
    x, phones, _ = material(tuple(CALIBRATION), 4)
    f = lambda v: sibilant_change(x, run(name, x, v).output[0], phones)
    lo, hi = 0.0, 1.0
    a, b = f(lo), f(hi)
    if (a - TARGET) * (b - TARGET) > 0:
        best = min(((a, lo), (b, hi)), key=lambda p: abs(p[0] - TARGET))
        return dict(value=best[1], reached=best[0], ok=abs(best[0] - TARGET) < 0.15)
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        m = f(mid)
        if abs(m - TARGET) < 0.03:
            return dict(value=mid, reached=m, ok=True)
        if (a - TARGET) * (m - TARGET) <= 0:
            hi, b = mid, m
        else:
            lo, a = mid, m
    return dict(value=mid, reached=m, ok=abs(m - TARGET) < 0.15)


def measure(x, y, phones, labels):
    """All the measures of one processed recording (x original, y processed, aligned)."""
    out = {}
    h2x, h2y = (np.cumsum(np.append(0, signal.sosfilt(HP2K, v) ** 2)) for v in (x, y))
    h3x, h3y = (np.cumsum(np.append(0, signal.sosfilt(HP3K, v) ** 2)) for v in (x, y))
    ch = lambda cx, cy, i, j: 10 * np.log10((cy[j] - cy[i] + 1e-14) / (cx[j] - cx[i] + 1e-14))
    sib = [(i, j, s) for u, t, s, i, j in phones if u in SIB and not t and j - i > 960]
    out["sibilants"] = float(np.mean([ch(h2x, h2y, i, j) for i, j, s in sib]))
    for gname, units in GROUPS:
        out[gname] = float(np.mean([ch(h2x, h2y, i, j) for u, t, s, i, j in phones if u in units and not t and j - i > 480]))
    vow = labels == C.VOWEL
    out["vowels"] = 10 * np.log10(np.sum(signal.sosfilt(HP3K, y)[vow] ** 2) / np.sum(signal.sosfilt(HP3K, x)[vow] ** 2))
    out["onset"] = float(np.mean([ch(h3x, h3y, i, i + 480) for i, j, s in sib if j - i > 1900]))
    # The same, sibilant by sibilant, against what the rest of it loses: a mean hides starts that lose too much behind others that
    # lose too little.
    out["start"] = float(np.sqrt(np.mean([(ch(h3x, h3y, i, i + 480) - ch(h3x, h3y, i + 960, j)) ** 2 for i, j, s in sib if j - i > 1900])))
    # levels against the vowels within 1.5 s
    vp, vn = np.cumsum(np.append(0, np.where(vow, y * y, 0))), np.cumsum(np.append(0, vow))
    vp0 = np.cumsum(np.append(0, np.where(vow, x * x, 0)))
    level, level0, voice = [], [], []
    for i, j, s in sib:
        a, b = max(0, i - 72000), min(x.size, j + 72000)
        if vn[b] - vn[a] > 7200:
            level.append(10 * np.log10((h2y[j] - h2y[i]) / (j - i) + 1e-14) - 10 * np.log10((vp[b] - vp[a]) / (vn[b] - vn[a])))
            level0.append(10 * np.log10((h2x[j] - h2x[i]) / (j - i) + 1e-14) - 10 * np.log10((vp0[b] - vp0[a]) / (vn[b] - vn[a])))
            voice.append(s)
    level, level0, voice = np.array(level), np.array(level0), np.array(voice)
    med = [np.median(level[voice == s]) for s in sorted(set(voice))]
    out["spread"] = float(np.mean([V.spread(level[voice == s]) for s in sorted(set(voice))]))
    out["medians"] = (float(min(med)), float(max(med)))
    out["lisp"] = float(100 * np.mean((level < -17.0) & (level0 >= -17.0)))
    whistle = [(V.prominence(y[i + 300: j - 300]), V.prominence(x[i + 300: j - 300]), j - i) for i, j, s in sib if j - i > 2600]
    out["whistle_raw"] = whistle
    return out


def whistling(results, name, limit):
    lx, ly = limit
    w = np.array(results[name]["whistle_raw"])
    lim = np.interp(w[:, 2] - 600, lx, ly) + 3.0
    return 100 * np.mean(w[:, 0] > lim), 100 * np.mean(w[:, 1] > lim)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dev", action="store_true", help="measure on 6 other training speakers (development)")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    names = [n for n in RIVALS if not a.only or any(o.lower() in n.lower() for o in a.only)]
    t0 = time.time()
    with ThreadPoolExecutor(5) as pool:
        cal = dict(zip(names, pool.map(calibrate, names)))
        speakers = tuple(DEV if a.dev else R.TEST_SPEAKERS)
        x, phones, labels = material(speakers, 10)
        rendered = dict(zip(names, pool.map(lambda n: run(n, x, cal[n]["value"]), names)))
        res = dict(zip(names, pool.map(lambda n: measure(x, rendered[n].output[0], phones, labels), names)))
    limit = V.noise_limit()
    orig = measure(x, x, phones, labels)
    L = ["# ZYGOTE DEESS e gli altri de-esser, a parità di lavoro\n",
         f"Ogni processore è regolato perché tolga in media **3 dB alle sibilanti** /s z sh/ di {len(CALIBRATION)} voci di taratura; poi è misurato su "
         f"{'6 altre voci di addestramento (sviluppo)' if a.dev else '6 voci di prova mai usate per progettare né per tarare (' + ', '.join(speakers) + ')'}, "
         f"{sum(1 for p in phones if p[0] in SIB and not p[1])} sibilanti. Tutti girano come VST3 nello stesso host, in stereo a 48 kHz, blocchi da 512. "
         "Valori in dB; per le consonanti sopra 2 kHz, per le vocali sopra 3 kHz. *Inizio contro resto*: scarto rms, S per S, tra la riduzione dei primi 10 ms e quella del resto. "
         "**Non è un ascolto.**\n",
         "| Processore | Sibilanti | /t/ | /k p/ | /f th/ | vocali | /ch j/ | S forti e deboli (dentro una voce) | Mediane delle voci | S spinte sotto −17 dB | S lunghe che fischiano | Primi 10 ms | Inizio contro resto, rms | Latenza |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    w0 = whistling({"o": orig}, "o", limit)[1]
    L.append(f"| originale | 0 | 0 | 0 | 0 | 0 | 0 | {orig['spread']:.1f} | {orig['medians'][0]:.1f} … {orig['medians'][1]:.1f} | 0 % | {w0:.0f} % | 0 | 0 | — |")
    for n in names:
        m = res[n]
        L.append(f"| {n} | {m['sibilants']:+.2f} | {m['/t/']:+.2f} | {m['/k p/']:+.2f} | {m['/f th/']:+.2f} | {m['vowels']:+.2f} | {m['/ch j/']:+.2f} | "
                 f"{m['spread']:.1f} | {m['medians'][0]:.1f} … {m['medians'][1]:.1f} | {m['lisp']:.1f} % | {whistling(res, n, limit)[0]:.0f} % | {m['onset']:+.2f} | {m['start']:.2f} | "
                 f"{1000 * rendered[n].latency / FS:.1f} ms{'' if abs(rendered[n].latency - rendered[n].reported) <= 1 else ' (dichiara ' + format(1000 * rendered[n].reported / FS, '.1f') + ')'} |")
    L += ["", "## Impostazioni\n", "| Processore | Controllo cercato | Valore (0–1) | Riduzione raggiunta in taratura | Note |", "|---|---|---|---|---|"]
    for n in names:
        c = cal[n]
        L.append(f"| {n} | {RIVALS[n]['knob']} | {c['value']:.4f} | {c['reached']:+.2f} dB{'' if c['ok'] else ' (non raggiunge −3)'} | {RIVALS[n]['note']} |")
    text = "\n".join(L) + "\n"
    (ROOT / "Research" / "Generated").mkdir(parents=True, exist_ok=True)
    (ROOT / "Research" / "Generated" / f"rivals_{'dev' if a.dev else 'test'}.json").write_text(json.dumps({n: dict(cal=cal[n], **{k: v for k, v in res[n].items() if k != 'whistle_raw'}) for n in names}, indent=1))
    if not a.dev and not a.only:
        (ROOT / "Research" / "Reports" / "rivals.md").write_text(text, encoding="utf-8")
    print(text)
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
