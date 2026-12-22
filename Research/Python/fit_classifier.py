"""Fits the ZSCE classifier and writes Source/Engine/ZSCE/ClassifierModel.h.

Model: P = softmax(W x + V tanh(U x + a) + b) over 28 standardised inputs (zd/features.py): a linear
classifier plus 16 small non-linear units. Three kinds of material, all through the production
analysis (zygote_render telemetry), weighted as SHARES:

  real speech       PTDB-TUG, 14 speakers, automatic phone labels (align_ptdb.py, real_rows.py)
  synthetic voices  zd/corpus.py, exact labels, 192 utterances (synth_rows.py)
  sung vowels       VocalSet, 14 singers: nothing in them is a sibilant (singing_rows.py)
  (music            full mixes of MUSDB18 training songs labelled with their stems, music_rows.py:
                    development only, see SHARES)

Tests never seen in training: 6 other speakers reading other sentences (as recorded and through
random recording chains), 72 other synthetic utterances, 6 other singers.

    .venv\\Scripts\\python.exe Research\\Python\\fit_classifier.py          fit, header, report
    .venv\\Scripts\\python.exe Research\\Python\\fit_classifier.py --report  only the report, from the saved model
    .venv\\Scripts\\python.exe Research\\Python\\fit_classifier.py --dev [--hidden n] [--no-warp]
        model choice: trains without pairs 5 and 8 and scores on them; writes nothing
    .venv\\Scripts\\python.exe Research\\Python\\fit_classifier.py --engine
        after the build: the C++ classifier must give the same probabilities as this script

Report: Research/Reports/classifier_fit.md
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")

import argparse  # noqa: E402
import datetime  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402
from scipy.signal import resample_poly  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from real_rows import DEV_SPEAKERS  # noqa: E402
from zd import corpus as C, ptdb as R, scoring as S  # noqa: E402
from zd.features import FEATURE_NAMES, classifier_input, probability_v010  # noqa: E402
from zd.render import ROOT  # noqa: E402

K = len(C.CLASSES)
HIDDEN = 16
L2 = 1e-4
SHARES = {"real speech": 0.55, "synthetic": 0.30, "sung vowels": 0.15}
# The music rows (full mixes labelled with their stems) are kept for development only: with a 6 %
# share they found 72 % of the sung sibilants in held-out mixes instead of 41 %, but called 1.35 % of
# cymbals and instruments a sibilant instead of 0.32 %, and /t/ and sung vowels got worse
# (quality_gate.py): not accepted. fit_classifier.py --dev --music to try again.
MUSIC_SHARE = 0.06
STEP = 3                    # one row in three: 12 ms, neighbouring rows are almost equal
MODEL = ROOT / "Research" / "Generated" / "classifier_model.npz"


def softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


class Net:
    def __init__(self, mean, scale, U, a, V, W, b):
        self.mean, self.scale, self.U, self.a, self.V, self.W, self.b = mean, scale, U, a, V, W, b

    def __call__(self, X):
        z = ((X - self.mean) / self.scale).astype(np.float32)
        return softmax(z @ self.W.T + np.tanh(z @ self.U.T + self.a) @ self.V.T + self.b)


def fit(X, y, w, hidden=HIDDEN, l2=L2, seed=0, maxiter=220):
    """Weighted cross-entropy + L2, full batch L-BFGS."""
    mean, scale = X.mean(0), X.std(0) + 1e-9
    Z = ((X - mean) / scale).astype(np.float32)
    w = (w / w.sum()).astype(np.float32)
    n, d = Z.shape
    rows = np.arange(n)
    shapes = [(hidden, d), (hidden,), (K, hidden), (K, d), (K,)]
    cut = np.cumsum([0] + [int(np.prod(s)) for s in shapes])
    unpack = lambda t: [t[i:j].reshape(s).astype(np.float32) for i, j, s in zip(cut[:-1], cut[1:], shapes)]

    def loss(t):
        U, a, V, W, b = unpack(t)
        H = np.tanh(Z @ U.T + a)
        G = softmax(Z @ W.T + H @ V.T + b)
        ll = -float(np.sum(w * np.log(G[rows, y] + 1e-12)))
        G[rows, y] -= 1.0
        G *= w[:, None]
        B = (G @ V) * (1.0 - H * H)
        g = [B.T @ Z + l2 * U, B.sum(0), G.T @ H + l2 * V, G.T @ Z + l2 * W, G.sum(0)]
        return ll + 0.5 * l2 * float((U ** 2).sum() + (V ** 2).sum() + (W ** 2).sum()), np.concatenate([q.ravel() for q in g]).astype(np.float64)

    rng = np.random.default_rng(seed)
    t0 = np.zeros(cut[-1])
    t0[: cut[1]] = rng.normal(0.0, 0.3, cut[1])
    t0[cut[2]: cut[3]] = rng.normal(0.0, 0.1, cut[3] - cut[2])
    r = minimize(loss, t0, jac=True, method="L-BFGS-B", options={"maxiter": maxiter})
    return Net(mean, scale, *unpack(r.x)), r


def class_weights(y):
    """Between the natural mix (sibilants are 9 % of speech) and equal classes: square root."""
    c = np.bincount(y, minlength=K).astype(float)
    return np.sqrt(c.sum() / (K * np.maximum(c, 1.0)))[y]


def training_set(speakers, singers, warp=True, songs=None):
    d = S.load("train", speakers)
    ok = S.judged(d) & (warp | (d["speed"] == 1.0))
    parts = {"real speech": (d["X"][ok][::STEP], d["y"][ok][::STEP].astype(int))}
    X, y, ok = S.synthetic("train")
    parts["synthetic"] = (X[ok][::STEP], y[ok][::STEP])
    X, sings, _ = S.sung(singers)
    X = X[sings][::STEP]
    parts["sung vowels"] = (X, np.full(X.shape[0], C.VOWEL))
    if SHARES.get("music", 0.0) > 0.0:
        X, y = S.music(songs if songs is not None else S.music_songs())
        parts["music"] = (X[::STEP], y[::STEP])
    w = []
    for name, (_, y) in parts.items():
        v = class_weights(y) if name not in ("sung vowels",) else np.ones(y.size)
        w.append(SHARES[name] * v / v.sum())
    return np.concatenate([p[0] for p in parts.values()]), np.concatenate([p[1] for p in parts.values()]), np.concatenate(w), \
        {n: p[1].size for n, p in parts.items()}


def rules_probability(X):
    """SibilanceClassifier::rules() (the C++ code is the reference) on the inputs."""
    f = {n: X[:, i] for i, n in enumerate(FEATURE_NAMES)}

    def s(x, lo, hi):
        t = np.clip((x - lo) / (hi - lo), 0, 1)
        return t * t * (3 - 2 * t)
    voiced, present, dom = s(f["periodicity"], 0.5, 0.8), s(f["snr_hf"], 6, 15), s(f["hf_ratio"], -6, 6)
    strong = s(f["rel_hf"], -28, -20) * s(f["contrast"], 14, 20)
    long, sharp = s(100 * f["run_100ms"], 10, 25), s(f["onset"], 6, 14)
    q = np.stack([present * dom * strong * (0.35 + 0.65 * long), present * dom * (1 - strong) * (0.35 + 0.65 * long),
                  voiced * (1 - dom) + 0.25 * voiced, present * sharp * (1 - long) * (0.5 + 0.5 * dom),
                  present * (1 - voiced) * s(-f["rel_hf"], 16, 26) * (1 - s(f["centroid_khz"], 2.5, 4.0)) * (1 - dom * s(f["contrast"], 14, 20)),
                  1 - present * (1 - 0.5 * voiced) - 0.5 * voiced], 1)
    q = np.maximum(q, 1e-4)
    return q / q.sum(axis=1, keepdims=True)


def write_header(net, provenance):
    fmt = lambda a: ", ".join(f"{v:.9g}" for v in np.ravel(a))
    mat = lambda M: ",\n    ".join("{ " + fmt(r) + " }" for r in M)
    h, d = net.U.shape
    (ROOT / "Source" / "Engine" / "ZSCE" / "ClassifierModel.h").write_text(f"""#pragma once
// GENERATED by Research/Python/fit_classifier.py - do not edit by hand.
// {provenance}
// P(class) = softmax (W z + V tanh (U z + a) + b), z = standardised classifierInput()
// (order: {", ".join(FEATURE_NAMES)}); classes: {", ".join(C.CLASSES)}.

namespace zygote::dsp::model
{{
inline constexpr bool kTrained = true;
inline constexpr int kNumFeatures = {d};
inline constexpr int kNumHidden = {h};
inline constexpr int kNumClasses = {K};
inline constexpr double kMean[kNumFeatures] {{ {fmt(net.mean)} }};
inline constexpr double kScale[kNumFeatures] {{ {fmt(net.scale)} }};
inline constexpr double kHiddenWeights[kNumHidden][kNumFeatures] {{ // U
    {mat(net.U)}
}};
inline constexpr double kHiddenBias[kNumHidden] {{ {fmt(net.a)} }}; // a
inline constexpr double kOutputWeights[kNumClasses][kNumHidden] {{ // V
    {mat(net.V)}
}};
inline constexpr double kWeights[kNumClasses][kNumFeatures] {{ // W
    {mat(net.W)}
}};
inline constexpr double kBias[kNumClasses] {{ {fmt(net.b)} }}; // b
inline constexpr const char* kProvenance = "{provenance}";
}} // namespace zygote::dsp::model
""", encoding="utf-8", newline="\n")


def write_golden(net):
    """Random descriptors (no dataset content) and the probabilities this script computes for them:
    Tests/Unit/ClassifierGolden.h, checked against the C++ classifier by the unit tests."""
    rng = np.random.default_rng(2024)
    lo_hi = {"hf_ratio": (-70, 45), "centroid": (1000, 11000), "spread": (300, 3500), "skewness": (-3, 8), "kurtosis": (-1.5, 60),
             "flatness": (0, 1), "peak_hz": (1800, 12000), "contrast": (-15, 40), "s_ratio": (-45, 45), "zcr": (0, 16000),
             "periodicity": (0, 1), "onset": (0, 35), "rel_hf": (-65, 15), "snr_hf": (0, 70), "run_ms": (0, 260), "pre_run": (-65, 10)}
    n = 12
    cols = {k: np.round(rng.uniform(*v, n), 3) for k, v in lo_hi.items()}
    for ms in (8, 30):
        for k, v in (("hf_ratio", (-60, 40)), ("contrast", (-10, 40)), ("periodicity", (0, 1)), ("rel_hf", (-60, 15)), ("flatness", (0, 1)), ("log_zcr", (0, 4.2))):
            cols[f"{k}_{ms}"] = np.round(rng.uniform(*v, n), 3)
    P = net(classifier_input(cols))
    names = list(cols)
    rows = ",\n".join("    { { " + ", ".join(f"{cols[k][i]:.10g}" for k in names) + " },\n      { " + ", ".join(f"{v:.8f}" for v in P[i]) + " } }"
                      for i in range(n))
    (ROOT / "Tests" / "Unit" / "ClassifierGolden.h").write_text(f"""#pragma once
// GENERATED by Research/Python/fit_classifier.py - do not edit by hand.
// Random descriptors and the class probabilities the offline fit computes for them.
// Descriptor order: {", ".join(names)}.

namespace zygote::test
{{
struct ClassifierGolden
{{
    double raw[{len(names)}];
    double probability[{K}];
}};

inline constexpr ClassifierGolden kClassifierGolden[] {{
{rows}
}};
}} // namespace zygote::test
""", encoding="utf-8", newline="\n")


def saved_model():
    z = np.load(MODEL)
    return Net(*(z[k] for k in ("mean", "scale", "U", "a", "V", "W", "b")))


def development(a):
    t = time.time()
    speakers = [s for s in R.TRAIN_SPEAKERS if s not in DEV_SPEAKERS]
    singers, held = S.SING_TRAIN[:-3], S.SING_TRAIN[-3:]
    songs = S.music_songs()
    if a.music:
        SHARES["music"] = MUSIC_SHARE
    X, y, w, _ = training_set(speakers, singers, not a.no_warp, songs[:-15])
    Xm, ym = S.music(songs[-15:])
    net, _ = fit(X, y, w, a.hidden, seed=a.seed, maxiter=a.iterations)
    d = S.load("dev", DEV_SPEAKERS)
    ok = S.judged(d)
    p = net(d["X"])[:, 0]
    old = probability_v010(d["X"])[:, 0]
    u = S.UNIT[d["unit"]]
    share = lambda q, units: 100 * np.mean(q[ok & np.isin(u, units)] >= 0.5)
    Xs, _, minutes = S.sung(held)
    for name, q, s, m in (("v0.1.0", old, probability_v010(Xs)[:, 0], probability_v010(Xm)[:, 0]),
                          (f"hidden {a.hidden} warp {not a.no_warp} music {a.music} seed {a.seed}", p, net(Xs)[:, 0], net(Xm)[:, 0])):
        pr, rc, f1 = S.binary(d["y"][ok], q[ok])
        print(f"{name:42s} P {pr:.3f} R {rc:.3f} F1 {f1:.3f} AP {S.average_precision(d['y'][ok], q[ok]):.4f} | T {share(q, ['T']):.1f} % "
              f"SH/CH {share(q, ['SH', 'ZH', 'CH', 'JH']):.0f} % F/TH {share(q, ['F', 'TH']):.1f} % | sung events/min {S.false_events(s) / minutes:.2f} | "
              f"mixes held out: sung S found {100 * np.mean(m[ym == C.SIB] >= 0.5):.1f} %, rest called S {100 * np.mean(m[ym != C.SIB] >= 0.5):.2f} %")
    print(f"{X.shape[0]} rows, {time.time() - t:.0f} s")


def engine_check():
    """The built engine against the saved model on one test stream."""
    from real_rows import stream_rows
    net = saved_model()
    r = stream_rows((R.TEST_SPEAKERS[0], R.pick_sentences(R.TEST_SPEAKERS[0], 10), 0, False, 1.0))
    e = np.max(np.abs(net(r["X"]) - r["engine"]))
    print(f"largest difference between C++ and Python probabilities: {e:.2e} ({r['y'].size} rows)")
    return 0 if e < 1e-3 else 1


def rate_job(args):
    """Labels and engine-independent inputs of one test stream resampled to another rate."""
    from real_rows import classifier_input as inputs, render
    spk, fs = args
    st = R.stream(spk, R.pick_sentences(spk, 10))
    x = st.audio if fs == st.fs else resample_poly(st.audio, int(fs / 300), int(st.fs / 300))
    dec = int(round(0.004 * fs))
    res = render(x, fs, {"range": 0.0}, decimation=dec)
    cols = {n: res.telemetry[:, k].astype(np.float64) for k, n in enumerate(res.columns)}
    t = np.minimum(((np.arange(res.telemetry.shape[0]) + 1) * dec - 1) * st.fs / fs, st.labels.size - 1).astype(int)
    ok = (st.labels[t] != R.IGNORE) & (R.boundary_distance(st.labels, t) > 0.005 * st.fs)
    return fs, inputs(cols)[ok].astype(np.float32), st.labels[t][ok].astype(int)


def rates(net):
    """The model is fitted at 48 kHz: does it hold at the other sample rates?"""
    with ProcessPoolExecutor(5) as pool:
        res = list(pool.map(rate_job, [(s, fs) for fs in (44100.0, 48000.0, 96000.0, 192000.0) for s in R.TEST_SPEAKERS]))
    out = []
    for fs in (44100.0, 48000.0, 96000.0, 192000.0):
        X, y = (np.concatenate([r[i] for r in res if r[0] == fs]) for i in (1, 2))
        out.append((fs, *S.binary(y, net(X)[:, 0])))
    return out


def score_line(name, y, p, extra=""):
    pr, rc, f1 = S.binary(y, p)
    fpr = lambda c: f"{100 * np.mean(p[y == c] >= 0.5):.1f} %" if np.any(y == c) else "–"
    return f"| {name} | {pr:.3f} | {rc:.3f} | {f1:.3f} | {S.average_precision(y, p):.3f} | {fpr(C.NONSIB)} | {fpr(C.PLOSIVE)} | {fpr(C.VOWEL)} | {fpr(C.BREATH)} |{extra}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--engine", action="store_true")
    ap.add_argument("--report", action="store_true", help="only rewrite the report, from the saved model")
    ap.add_argument("--golden", action="store_true", help="only rewrite the unit-test reference from the saved model")
    ap.add_argument("--no-warp", action="store_true")
    ap.add_argument("--music", action="store_true", help="development: with the music rows")
    ap.add_argument("--hidden", type=int, default=HIDDEN)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--iterations", type=int, default=220)
    a = ap.parse_args()
    if a.engine:
        sys.exit(engine_check())
    if a.golden:
        return write_golden(saved_model())
    if a.dev:
        return development(a)

    if a.report:
        net = saved_model()
        z = np.load(MODEL)
        sizes, iterations, date = dict(zip(SHARES, (int(v) for v in z["sizes"]))), int(z["iterations"]), str(z["date"])
    else:
        X, y, w, sizes = training_set(R.TRAIN_SPEAKERS, S.SING_TRAIN)
        net, res = fit(X, y, w, a.hidden, seed=a.seed, maxiter=a.iterations)
        iterations, date = res.nit, datetime.date.today().isoformat()
        np.savez(MODEL, mean=net.mean, scale=net.scale, U=net.U, a=net.a, V=net.V, W=net.W, b=net.b,
                 sizes=[sizes[n] for n in SHARES], iterations=iterations, date=date)
    sets = {}
    for name, title in (("test", "Voci reali come registrate"), ("testfx", "Voci reali attraverso catene di ripresa casuali")):
        d = S.load(name, R.TEST_SPEAKERS)
        ok = S.judged(d)
        sets[title] = (d["X"][ok], d["y"][ok].astype(int))
    Xs, ys, ok = S.synthetic("test")
    sets["Voci sintetiche"] = (Xs[ok], ys[ok])
    head = "| Rilevatore | Precision | Recall | F1 | AP | Falsi positivi su /f v th dh h/ | su rilasci e schiocchi | su suoni sonori | su respiri |"
    L = [f"# ZSCE classifier fit ({date})\n",
         f"Modello: softmax di una parte lineare più {net.U.shape[0]} unità tanh, {net.U.shape[1]} ingressi, "
         f"{sum(v.size for v in (net.U, net.a, net.V, net.W, net.b))} coefficienti; "
         f"L2 = {L2:g}, pesi di classe alla radice quadrata, L-BFGS ({iterations} iterazioni).\n",
         "Addestramento: " + "; ".join(f"{n} {sizes[n]} righe, peso {100 * SHARES[n]:.0f} %" for n in sizes) + ". Voci reali: PTDB-TUG, 14 "
         "parlanti, etichette di fono automatiche ([controllo](alignment_check.md)). Prove: 6 parlanti e frasi mai visti "
         f"({', '.join(R.TEST_SPEAKERS)}, scelti prima di guardare i risultati), 72 enunciati sintetici con altri semi, 6 altri cantanti. "
         "Righe ogni 4 ms, a più di 5 ms (3 ms per il sintetico) da un cambio di etichetta. Soglia 0,5.\n"]
    f1 = {}
    for title, (Xt, yt) in sets.items():
        L += [f"## {title}: sibilante contro il resto\n", head, "|---|---|---|---|---|---|---|---|---|"]
        p = net(Xt)[:, 0]
        f1[title] = S.binary(yt, p)[2]
        level = Xt[:, FEATURE_NAMES.index("rel_hf")]
        thr = max(np.arange(-30.0, 6.1, 1.0), key=lambda t: S.binary(yt, (level >= t).astype(float))[2])
        L += [score_line("**ZSCE v0.4.0**", yt, p), score_line("ZSCE v0.1.0 (solo sintetico)", yt, probability_v010(Xt)[:, 0]),
              score_line("ZSCE regole", yt, rules_probability(Xt)[:, 0]),
              score_line(f"Classico: banda alta ≥ {thr:.0f} dB re voce (soglia migliore su questa prova)", yt, (level >= thr).astype(float)), ""]
    d = S.load("test", R.TEST_SPEAKERS)
    probs = {"v0.1.0": probability_v010(d["X"])[:, 0], "v0.4.0": net(d["X"])[:, 0]}
    L += ["## Per fono, voci reali come registrate\n", "*frames*: istanti chiamati sibilante; *events*: segmenti con almeno 20 ms di fila.\n"] + S.table(d, probs)
    L += ["", "## Per parlante di prova (F1)\n", "| Parlante | v0.1.0 | v0.4.0 |", "|---|---|---|"]
    ok = S.judged(d)
    for i, spk in enumerate(R.TEST_SPEAKERS):
        m = ok & (d["speaker"] == 100 + i)
        L.append(f"| {spk} | " + " | ".join(f"{S.binary(d['y'][m], p[m])[2]:.3f}" for p in probs.values()) + " |")
    Xs, _, minutes = S.sung(S.SING_TEST)
    q0, q1 = probability_v010(Xs)[:, 0], net(Xs)[:, 0]
    L += ["", "## Canto reale di sole vocali (VocalSet, 6 cantanti di prova)\n",
          f"{minutes:.1f} minuti di scale, arpeggi e note tenute: ogni sibilante è un falso allarme.\n",
          "| Rilevatore | Tempo chiamato sibilante | Eventi ≥ 20 ms al minuto |", "|---|---|---|",
          f"| ZSCE v0.1.0 | {100 * np.mean(q0 >= 0.5):.2f} % | {S.false_events(q0) / minutes:.2f} |",
          f"| **ZSCE v0.4.0** | {100 * np.mean(q1 >= 0.5):.2f} % | {S.false_events(q1) / minutes:.2f} |", ""]
    L += ["## Frequenza di campionamento (una sequenza per parlante di prova, ricampionata)\n", "| Frequenza | Precision | Recall | F1 |", "|---|---|---|---|"]
    L += [f"| {fs / 1000:g} kHz | {pr:.3f} | {rc:.3f} | {f:.3f} |" for fs, pr, rc, f in rates(net)] + [""]
    cm = np.zeros((K, K), int)
    Xt, yt = sets["Voci reali come registrate"]
    np.add.at(cm, (yt, net(Xt).argmax(1)), 1)
    L += ["## Matrice di confusione, voci reali come registrate (righe = etichetta, colonne = v0.4.0)\n",
          "| | " + " | ".join(C.CLASSES) + " | recall |", "|---" * (K + 2) + "|"]
    L += [f"| **{C.CLASSES[c]}** | " + " | ".join(str(v) for v in cm[c]) + f" | {cm[c, c] / max(cm[c].sum(), 1):.3f} |" for c in range(K)]
    names = list(sets)
    provenance = (f"fitted {date} on {sizes['real speech']} rows of real speech (PTDB-TUG, 14 speakers), {sizes['synthetic']} synthetic, "
                  f"{sizes['sung vowels']} of sung vowels (VocalSet, 14 singers); held-out sibilant F1: real speech {f1[names[0]]:.3f}, "
                  f"synthetic {f1[names[2]]:.3f}")
    if not a.report:
        write_header(net, provenance)
        write_golden(net)
    (ROOT / "Research" / "Reports" / "classifier_fit.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
