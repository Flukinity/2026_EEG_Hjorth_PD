from __future__ import annotations

import pickle
from pathlib import Path
from typing import Any

import numpy as np

from .data_audit import format_audit_report
from .feature_layout import FeatureLayout
from .payload import get_split, label_to_binary, normalize_payload


def load_pickle(path: str | Path) -> Any:
    with open(path, "rb") as f:
        return pickle.load(f)


def save_pickle(obj: Any, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        pickle.dump(obj, f)


def audit_raw_payload(path: str | Path) -> str:
    return format_audit_report(load_pickle(path))


def load_raw_payload(path: str | Path) -> dict[str, Any]:
    """Load raw data and ensure standard `train/test` keys exist."""

    return normalize_payload(load_pickle(path))


def split_xy(payload: dict[str, Any], split: str = "train") -> tuple[list[np.ndarray], np.ndarray]:
    x, y = get_split(payload, split)  # accepts train/test and jim/iowa aliases
    return x, label_to_binary(y)


def infer_feature_layout(unified_db: dict[str, Any], config_key: str, channels: list[str] | None = None) -> FeatureLayout:
    sample = unified_db[config_key]["jim"][0]
    n_features = sample.shape[1]
    n_hjorth = 3
    if channels is None:
        channels = unified_db.get("common_channels")
    if channels is None:
        raise ValueError("Pass channels or store `common_channels` in unified_db")
    n_channels = len(channels)
    if n_features % (n_channels * n_hjorth) != 0:
        raise ValueError(
            f"Cannot infer bands from {n_features} features, {n_channels} channels"
        )
    n_bands = n_features // (n_channels * n_hjorth)
    return FeatureLayout(
        channels=tuple(channels),
        bands=tuple(f"{2 * i}-{2 * i + 2}Hz" for i in range(n_bands)),
    )


def filter_subject_features(
    data_list: list[np.ndarray],
    *,
    layout: FeatureLayout,
    selected_channels: list[int | str] | None = None,
    selected_bands: list[int | str] | None = None,
    channels_one_based: bool = True,
    bands_one_based: bool = False,
) -> list[np.ndarray]:
    """Filter flattened features while keeping channel/band indexing explicit."""

    channel_idx = (
        [layout.channel_to_index0(ch, one_based=channels_one_based) for ch in selected_channels]
        if selected_channels is not None
        else list(range(layout.n_channels))
    )
    band_idx = (
        [layout.band_to_index0(band, one_based=bands_one_based) for band in selected_bands]
        if selected_bands is not None
        else list(range(layout.n_bands))
    )

    filtered: list[np.ndarray] = []
    for subject in data_list:
        n_segments = subject.shape[0]
        reshaped = subject.reshape(n_segments, layout.n_bands, layout.n_channels, layout.n_hjorth)
        subset = reshaped[:, band_idx, :, :][:, :, channel_idx, :]
        filtered.append(subset.reshape(n_segments, -1))
    return filtered
