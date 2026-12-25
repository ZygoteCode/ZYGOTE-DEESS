"""ZYGOTE DEESS around a real compressor and a real reverb, and on real doubles and choirs.

  compression  real voices through FabFilter Pro-C 2 (Clean, threshold -30 dB, 4:1, attack 5 ms,
               release 80 ms, auto gain): how much louder the sibilants come out against the vowels,
               with no de-esser, with ZYGOTE DEESS before the compressor and after it
  reverb       the same voices into FabFilter Pro-R 2 (100 % wet, its defaults): high band of the
               reverb return with and without ZYGOTE DEESS on the send
  ensembles    Choral Singing Dataset (Cuesta et al. 2018, CC BY-NC 4.0, local copy): each singer on
               a track of their own. A double = two singers of the same part, a section = four, the
               choir = sixteen. The sibilants of each singer come from their own track (the engine's
               detection, default settings); on the mix: reduction while some singer sings a
               sibilant, and time reduced by more than 1 dB while nobody does.

    .venv\\Scripts\\python.exe Research\\Python\\validate_ensembles.py [--train]

--train: training speakers (development); default: the test speakers, report
Research/Reports/ensembles.md.
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import corpus as C, ptdb as R  # noqa: E402
from zd.audio import read_wav  # noqa: E402
from zd.hosted import host_render  # noqa: E402
from zd.render import ROOT, exe, render  # noqa: E402

FS = 48000.0
VST3 = Path("C:/Program Files/Common Files/VST3/FabFilter")
COMP = (VST3 / "FabFilter Pro-C 2.vst3", {"Threshold": "-30", "Ratio": "4", "Attack": "5", "Release": "80"})
VERB = (VST3 / "FabFilter Pro-R 2.vst3", {"Mix": "100"})
CSD = ROOT / "Research" / "Datasets" / "choral_singing" / "ChoralSingingDataset"
SIB = {"S", "Z", "SH"}


def preset(name):
    """Engine settings of a factory preset (choices by index)."""
    spec = json.loads((ROOT / "build" / "params_now.json").read_text(encoding="utf-8"))
    spec = {s["id"]: s for s in spec}
    d = json.loads(next((ROOT / "Presets" / "Factory").glob(f"*_{name}.json")).read_text(encoding="utf-8"))
    out = {}
    for k, v in d["parameters"].items():
        s = spec[k]
        out[k] = float(s["choices"].index(v)) if s["kind"] == "choice" else (1.0 if v is True else 0.0 if v is False else float(v))
    return out


def deess(x, fs, settings):
    return render(x, fs, settings, telemetry=False).output


def sib_levels(y, st, x0):
    """Level above 2 kHz of each sibilant against the vowels within 1.5 s, per sibilant."""
    hp = signal.butter(4, 2000.0, "high", fs=FS, output="sos")
    h = np.cumsum(np.append(0, signal.sosfilt(hp, y) ** 2))
    vow = st.labels == C.VOWEL
    vp, vn = np.cumsum(np.append(0, np.where(vow, y * y, 0))), np.cumsum(np.append(0, vow))
    out = []
    for u, t, w, i, j in st.phones:
        if u in SIB and not t and j - i > 1900:
            a, b = max(0, i - 72000), min(y.size, j + 72000)
            if vn[b] - vn[a] > 7200:
                out.append(10 * np.log10((h[j] - h[i]) / (j - i) + 1e-14) - 10 * np.log10((vp[b] - vp[a]) / (vn[b] - vn[a])))
    return np.array(out)


def voice_job(args):
    spk, = args
    st = R.stream(spk, R.pick_sentences(spk, 8, seed=7))
    x = 0.1 * st.audio / np.sqrt(np.mean(st.audio[st.labels == C.VOWEL] ** 2))
    comp = lambda v: host_render(v, FS, COMP[0], texts=COMP[1]).output[0]
    out = {"original": sib_levels(x, st, x), "compressed": sib_levels(c := comp(x), st, x)}
    for name, s in (("Compressed Vocals Balanced", preset("Compressed_Vocals_Balanced")), ("default", {}), ("S Leveler", {"leveler": 1})):
        out[f"{name}, then compressor"] = sib_levels(comp(deess(x, FS, s)[0]), st, x)
    for name, s in (("Compressed Vocals Post Compressor", preset("Compressed_Vocals_Post_Compressor")), ("default", {}), ("S Leveler", {"leveler": 1})):
        out[f"compressor, then {name}"] = sib_levels(deess(c, FS, s)[0], st, x)
    # reverb return: high band (above 4 kHz) of the wet signal, with and without the de-esser on the send
    hp4 = signal.butter(4, 4000.0, "high", fs=FS, output="sos")
    e = lambda v: float(np.sum(signal.sosfilt(hp4, v) ** 2))
    wet0 = host_render(x, FS, VERB[0], texts=VERB[1]).output[0]
    rev = {}
    for name, s in (("default", {}), ("S Leveler", {"leveler": 1})):
        rev[name] = 10 * np.log10(e(host_render(deess(x, FS, s)[0], FS, VERB[0], texts=VERB[1]).output[0]) / e(wet0))
    return out, rev


SECONDS = 60.0


def track(f):
    fs, x = read_wav(f)
    x = x if x.ndim == 1 else x[:, 0] if x.shape[1] <= 2 else x[0]
    return fs, x[: int(SECONDS * fs)]


def reference(f):
    """When this singer sings a sibilant (the engine on their own track, default settings), 1 ms rows."""
    fs, x = track(f)
    r = render(x, fs, {}, decimation=int(fs / 1000))
    return str(f), r.telemetry[:, r.columns.index("event_active")] > 0.5


def ensemble_job(args):
    group, files, refs, settings = args
    tracks = [track(f) for f in files]
    fs = tracks[0][0]
    n = min(t[1].size for t in tracks)
    dec = int(fs / 1000)
    ref = np.zeros(n // dec + 1, bool)
    for f in files:
        a = refs[str(f)][: ref.size]
        ref[: a.size] |= a
    mix = np.sum([t[1][:n] for t in tracks], axis=0) / np.sqrt(len(tracks))
    out = {}
    for name, st in settings.items():
        r = render(mix, fs, st, decimation=dec)
        gr = np.maximum.reduce([r.telemetry[:, r.columns.index(c)] for c in ("gr_s", "gr_sh", "gr_stage2", "gr_broadband")] + [np.maximum(0, r.telemetry[:, r.columns.index("leveler_gain")])])
        gr = np.roll(gr, -(r.latency // dec))
        m = min(gr.size, ref.size)
        near = np.convolve(ref[:m].astype(float), np.ones(41), "same") > 0
        sel = ref[:m]
        out[name] = (float(np.mean(gr[:m][sel])) if sel.any() else np.nan, float(np.mean((gr[:m] > 1.0) & ~near)), float(np.mean(gr[:m][sel] > 1.0)) if sel.any() else np.nan)
    return group, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    subprocess.run([str(exe()), "--list-params", str(ROOT / "build" / "params_now.json")], check=True)
    speakers = R.TRAIN_SPEAKERS[:6] if a.train else R.TEST_SPEAKERS
    songs = sorted({p.name.split("_")[1] for p in CSD.glob("CSD_*_*_1.wav")})
    groups = []
    for song in songs:
        for part in ("soprano", "alto", "tenor", "bass"):
            groups.append((f"double {song} {part}", [CSD / f"CSD_{song}_{part}_{k}.wav" for k in (1, 2)]))
            groups.append((f"section {song} {part}", [CSD / f"CSD_{song}_{part}_{k}.wav" for k in (1, 2, 3, 4)]))
        groups.append((f"choir {song}", [CSD / f"CSD_{song}_{part}_{k}.wav" for part in ("soprano", "alto", "tenor", "bass") for k in (1, 2, 3, 4)]))
    settings = {"default": {}, "Doubled Vocals Balanced": preset("Doubled_Vocals_Balanced"), "Choir Balanced": preset("Choir_Balanced"),
                "S Leveler": {"leveler": 1}, "Neural": {"engine": 1}, "Studio": {"engine": 2}, "Doubled Vocals Balanced, Neural": dict(preset("Doubled_Vocals_Balanced"), engine=1),
                "Choir Balanced, Neural": dict(preset("Choir_Balanced"), engine=1), "Choir Balanced, Studio": dict(preset("Choir_Balanced"), engine=2)}
    with ProcessPoolExecutor(6) as pool:
        vfut = [pool.submit(voice_job, (s,)) for s in speakers]
        refs = dict(pool.map(reference, sorted({f for g, fs in groups for f in fs})))
        rows = list(pool.map(ensemble_job, [(g, f, refs, settings) for g, f in groups]))
        vres = [v.result() for v in vfut]
    eres = {n: [(g, *o[n]) for g, o in rows] for n in settings}
    L = ["# ZYGOTE DEESS con un compressore e un riverbero veri, su voci doppie e cori veri\n",
         f"{'Voci di addestramento' if a.train else '6 voci di prova'} ({', '.join(speakers)}), 8 frasi ciascuna. Compressore: FabFilter Pro-C 2, "
         "Clean, soglia −30 dB, 4:1, attacco 5 ms, rilascio 80 ms, guadagno automatico. Riverbero: FabFilter Pro-R 2, 100 % bagnato, "
         "resto predefinito. Livelli delle sibilanti sopra 2 kHz rispetto alle vocali entro 1,5 s. **Non è un ascolto.**\n",
         "## Prima e dopo il compressore\n", "| Catena | Livello mediano delle S (dB re vocali) | S forti e deboli (10°–90°) |", "|---|---|---|"]
    keys = list(vres[0][0])
    for k in keys:
        lev = [v[0][k] for v in vres]
        L.append(f"| {k} | {np.median(np.concatenate(lev)):.1f} | {np.mean([np.percentile(v, 90) - np.percentile(v, 10) for v in lev]):.1f} |")
    L += ["", "## Ritorno del riverbero\n", "Energia sopra 4 kHz del segnale bagnato, con ZYGOTE DEESS sulla mandata, rispetto alla mandata senza.\n",
          "| De-esser sulla mandata | Ritorno sopra 4 kHz |", "|---|---|"]
    for k in vres[0][1]:
        L.append(f"| {k} | {np.mean([v[1][k] for v in vres]):+.2f} dB |")
    L += ["", "## Voci doppie, sezioni e coro (Choral Singing Dataset)\n",
          f"Primi {SECONDS:.0f} s di ogni brano (3 brani). *Lavoro*: riduzione media mentre almeno un cantante canta una sibilante (presa dalla sua traccia). *S prese*: quota di quei momenti "
          "ridotta di più di 1 dB. *Fuori dalle S*: tempo ridotto di più di 1 dB a più di 20 ms da ogni sibilante.\n",
          "| Impostazione | Gruppo | Lavoro (dB) | S prese | Fuori dalle S |", "|---|---|---|---|---|"]
    for n, rows in eres.items():
        for kind in ("double", "section", "choir"):
            sel = [r for r in rows if r[0].startswith(kind)]
            L.append(f"| {n} | {kind} ({len(sel)}) | {np.nanmean([r[1] for r in sel]):.2f} | {100 * np.nanmean([r[3] for r in sel]):.0f} % | {100 * np.mean([r[2] for r in sel]):.2f} % |")
    L.append(f"\n{time.time() - t0:.0f} s")
    if not a.train:
        (ROOT / "Research" / "Reports" / "ensembles.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
