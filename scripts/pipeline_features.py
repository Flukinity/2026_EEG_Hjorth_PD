from __future__ import annotations

import numpy as np


def filter_by_channels(data_list: list[np.ndarray], channel_indices: list[int], n_bands: int, n_channels: int) -> list[np.ndarray]:
    filtered = []
    for subject in data_list:
        reshaped = subject.reshape(subject.shape[0], n_bands, n_channels, 3)
        subset = reshaped[:, :, channel_indices, :]
        filtered.append(subset.reshape(subject.shape[0], -1))
    return filtered


def filter_feature_subset(
    data_list: list[np.ndarray],
    *,
    channel_indices: list[int],
    band_indices: list[int],
    n_bands: int,
    n_channels: int,
) -> list[np.ndarray]:
    filtered = []
    for subject in data_list:
        reshaped = subject.reshape(subject.shape[0], n_bands, n_channels, 3)
        subset = reshaped[:, band_indices, :, :]
        subset = subset[:, :, channel_indices, :]
        filtered.append(subset.reshape(subject.shape[0], -1))
    return filtered


def make_subject_table(subject_features: list[np.ndarray]) -> np.ndarray:
    return np.nan_to_num(np.vstack([np.nanmean(subject, axis=0) for subject in subject_features]))
