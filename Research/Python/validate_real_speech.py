"""What the de-esser does to real voices it has never seen, phone by phone, against the previous release.

Material: PTDB-TUG, the 6 held-out speakers (zd/ptdb.py), 30 sentences each, as recorded, with the
automatic phone labels; and VocalSet, 6 held-out singers on single vowels, where nothing should
change. Both versions run as whole processors (Natural Vocal, Balanced, 5 ms lookahead); the
measure is the change of energy above 2 kHz inside every labelled phone, input against output.

  same settings   the default threshold (-12 dB) and -20 dB: what changes for who updates
  equal work      each version's own threshold for the same 3 dB mean reduction of the sibilants

    .venv\\Scripts\\python.exe Research\\Python\\validate_real_speech.py

Needs build/baseline_v0.3.0/zygote_render.exe, built from the tag. Report: Research/Reports/real_speech_ptdb.md
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import singing_rows as V  # noqa: E402
from zd import lexicon as LX, ptdb as R, scoring as S  # noqa: E402
from zd.audio import read_wav  # noqa: E402
from zd.render import BASELINE_EXE, ROOT, exe, render  # noqa: E402

BASE = {"mode": 0, "performance": 2}
VERSIONS = {"v0.3.0": ROOT / "build" / "baseline_v0.3.0" / "zygote_render.exe", "v0.4.0": None}
TARGET = 3.0
GROUPS = [("/s/", {"S"}), ("/z/", {"Z"}), ("/sh zh/", {"SH", "ZH"}), ("/ch jh/", {"CH", "JH"}), ("/f th/", {"F", "TH"}), ("/v dh/", {"V", "DH"}),
          ("/h/", {"HH"}), ("/t/", {"T"}), ("/k p/", {"K", "P"}), ("/b d g/", {"B", "D", "G"}), ("vocali", LX.VOWELS), ("sonoranti", LX.SONORANTS)]
SOS = {}


def high_band(x, fs):
    if fs not in SOS:
        SOS[fs] = signal.butter(4, 2000.0, "high", fs=fs, output="sos")
    return signal.sosfilt(SOS[fs], x)


def speech(args):
    """(unit id, duration ms, dB change above 2 kHz) of every phone of one stream."""
    spk, sentences, version, threshold = args
    st = R.stream(spk, sentences)
    r = render(st.audio, st.fs, {**BASE, "threshold": threshold}, telemetry=False, program=VERSIONS[version])
    a, b = high_band(st.audio, st.fs), high_band(r.output[0], st.fs)
    ca, cb = np.cumsum(np.append(0.0, a * a)), np.cumsum(np.append(0.0, b * b))
    out = []
    for u, tag, w, i, j in st.phones:
        if tag or u in ("SIL", "BR", "cl", "vcl", "DX", "TR", "DR") or j - i < 0.008 * st.fs:
            continue
        out.append((LX.UNITS.index(u), 1000 * (j - i) / st.fs, 10 * np.log10((cb[j] - cb[i] + 1e-12) / (ca[j] - ca[i] + 1e-12))))
    return np.array(out)


def singing(args):
    """dB change above 2 kHz in 20 ms frames of sung vowels."""
    singer, version, threshold = args
    audio = []
    for p in V.files(singer, 14):
        fs, x = read_wav(p)
        if fs == 44100.0:
            audio.append(x[: int(20 * fs)] / (np.max(np.abs(x)) + 1e-9) * 0.5)
    x = np.concatenate(audio)
    r = render(x, 44100.0, {**BASE, "threshold": threshold}, telemetry=False, program=VERSIONS[version])
    n = 882
    e = lambda y: (high_band(y, 44100.0)[: y.size // n * n].reshape(-1, n) ** 2).mean(1)
    a, b = e(x), e(r.output[0])
    keep = a > np.percentile(a, 90) * 1e-4      # frames within 40 dB of the loud ones
    return 10 * np.log10((b[keep] + 1e-14) / (a[keep] + 1e-14))


def main():
    t0 = time.time()
    streams = [(s, R.pick_sentences(s, 30)[k: k + 10]) for s in R.TEST_SPEAKERS for k in (0, 10, 20)]
    sib = [LX.UNITS.index(u) for u in ("S", "Z", "SH", "ZH", "CH", "JH")]
    with ProcessPoolExecutor(5) as pool:
        def run(version, threshold):
            return np.concatenate(list(pool.map(speech, [(s, ids, version, threshold) for s, ids in streams])))

        def work(d):
            m = np.isin(d[:, 0], sib)
            return -np.sum(d[m, 1] * d[m, 2]) / np.sum(d[m, 1])     # mean over sibilant time

        table = {}
        for v in VERSIONS:
            for thr in (-12.0, -20.0):
                table[(v, f"{thr:.0f} dB")] = (thr, run(v, thr))
            lo, hi = -45.0, 0.0
            for _ in range(7):
                mid = 0.5 * (lo + hi)
                d = run(v, mid)
                lo, hi = (mid, hi) if work(d) > TARGET else (lo, mid)
            table[(v, "pari lavoro")] = (mid, d)
        sung = {(v, k): np.concatenate(list(pool.map(singing, [(s, v, table[(v, k)][0]) for s in S.SING_TEST])))
                for v in VERSIONS for k in ("-12 dB", "pari lavoro")}
    cols = [(v, k) for k in ("-12 dB", "-20 dB", "pari lavoro") for v in VERSIONS]
    L = ["# De-essing su voci reali mai viste (PTDB-TUG e VocalSet)\n",
         f"6 parlanti di prova ({', '.join(R.TEST_SPEAKERS)}), 30 frasi ciascuno, come registrate; etichette di fono automatiche "
         "([controllo](alignment_check.md)). Processore completo: Natural Vocal, Balanced, lookahead 5 ms, Range 8 dB. Valori: variazione "
         "dell'energia sopra 2 kHz dentro ogni fono, dall'ingresso all'uscita, media sui segmenti (dB).\n",
         "Colonne: soglia predefinita (−12 dB), soglia −20 dB, e pari lavoro, cioè la soglia di ciascuna versione che dà la stessa riduzione "
         f"media di {TARGET:.0f} dB sulle sibilanti (" + ", ".join(f"{v}: {table[(v, 'pari lavoro')][0]:.1f} dB" for v in VERSIONS) + ").\n",
         "| Fono | Segmenti | " + " | ".join(f"{v}, {k}" for v, k in cols) + " |", "|---|---|" + "---|" * len(cols)]
    for name, units in GROUPS:
        ids = [LX.UNITS.index(u) for u in units]
        n = np.isin(table[cols[0]][1][:, 0], ids).sum()
        L.append(f"| {name} | {n} | " + " | ".join(f"{np.mean(table[c][1][np.isin(table[c][1][:, 0], ids), 2]):+.2f}" for c in cols) + " |")
    L += ["", "Quota di segmenti ridotti di almeno 1 dB:\n", "| Fono | " + " | ".join(f"{v}, {k}" for v, k in cols) + " |", "|---|" + "---|" * len(cols)]
    for name, units in GROUPS:
        ids = [LX.UNITS.index(u) for u in units]
        L.append(f"| {name} | " + " | ".join(f"{100 * np.mean(table[c][1][np.isin(table[c][1][:, 0], ids), 2] <= -1.0):.0f} %" for c in cols) + " |")
    L += ["", "## Canto di sole vocali (6 cantanti di prova): qui non dovrebbe succedere nulla\n",
          "| Versione, soglia | Tempo con almeno 1 dB di riduzione | Variazione media | 1 % peggiore |", "|---|---|---|---|"]
    for (v, k), d in sung.items():
        L.append(f"| {v}, {k} | {100 * np.mean(d <= -1.0):.2f} % | {np.mean(d):+.3f} dB | {np.percentile(d, 1):+.2f} dB |")
    (ROOT / "Research" / "Reports" / "real_speech_ptdb.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    exe()
    main()
