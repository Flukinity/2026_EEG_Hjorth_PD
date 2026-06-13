from __future__ import annotations

import numpy as np

from eeg_pd_hjorth.features import cheby2_bandpass_filter


def test_low_frequency_feature_filter_is_finite_and_float32_safe() -> None:
    rng = np.random.default_rng(42)
    signal = rng.normal(loc=0.0, scale=100.0, size=(8, 30_000))

    filtered = cheby2_bandpass_filter(signal, 0, 2, fs=500)

    assert np.isfinite(filtered).all()
    assert float(np.max(np.abs(filtered))) < np.finfo(np.float32).max
