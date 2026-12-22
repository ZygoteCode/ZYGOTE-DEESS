"""Scores of a sibilant detector on labelled rows (real_rows.py), per phone and per phone instance."""
from __future__ import annotations

import numpy as np

from . import corpus as C
from . import lexicon as LX
from . import ptdb as R

ROWS = LX.ROOT / "Research" / "Generated" / "ptdb_rows"
GUARD_MS = 5.0
UNIT = np.array(LX.UNITS)
GROUPS = [  # (name, units or class)
    ("/s/", {"S"}), ("/z/", {"Z"}), ("/sh zh/", {"SH", "ZH"}), ("/ch jh/", {"CH", "JH"}),
    ("/f th/", {"F", "TH"}), ("/v dh/", {"V", "DH"}), ("/h/", {"HH"}), ("/t/", {"T"}), ("/k/", {"K"}), ("/p/", {"P"}),
    ("/b d g/", {"B", "D", "G"}), ("/tr dr/", {"TR", "DR"}), ("vowels", LX.VOWELS), ("sonorants", LX.SONORANTS),
]


def load(name, speakers):
    """Rows of a set with speaker-unique instance numbers."""
    parts, off = [], 0
    for s in speakers:
        z = np.load(ROWS / f"{name}_{s}.npz")
        d = {k: z[k] for k in z.files}
        d["inst"] = d["inst"] + off
        d["speaker"] = np.full(d["y"].size, R.TRAIN_SPEAKERS.index(s) if s in R.TRAIN_SPEAKERS else 100 + R.TEST_SPEAKERS.index(s))
        off = int(d["inst"].max()) + 1
        parts.append(d)
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


def synthetic(name):
    """Rows of the synthetic corpus (synth_rows.py): X, y, judged mask (3 ms from label changes)."""
    z = np.load(ROWS.parent / "synth_rows" / f"{name}.npz")
    return z["X"], z["y"].astype(int), z["dist_ms"] > 3.0


SING_TEST = ["female7", "female8", "female9", "male9", "male10", "male11"]
SING_TRAIN = [f"female{i}" for i in range(1, 7)] + [f"male{i}" for i in range(1, 9)]


def sung(singers):
    """Sung vowels (singing_rows.py): X, "sings" mask (high band 20 dB above its floor), minutes."""
    z = [np.load(ROWS.parent / "vocalset_rows" / f"{s}.npz") for s in singers]
    X = np.concatenate([a["X"] for a in z])
    return X, X[:, 13] >= 20.0, sum(float(a["seconds"]) for a in z) / 60.0


def music(songs):
    """Drum and instrument stems of real songs (music_rows.py): X, y. Nothing in them is a sibilant."""
    z = [np.load(ROWS.parent / "music_rows" / f"{s}.npz") for s in songs]
    return np.concatenate([a["X"] for a in z]), np.concatenate([a["y"] for a in z]).astype(int)


def music_songs():
    return sorted(p.stem for p in (ROWS.parent / "music_rows").glob("*.npz"))


def false_events(p, thr=0.5, min_ms=20.0):
    """Runs of p >= thr lasting at least min_ms."""
    e = np.flatnonzero(np.diff(np.concatenate([[0], (p >= thr).astype(int), [0]])))
    return int(np.sum((e[1::2] - e[::2]) * 4.0 >= min_ms))


def judged(d, guard=GUARD_MS):
    return (d["y"] != R.IGNORE) & (d["dist_ms"] > guard)


def binary(y, p, thr=0.5):
    """Precision, recall, F1 of "sibilant" against the other classes."""
    t, q = y == C.SIB, p >= thr
    tp, fp, fn = np.sum(t & q), np.sum(~t & q), np.sum(t & ~q)
    pr, rc = tp / max(tp + fp, 1), tp / max(tp + fn, 1)
    return pr, rc, 2 * pr * rc / max(pr + rc, 1e-12)


def average_precision(y, p):
    order = np.argsort(-p, kind="stable")
    t = (y == C.SIB)[order]
    c = np.cumsum(t)
    return float(np.sum(t * c / np.arange(1, t.size + 1)) / max(c[-1], 1))


def runs(d, p, thr=0.5):
    """Per phone instance: rows, longest run of p >= thr (ms), share of rows above thr."""
    inst = d["inst"]
    first = np.flatnonzero(np.concatenate([[True], np.diff(inst) != 0]))
    last = np.append(first[1:], inst.size)
    on = p >= thr
    share = np.add.reduceat(on.astype(float), first) / (last - first)
    # longest run inside each instance
    group = np.cumsum(np.concatenate([[True], (np.diff(on.astype(int)) != 0) | (np.diff(inst) != 0)])) - 1
    size = np.bincount(group, weights=on)
    longest = np.zeros(first.size)
    which = np.searchsorted(first, np.flatnonzero(np.concatenate([[True], np.diff(group) != 0])), side="right") - 1
    np.maximum.at(longest, which, size)
    return first, 4.0 * longest, share


def table(d, probs: dict, thr=0.5):
    """Markdown rows: frame share above thr and share of instances with a run >= 20 ms, per phone group."""
    L = ["| Phone | Instances | " + " | ".join(f"{n}: frames | {n}: events" for n in probs) + " |",
         "|---|---|" + "---|---|" * len(probs)]
    ok = judged(d)
    unit = UNIT[d["unit"]]
    res = {n: runs(d, p, thr) for n, p in probs.items()}
    for name, units in GROUPS:
        m = np.isin(unit, list(units))
        if name != "/tr dr/":
            m_f = m & ok
        else:
            m_f = m & (d["dist_ms"] > GUARD_MS)
        first = next(iter(res.values()))[0]
        mi = m[first]
        cells = []
        for n, p in probs.items():
            cells.append(f"{100 * np.mean(p[m_f] >= thr):.1f} % | {100 * np.mean(res[n][1][mi] >= 20):.1f} %")
        L.append(f"| {name} | {mi.sum()} | " + " | ".join(cells) + " |")
    for name, c in (("pause: silence", C.SILENCE), ("pause: clicks", C.PLOSIVE), ("pause: breaths", C.BREATH)):
        m = ok & (d["y"] == c) & (unit == "SIL")
        L.append(f"| {name} | – | " + " | ".join(f"{100 * np.mean(p[m] >= thr):.1f} % | –" for p in probs.values()) + " |")
    return L
