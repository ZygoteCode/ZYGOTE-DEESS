"""Python replica of the classifier input transform (Source/Engine/ZSCE/SibilanceClassifier.h,
classifierInput()). Any change there must be mirrored here: training uses the C++ telemetry, so the
descriptors themselves are always the engine's own.

16 instantaneous descriptors, then the 8 ms and 30 ms averages of six of them (AVERAGED), which the
engine computes itself at the control rate (columns <name>_8 and <name>_30 of the telemetry)."""
from __future__ import annotations

import re
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np

INSTANT = ["hf_ratio", "centroid_khz", "spread_khz", "skewness", "asinh_kurtosis", "flatness", "peak_khz",
           "contrast", "s_ratio", "log_zcr", "periodicity", "onset", "rel_hf", "snr_hf", "run_100ms", "pre_run"]
AVERAGED = ["hf_ratio", "contrast", "periodicity", "rel_hf", "flatness", "log_zcr"]
FEATURE_NAMES = INSTANT + [f"{n}_8" for n in AVERAGED] + [f"{n}_30" for n in AVERAGED]


def classifier_input(tel_cols: dict) -> np.ndarray:
    c = tel_cols
    x = [
        np.clip(c["hf_ratio"], -60, 40),
        c["centroid"] * 1e-3,
        c["spread"] * 1e-3,
        np.clip(c["skewness"], -6, 6),
        np.arcsinh(np.clip(c["kurtosis"], -10, 200)),
        c["flatness"],
        c["peak_hz"] * 1e-3,
        np.clip(c["contrast"], -10, 80),
        np.clip(c["s_ratio"], -40, 40),
        np.log10(1.0 + np.maximum(c["zcr"], 0.0)),
        c["periodicity"],
        np.clip(c["onset"], 0, 30),
        np.clip(c["rel_hf"], -60, 20),
        np.clip(c["snr_hf"], 0, 60),
        np.minimum(c["run_ms"], 200.0) * 0.01,
        np.clip(c["pre_run"], -60, 20),
    ]
    return np.stack(x + [c[f"{n}_{ms}"] for ms in (8, 30) for n in AVERAGED], axis=1)


@lru_cache(maxsize=1)
def _v010():
    root = Path(__file__).resolve().parents[3]
    text = subprocess.run(["git", "-C", str(root), "show", "v0.1.0:Source/Engine/ZSCE/ClassifierModel.h"],
                          capture_output=True, text=True, check=True).stdout
    block = lambda name: np.array([float(v) for v in re.findall(r"[-+0-9.]+(?:e[-+]?\d+)?", re.search(
        name + r"\[[^=]*?\]\s*\{(.*?)\};", text, re.S).group(1))])
    return block("kMean"), block("kScale"), block("kWeights").reshape(6, 16), block("kBias")


def probability_v010(X) -> np.ndarray:
    """Class probabilities of the classifier released in v0.1.0 (linear, synthetic material only),
    from its coefficients in the git history: the baseline of every comparison."""
    mean, scale, W, b = _v010()
    z = (X[:, :16] - mean) / scale @ W.T + b
    z -= z.max(axis=1, keepdims=True)
    p = np.exp(z)
    return p / p.sum(axis=1, keepdims=True)
