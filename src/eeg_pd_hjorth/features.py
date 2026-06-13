from __future__ import annotations

from collections.abc import Iterable

import numpy as np
from scipy.signal import cheby2, sosfiltfilt


def cheby2_bandpass_filter(
    data: np.ndarray,
    lowcut: float,
    highcut: float,
    fs: int,
    *,
    rs: float = 40,
    order: int = 4,
) -> np.ndarray:
    """Apply the zero-phase Chebyshev type-II bandpass used in the paper.

    The filter is evaluated as second-order sections for numeric stability.
    This preserves the Cheby2/order/stopband specification while avoiding the
    direct-form overflow observed in the 0-2 Hz feature bank.
    """

    nyquist = 0.5 * fs
    low = max(0.01, lowcut) / nyquist
    high = min(nyquist - 0.1, highcut) / nyquist
    if not 0 < low < high < 1:
        raise ValueError(f"Invalid bandpass range: {lowcut}-{highcut}Hz for fs={fs}")
    sos = cheby2(order, rs, [low, high], btype="band", output="sos")
    return sosfiltfilt(sos, data, axis=-1)


def compute_hjorth_params(
    segment: np.ndarray,
    *,
    fs: int = 500,
    derivative_scale_by_fs: bool = False,
    eps: float = 1e-12,
) -> np.ndarray:
    """Return Activity, Mobility, Complexity for each channel.

    Lee et al.'s equations use numerical derivatives but do not specify whether
    discrete differences are scaled by sampling rate. Keep the choice explicit:
    `False` matches plain sample-to-sample differences, while `True` preserves
    the previous notebooks' physical-rate convention.
    """

    seg = np.nan_to_num(np.asarray(segment, dtype=np.float64))
    seg = np.clip(seg, -1e6, 1e6)

    activity = np.var(seg, axis=-1)
    d1 = np.diff(seg, axis=-1)
    if derivative_scale_by_fs:
        d1 = d1 * fs
    var_d1 = np.var(d1, axis=-1)
    mobility = np.sqrt(var_d1 / (activity + eps))

    d2 = np.diff(d1, axis=-1)
    if derivative_scale_by_fs:
        d2 = d2 * fs
    var_d2 = np.var(d2, axis=-1)
    mobility_d1 = np.sqrt(var_d2 / (var_d1 + eps))
    complexity = mobility_d1 / (mobility + eps)

    out = np.stack([activity, mobility, complexity], axis=-1)
    return np.nan_to_num(out, nan=0.0, posinf=0.0, neginf=0.0)


def segment_and_extract(
    data_list: Iterable[np.ndarray],
    *,
    fs: int,
    window_seconds: int,
    step_seconds: int,
    derivative_scale_by_fs: bool = False,
) -> list[np.ndarray]:
    """Extract flattened Hjorth features for every subject and segment."""

    window_size = int(window_seconds * fs)
    step_size = int(step_seconds * fs)
    if window_size <= 0 or step_size <= 0:
        raise ValueError("Window and step sizes must be positive")

    all_subject_features: list[np.ndarray] = []
    for subject in data_list:
        subject = np.asarray(subject)
        subject_features = []
        for start in range(0, subject.shape[1] - window_size + 1, step_size):
            segment = subject[:, start : start + window_size]
            params = compute_hjorth_params(
                segment,
                fs=fs,
                derivative_scale_by_fs=derivative_scale_by_fs,
            )
            subject_features.append(params.reshape(-1))
        all_subject_features.append(np.asarray(subject_features, dtype=np.float32))
    return all_subject_features


def filter_bank_features(
    data_list: Iterable[np.ndarray],
    *,
    fs: int,
    bands: Iterable[tuple[int, int]],
    window_seconds: int,
    step_seconds: int,
    derivative_scale_by_fs: bool = False,
) -> dict[str, list[np.ndarray]]:
    """Filter each band and extract segment-level Hjorth features."""

    data_list = list(data_list)
    features: dict[str, list[np.ndarray]] = {}
    for low, high in bands:
        band_key = f"{low}-{high}Hz"
        filtered = [cheby2_bandpass_filter(x, low, high, fs) for x in data_list]
        features[band_key] = segment_and_extract(
            filtered,
            fs=fs,
            window_seconds=window_seconds,
            step_seconds=step_seconds,
            derivative_scale_by_fs=derivative_scale_by_fs,
        )
    return features
