"""Python replica of the classifier input transform (Source/Engine/ZSCE/SibilanceClassifier.h,
classifierInput()). Any change there must be mirrored here (the fit uses the C++ telemetry,
so a mismatch would only affect the rules comparison in fit_classifier.py)."""
from __future__ import annotations

import numpy as np

FEATURE_NAMES = ["hf_ratio", "centroid_khz", "spread_khz", "skewness", "asinh_kurtosis", "flatness", "peak_khz",
                 "contrast", "s_ratio", "log_zcr", "periodicity", "onset", "rel_hf", "snr_hf", "run_100ms", "pre_run"]


def classifier_input(tel_cols: dict) -> np.ndarray:
    c = tel_cols
    x = np.stack([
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
    ], axis=1)
    return x
