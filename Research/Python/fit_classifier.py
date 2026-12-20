"""Fits the ZSCE multinomial logistic classifier and writes Source/Engine/ZSCE/ClassifierModel.h.

Data: the labelled synthetic corpus (zd/corpus.py), rendered through the production analysis
(zygote_render telemetry, 1 ms rows), so that the training features are exactly the features the
plugin computes. Train and test use disjoint seeds AND disjoint speaker / chain draws.

    .venv\\Scripts\\python.exe Research\\Python\\fit_classifier.py [--quick]

Outputs: ClassifierModel.h (coefficients, normalisation, provenance) and
Research/Reports/classifier_fit.md (confusion matrices and per-class metrics on the test set,
for the learned model and for the deterministic rules running in the same engine).
"""
from __future__ import annotations

import datetime
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zd import corpus as C  # noqa: E402
from zd.features import FEATURE_NAMES, classifier_input  # noqa: E402
from zd.render import ROOT, render  # noqa: E402

QUICK = "--quick" in sys.argv
FS = 48000.0
DECIMATION = 48
GUARD_MS = 3.0  # rows this close to a label change are excluded from training and scoring


def corpus_rows(seeds, singing_share=0.2, seed_offset=0):
    """Renders utterances in batches; returns (X, y, telemetry columns dict) for all rows."""
    xs, ys, tels = [], [], []
    batch = 12
    for start in range(0, len(seeds), batch):
        utts = []
        for s in seeds[start:start + batch]:
            rng = np.random.default_rng(int(s) + seed_offset)
            singing = rng.random() < singing_share
            chain = C.Chain(mic=str(rng.choice(["flat", "condenser_bright", "dynamic", "vintage", "flat"])),
                            compress_db=float(rng.choice([0.0, 0.0, 6.0, 12.0])),
                            saturation=float(rng.choice([0.0, 0.0, 0.0, 0.4])),
                            noise_dbfs=float(rng.uniform(-80, -58)), level_dbfs=float(rng.uniform(-30, -14)))
            utts.append(C.synthesize(int(s), seconds=5.0, fs=FS, singing=singing, chain=chain))
        audio = np.concatenate([u.audio for u in utts])
        labels = np.concatenate([u.labels for u in utts])
        res = render(audio, FS, {"range": 0.0}, decimation=DECIMATION)
        cols = {n: res.telemetry[:, k].astype(np.float64) for k, n in enumerate(res.columns)}
        rows = res.telemetry.shape[0]
        t = (np.arange(rows) + 1) * DECIMATION - 1          # sample index of each row
        t = np.minimum(t, labels.size - 1)
        y = labels[t].astype(int)
        # distance to the nearest label change, in samples
        change = np.flatnonzero(np.diff(labels)) + 0.5
        if change.size:
            pos = np.searchsorted(change, t)
            d = np.minimum(np.abs(t - change[np.clip(pos - 1, 0, change.size - 1)]),
                           np.abs(change[np.clip(pos, 0, change.size - 1)] - t))
        else:
            d = np.full(t.size, np.inf)
        keep = d > GUARD_MS * 1e-3 * FS
        xs.append(classifier_input(cols)[keep])
        ys.append(y[keep])
        tels.append({k: v[keep] for k, v in cols.items()})
    tel = {k: np.concatenate([t[k] for t in tels]) for k in tels[0]}
    return np.concatenate(xs), np.concatenate(ys), tel


def softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def fit(X, y, k, l2=1e-3, weights=None):
    n, d = X.shape
    Y = np.eye(k)[y]
    w = np.ones(n) if weights is None else weights

    def loss(theta):
        W = theta[: k * d].reshape(k, d)
        b = theta[k * d:]
        P = softmax(X @ W.T + b)
        ll = -np.sum(w * np.log(np.sum(P * Y, axis=1) + 1e-12)) / w.sum()
        G = (P - Y) * w[:, None] / w.sum()
        gW = G.T @ X + l2 * W
        gb = G.sum(axis=0)
        return ll + 0.5 * l2 * np.sum(W * W), np.concatenate([gW.ravel(), gb])

    theta0 = np.zeros(k * d + k)
    r = minimize(loss, theta0, jac=True, method="L-BFGS-B", options={"maxiter": 2000})
    W = r.x[: k * d].reshape(k, d)
    b = r.x[k * d:]
    return W, b, r


def metrics(y, pred, k):
    cm = np.zeros((k, k), dtype=int)
    for a, b in zip(y, pred):
        cm[a, b] += 1
    out = {}
    for c in range(k):
        tp = cm[c, c]
        fp = cm[:, c].sum() - tp
        fn = cm[c, :].sum() - tp
        p = tp / max(tp + fp, 1)
        r = tp / max(tp + fn, 1)
        out[c] = (p, r, 2 * p * r / max(p + r, 1e-12))
    return cm, out


def sibilant_scores(y, psib, thr=0.5):
    pred = psib >= thr
    truth = y == C.SIB
    tp = np.sum(pred & truth)
    fp = np.sum(pred & ~truth)
    fn = np.sum(~pred & truth)
    p, r = tp / max(tp + fp, 1), tp / max(tp + fn, 1)
    fpr_class = {C.CLASSES[c]: float(np.mean(pred[y == c])) for c in range(len(C.CLASSES)) if c != C.SIB and np.any(y == c)}
    return p, r, 2 * p * r / max(p + r, 1e-12), fpr_class


def rules_probability(tel):
    """The deterministic rules of SibilanceClassifier::rules(), evaluated on telemetry (for the
    comparison; the C++ implementation is the reference)."""
    def S(x, lo, hi):
        t = np.clip((x - lo) / (hi - lo), 0, 1)
        return t * t * (3 - 2 * t)
    voiced = S(tel["periodicity"], 0.5, 0.8)
    hf_present = S(tel["snr_hf"], 6, 15)
    hf_dom = S(tel["hf_ratio"], -6, 6)
    intense = S(tel["rel_hf"], RULES["intense_lo"], RULES["intense_hi"])
    compact = S(tel["contrast"], RULES["compact_lo"], RULES["compact_hi"])
    sustained = S(tel["run_ms"], 10, 25)
    sharp = S(tel["onset"], 6, 14)
    quiet = S(-tel["rel_hf"], 16, 26)
    low_c = 1 - S(tel["centroid"], 2500, 4000)
    s = np.zeros((tel["periodicity"].size, 6))
    s[:, 0] = hf_present * hf_dom * intense * compact * (0.35 + 0.65 * sustained)
    s[:, 1] = hf_present * hf_dom * (1 - intense * compact) * (0.35 + 0.65 * sustained)
    s[:, 3] = hf_present * sharp * (1 - sustained) * (0.5 + 0.5 * hf_dom)
    s[:, 4] = hf_present * (1 - voiced) * quiet * low_c * (1 - hf_dom * compact)
    s[:, 2] = voiced * (1 - hf_dom) + 0.25 * voiced
    s[:, 5] = 1 - hf_present * (1 - 0.5 * voiced) - 0.5 * voiced
    s = np.maximum(s, 1e-4)
    return s / s.sum(axis=1, keepdims=True)


RULES = {"intense_lo": -20.0, "intense_hi": -11.0, "compact_lo": 14.0, "compact_hi": 24.0}


def calibrate_rules(tel, y):
    """Grid search of the two literature-derived rule thresholds that do not transfer to the
    third-octave measure (sibilance index, level re voice), maximising sibilant F1 on train."""
    best = None
    for clo in np.arange(4.0, 18.1, 1.0):
        for width in (4.0, 6.0, 8.0, 10.0):
            for ilo in np.arange(-36.0, -11.9, 2.0):
                RULES.update(compact_lo=clo, compact_hi=clo + width, intense_lo=ilo, intense_hi=ilo + 8.0)
                p = rules_probability(tel)
                f1 = sibilant_scores(y, p[:, 0])[2]
                if best is None or f1 > best[0]:
                    best = (f1, clo, width, ilo)
    RULES.update(compact_lo=best[1], compact_hi=best[1] + best[2], intense_lo=best[3], intense_hi=best[3] + 8.0)
    return best


def write_header(W, b, mean, scale, provenance):
    k, d = W.shape
    fmt = lambda a: ", ".join(f"{v:.9g}" for v in a)
    rows = ",\n    ".join("{ " + fmt(W[c]) + " }" for c in range(k))
    text = f"""#pragma once
// GENERATED by Research/Python/fit_classifier.py - do not edit by hand.
// {provenance}
// Multinomial logistic regression over the {d} transformed descriptors of classifierInput()
// (feature order: {", ".join(FEATURE_NAMES)}); classes: {", ".join(C.CLASSES)}.

namespace zygote::dsp::model
{{
inline constexpr bool kTrained = true;
inline constexpr int kNumFeatures = {d};
inline constexpr int kNumClasses = {k};
inline constexpr double kMean[kNumFeatures] {{ {fmt(mean)} }};
inline constexpr double kScale[kNumFeatures] {{ {fmt(scale)} }};
inline constexpr double kWeights[kNumClasses][kNumFeatures] {{
    {rows}
}};
inline constexpr double kBias[kNumClasses] {{ {fmt(b)} }};
inline constexpr const char* kProvenance = "{provenance}";
}} // namespace zygote::dsp::model
"""
    (ROOT / "Source" / "Engine" / "ZSCE" / "ClassifierModel.h").write_text(text, encoding="utf-8", newline="\n")


def main():
    n_train, n_test = (48, 24) if QUICK else (192, 72)
    train_seeds = np.arange(1000, 1000 + n_train)
    test_seeds = np.arange(50000, 50000 + n_test)
    Xtr, ytr, teltr = corpus_rows(train_seeds, seed_offset=0)
    Xte, yte, telte = corpus_rows(test_seeds, seed_offset=777)
    k = len(C.CLASSES)
    mean = Xtr.mean(axis=0)
    scale = Xtr.std(axis=0) + 1e-9
    Ztr, Zte = (Xtr - mean) / scale, (Xte - mean) / scale
    counts = np.bincount(ytr, minlength=k).astype(float)
    cw = counts.sum() / (k * np.maximum(counts, 1))
    W, b, res = fit(Ztr, ytr, k, weights=cw[ytr])

    P = softmax(Zte @ W.T + b)
    cm, per = metrics(yte, P.argmax(axis=1), k)
    sib = sibilant_scores(yte, P[:, 0])
    best = calibrate_rules(teltr, ytr)
    Pr = rules_probability(telte)
    cmr, perr = metrics(yte, Pr.argmax(axis=1), k)
    sibr = sibilant_scores(yte, Pr[:, 0])
    # Classic de-esser detector for reference: high band above a level threshold re voice.
    best_classic = None
    for thr in np.arange(-30.0, 6.1, 1.0):
        sc = sibilant_scores(yte, (telte["rel_hf"] >= thr).astype(float))
        if best_classic is None or sc[2] > best_classic[1][2]:
            best_classic = (thr, sc)

    date = datetime.date.today().isoformat()
    provenance = (f"fitted {date} on {Xtr.shape[0]} rows ({n_train} synthetic utterances, seeds 1000-{999 + n_train}); "
                  f"test {Xte.shape[0]} rows (seeds 50000-{49999 + n_test}): sibilant F1 {sib[2]:.3f}")
    write_header(W, b, mean, scale, provenance)

    L = [f"# ZSCE classifier fit ({date})\n",
         f"Corpus sintetico etichettato, analisi del motore di produzione (telemetria a 1 ms), righe a meno di {GUARD_MS:.0f} ms "
         f"da un cambio di etichetta escluse. Train: {Xtr.shape[0]} righe ({n_train} enunciati); test: {Xte.shape[0]} righe "
         f"({n_test} enunciati, semi, parlanti e catene disgiunti). Regressione logistica multinomiale, L2 = 1e-3, pesi di classe "
         f"bilanciati; L-BFGS: {res.message}.\n",
         "## Sibilante contro resto (soglia 0,5)\n",
         "| Rilevatore | Precision | Recall | F1 | Falsi positivi su non-sibilanti | su occlusive | su vocali | su respiri | su silenzio |",
         "|---|---|---|---|---|---|---|---|---|"]
    for name, s in (("ZSCE appreso", sib), ("ZSCE regole (soglie calibrate sul train)", sibr),
                    (f"Classico: banda alta >= {best_classic[0]:.0f} dB re voce", best_classic[1])):
        f = s[3]
        L.append(f"| {name} | {s[0]:.3f} | {s[1]:.3f} | {s[2]:.3f} | {f.get('nonsibilant', 0):.3f} | {f.get('plosive', 0):.3f} | "
                 f"{f.get('vowel', 0):.3f} | {f.get('breath', 0):.3f} | {f.get('silence', 0):.3f} |")
    L.append("")
    L.append(f"Soglie delle regole dopo la calibrazione: indice di sibilanza S(contrast; {RULES['compact_lo']:.0f}, {RULES['compact_hi']:.0f}) dB, "
             f"livello re voce S(rel_hf; {RULES['intense_lo']:.0f}, {RULES['intense_hi']:.0f}) dB (F1 train {best[0]:.3f}).\n")
    for title, cmx, pc in (("ZSCE appreso", cm, per), ("ZSCE regole", cmr, perr)):
        L.append(f"## Matrice di confusione: {title} (righe = verità, colonne = predizione)\n")
        L.append("| | " + " | ".join(C.CLASSES) + " | recall |")
        L.append("|---" * (k + 2) + "|")
        for c in range(k):
            L.append(f"| **{C.CLASSES[c]}** | " + " | ".join(str(v) for v in cmx[c]) + f" | {pc[c][1]:.3f} |")
        L.append("| precision | " + " | ".join(f"{pc[c][0]:.3f}" for c in range(k)) + " | |\n")
    L.append("## Pesi (feature standardizzate)\n")
    L.append("| feature | " + " | ".join(C.CLASSES) + " |")
    L.append("|---" * (k + 1) + "|")
    for i, nme in enumerate(FEATURE_NAMES):
        L.append(f"| {nme} | " + " | ".join(f"{W[c, i]:+.2f}" for c in range(k)) + " |")
    out = ROOT / "Research" / "Reports" / "classifier_fit.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:12]))
    print("rules:", RULES)


if __name__ == "__main__":
    main()
