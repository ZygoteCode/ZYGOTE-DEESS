"""ZSCE on real speech: PTDB-TUG sentences SA1 and SA2 read by 20 speakers (48 kHz).

Semi-automatic sibilant labels (docs/validation/dataset_specification.md, section 3):
voicing from the laryngograph, high-band energy from the microphone, the expected sibilants of
the sentence in their known order. SA1 "She had your dark suit in greasy wash water all year":
/sh/ she, /s/ suit, /s z/ greasy, /sh/ wash. SA2 "Don't ask me to carry an oily rag like that":
/s/ ask. The labels measure agreement between the real-time detector and an offline, non-causal
labeller with sentence knowledge - not phonetic ground truth - and spectrograms with the labels
are written for visual checking.

    .venv\\Scripts\\python.exe Research\\Python\\validate_real_speech.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd.audio import read_wav  # noqa: E402
from zd.render import ROOT, render  # noqa: E402

DATA = ROOT.parent / "ZYGOTE-TUNE" / "Research" / "Datasets" / "PTDB-TUG" / "extracted" / "SPEECH DATA"
OUT = ROOT / "Research" / "Reports"
FIG = ROOT / "Research" / "Generated" / "ptdb"
EXPECTED = {"sa1": 4, "sa2": 1}
DECIMATION = 48


def envelope_db(x, fs, tau=0.005):
    a = np.exp(-1.0 / (tau * fs))
    e = signal.lfilter([1 - a], [1, -a], x * x)
    return 10 * np.log10(e + 1e-14)


def segments(mask, min_len, merge):
    """Runs of True as (start, end) samples, merging gaps shorter than `merge`."""
    edges = np.flatnonzero(np.diff(np.concatenate([[0], mask.astype(int), [0]])))
    runs = list(zip(edges[::2], edges[1::2]))
    merged = []
    for s, e in runs:
        if merged and s - merged[-1][1] < merge:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))
    return [(s, e) for s, e in merged if e - s >= min_len]


def label_file(mic, lar, fs, sentence):
    """Returns per-sample labels: 0 sibilant, 1 other unvoiced frication/burst, 2 voiced, 5 silence."""
    n = mic.size
    lar_hp = signal.sosfilt(signal.butter(2, 60.0, "high", fs=fs, output="sos"), lar)
    lar_db = envelope_db(lar_hp, fs, 0.01)
    # The laryngograph channel has only ~10 dB between its noise floor and voicing in these files:
    # the voicing threshold sits 30 % of that range above the floor.
    lar_floor = np.percentile(lar_db, 5)
    voiced = lar_db > lar_floor + 0.3 * (np.max(lar_db) - lar_floor)
    # The laryngograph flickers inside fricatives: median-filter the voicing decision over 15 ms.
    k = int(0.015 * fs) | 1
    voiced = signal.medfilt(voiced.astype(float)[:: 16], max(3, (k // 16) | 1)).repeat(16)[: voiced.size] > 0.5
    hf = signal.sosfilt(signal.butter(4, [2500.0, min(12000.0, 0.45 * fs)], "band", fs=fs, output="sos"), mic)
    hf_db = envelope_db(hf, fs)
    floor = np.percentile(hf_db, 10)
    level_db = envelope_db(mic, fs, 0.01)
    lab = np.full(n, 5, dtype=np.int8)
    lab[voiced] = 2
    cand = (~voiced) & (hf_db > floor + 20.0)
    segs = segments(cand, int(0.004 * fs), int(0.025 * fs))
    # High-band centroid of each candidate (sibilants: compact energy high up; /h/: low, formant-like).
    feats = []
    for s, e in segs:
        f, p = signal.welch(mic[s:e], fs, nperseg=min(1024, e - s))
        band = (f > 1000) & (f < 16000)
        cen = np.sum(f[band] * p[band]) / (np.sum(p[band]) + 1e-20)
        lo = np.mean(p[(f > 800) & (f < 2500)]) + 1e-20
        hi = np.max(p[(f > 2500) & (f < 13000)]) + 1e-20
        feats.append(((e - s) / fs, cen, 10 * np.log10(hi / lo), np.mean(hf_db[s:e])))
    order = [i for i in range(len(segs)) if feats[i][0] >= 0.045 and feats[i][1] > 3000.0]
    order = sorted(order, key=lambda i: -feats[i][3])[: EXPECTED[sentence]]
    sib = set(order)
    for i, (s, e) in enumerate(segs):
        lab[s:e] = 0 if i in sib else 1
    found = len(sib)
    return lab, found, segs, feats, sib


def metrics(lab, prob, rows, thr=0.5):
    t = np.minimum((np.arange(rows) + 1) * DECIMATION - 1, lab.size - 1)
    y = lab[t]
    change = np.flatnonzero(np.diff(lab)) + 0.5
    if change.size:
        pos = np.searchsorted(change, t)
        d = np.minimum(np.abs(t - change[np.clip(pos - 1, 0, change.size - 1)]), np.abs(change[np.clip(pos, 0, change.size - 1)] - t))
        keep = d > 0.005 * 48000
    else:
        keep = np.ones(t.size, bool)
    return y[keep], prob[keep]


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    rows_all = {"learned": [], "rules": [], "classic": []}
    labels_all = []
    events = {"labelled": 0, "detected": 0, "spurious_on_other": 0, "other_segments": 0}
    gr = {"sib": [], "other": [], "voiced": []}
    found_counts = []
    count_rows = []
    speakers = [(sex, f"{sex[0]}{i:02d}") for sex in ("FEMALE", "MALE") for i in range(1, 11)]
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figs = 0
    for sex, spk in speakers:
        for sentence in ("sa1", "sa2"):
            mic_path = DATA / sex / "MIC" / spk / f"mic_{spk}_{sentence}.wav"
            lar_path = DATA / sex / "LAR" / spk / f"lar_{spk}_{sentence}.wav"
            if not mic_path.exists():
                continue
            fs, mic = read_wav(mic_path)
            _, lar = read_wav(lar_path)
            mic = mic / (np.max(np.abs(mic)) + 1e-9) * 0.5
            lab, found, segs, feats, sib = label_file(mic, lar, fs, sentence)
            found_counts.append((spk, sentence, found, EXPECTED[sentence]))
            res = render(mic, fs, {"mode": 6, "performance": 2, "threshold": -24.0, "range": 8.0}, decimation=DECIMATION)
            cols = {n: res.telemetry[:, k].astype(np.float64) for k, n in enumerate(res.columns)}
            rows = res.telemetry.shape[0]
            for name, prob in (("learned", cols["p_sibilant"]),):
                y, p = metrics(lab, prob, rows)
                rows_all[name].append(p)
            labels_all.append(metrics(lab, cols["p_sibilant"], rows)[0])
            # rules and classic recomputed from telemetry (same formulas as fit_classifier.py)
            import fit_classifier as F
            F.RULES.update(intense_lo=-28.0, intense_hi=-20.0, compact_lo=14.0, compact_hi=20.0)
            pr = F.rules_probability(cols)[:, 0]
            rows_all["rules"].append(metrics(lab, pr, rows)[1])
            rows_all["classic"].append(metrics(lab, (cols["rel_hf"] >= -7.0).astype(float), rows)[1])
            # events and applied reduction
            t = np.minimum((np.arange(rows) + 1) * DECIMATION - 1, lab.size - 1)
            active = cols["event_active"] > 0.5
            for i, (s, e) in enumerate(segs):
                r0, r1 = s // DECIMATION, max(s // DECIMATION + 1, e // DECIMATION)
                hit = np.mean(active[r0:r1]) > 0.3
                if i in sib:
                    events["labelled"] += 1
                    events["detected"] += int(hit)
                else:
                    events["other_segments"] += 1
                    events["spurious_on_other"] += int(hit)
            # count-based metric: ZTPE events longer than 20 ms vs sibilants expected in the sentence
            ev = segments(active, int(0.020 * fs / DECIMATION), 1)
            conf = cols["confidence"]
            strong = [e for e in ev if np.max(conf[e[0]:e[1]]) > 0.5]
            count_rows.append((spk, sentence, len(strong), EXPECTED[sentence], len(ev)))
            grs = cols["gr_s"] + cols["gr_sh"]
            gr["sib"].append(grs[lab[t] == 0])
            gr["other"].append(grs[lab[t] == 1])
            gr["voiced"].append(grs[lab[t] == 2])
            if figs < 12 and (sentence == "sa1" or figs >= 8):
                figs += 1
                f, tt, S = signal.spectrogram(mic, fs, nperseg=512, noverlap=384)
                fig, ax = plt.subplots(2, 1, figsize=(12, 5), sharex=True, gridspec_kw={"height_ratios": [3, 1]})
                ax[0].pcolormesh(tt, f / 1000, 10 * np.log10(S + 1e-12), shading="auto", cmap="magma", vmin=-110, vmax=-30)
                ax[0].set_ylim(0, 16)
                ax[0].set_ylabel("kHz")
                for i, (s, e) in enumerate(segs):
                    ax[0].axvspan(s / fs, e / fs, color="cyan" if i in sib else "white", alpha=0.25)
                ax[0].set_title(f"{spk} {sentence}: ciano = sibilanti etichettate, bianco = altra frizione/burst")
                tr = np.arange(rows) * DECIMATION / fs
                ax[1].plot(tr, cols["p_sibilant"], lw=0.8, label="P(sibilante) ZSCE")
                ax[1].plot(tr, cols["event_active"], lw=0.8, label="evento ZTPE")
                ax[1].plot(np.arange(lab.size) / fs, (lab == 0) * 1.05, lw=0.6, label="etichetta sibilante")
                ax[1].legend(loc="upper right", fontsize=7)
                fig.tight_layout()
                fig.savefig(FIG / f"{spk}_{sentence}.png", dpi=80)
                plt.close(fig)

    y = np.concatenate(labels_all)
    L = ["# ZSCE su parlato reale (PTDB-TUG SA1/SA2)\n",
         "Etichette semi-automatiche (laringografo + energia della banda alta + numero e ordine delle sibilanti attese nella frase): "
         "misurano l'accordo con un etichettatore offline non causale, non la verità fonetica. Righe a meno di 5 ms da un cambio di "
         "etichetta escluse. Classe 'altra frizione' = segmenti sordi ad alta energia non scelti come sibilanti (burst e aspirazioni di "
         "/t k d g/, /h/).\n",
         f"Sibilanti trovate dall'etichettatore / attese: {sum(c[2] for c in found_counts)} / {sum(c[3] for c in found_counts)} "
         f"({len(found_counts)} file).\n",
         "| Rilevatore | Precision | Recall | F1 | FPR su altra frizione | FPR su sonoro | FPR su silenzio |",
         "|---|---|---|---|---|---|---|"]
    for name, title in (("learned", "ZSCE appreso (addestrato solo su sintetico)"), ("rules", "ZSCE regole"),
                        ("classic", "Classico: banda alta >= -7 dB re voce")):
        p = np.concatenate(rows_all[name]) >= 0.5
        truth = y == 0
        tp, fp, fn = np.sum(p & truth), np.sum(p & ~truth), np.sum(~p & truth)
        prec, rec = tp / max(tp + fp, 1), tp / max(tp + fn, 1)
        f1 = 2 * prec * rec / max(prec + rec, 1e-12)
        fpr = lambda c: np.mean(p[y == c]) if np.any(y == c) else float("nan")
        L.append(f"| {title} | {prec:.3f} | {rec:.3f} | {f1:.3f} | {fpr(1):.3f} | {fpr(2):.3f} | {fpr(5):.3f} |")
    L.append("")
    L.append(f"Eventi ZTPE (modo Intelligent Hybrid, Balanced): sibilanti etichettate rilevate {events['detected']}/{events['labelled']} "
             f"({100 * events['detected'] / max(events['labelled'], 1):.0f} %); segmenti di altra frizione che hanno acceso un evento "
             f"{events['spurious_on_other']}/{events['other_segments']} ({100 * events['spurious_on_other'] / max(events['other_segments'], 1):.0f} %).\n")
    g = {k: np.concatenate(v) for k, v in gr.items()}
    L.append(f"Riduzione applicata (S + SH, dB, media): sibilanti {np.mean(g['sib']):.2f}, altra frizione {np.mean(g['other']):.2f}, "
             f"sonoro {np.mean(g['voiced']):.3f}.\n")
    diffs = np.array([c[2] - c[3] for c in count_rows])
    L.append(f"Eventi ZTPE > 20 ms per frase, tutti: SA1 {np.mean([c[4] for c in count_rows if c[1] == 'sa1']):.2f}, "
             f"SA2 {np.mean([c[4] for c in count_rows if c[1] == 'sa2']):.2f}.")
    L.append(f"Conteggio per frase (eventi ZTPE > 20 ms con confidenza > 0,5 contro sibilanti attese: SA1 4, SA2 1), {len(count_rows)} file: esatto in "
             f"{np.mean(diffs == 0) * 100:.0f} %, entro +-1 in {np.mean(np.abs(diffs) <= 1) * 100:.0f} %; differenza media {np.mean(diffs):+.2f} "
             f"(positiva = eventi in più). SA1: {np.mean([c[2] for c in count_rows if c[1] == 'sa1']):.2f} eventi in media; "
             f"SA2: {np.mean([c[2] for c in count_rows if c[1] == 'sa2']):.2f}.\n")
    L.append(f"Spettrogrammi con le etichette (controllo visivo): `Research/Generated/ptdb/` (non nel repository).")
    (OUT / "real_speech_ptdb.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
