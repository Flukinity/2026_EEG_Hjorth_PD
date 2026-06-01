from __future__ import annotations

import copy

import numpy as np

from pipeline_io import infer_layout


def drop_channels_from_feature_db(base_db: dict, drop_indices: list[int]) -> dict:
    if not drop_indices:
        return copy.deepcopy(base_db)

    first_config = next(key for key in base_db if key != "common_channels")
    n_bands, n_channels, _ = infer_layout(base_db, first_config)
    drop_indices = sorted(set(int(idx) for idx in drop_indices))
    if drop_indices and (min(drop_indices) < 0 or max(drop_indices) >= n_channels):
        raise IndexError(f"Drop indices {drop_indices} are out of range for {n_channels} channels")

    keep_indices = [idx for idx in range(n_channels) if idx not in drop_indices]
    out = {"common_channels": [base_db["common_channels"][idx] for idx in keep_indices]}

    for config_key, payload in base_db.items():
        if config_key == "common_channels":
            continue
        out[config_key] = {}
        for split in ["jim", "iowa"]:
            filtered_subjects = []
            for subject in payload[split]:
                reshaped = subject.reshape(subject.shape[0], n_bands, n_channels, 3)
                filtered_subjects.append(reshaped[:, :, keep_indices, :].reshape(subject.shape[0], -1))
            out[config_key][split] = filtered_subjects
    return out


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
