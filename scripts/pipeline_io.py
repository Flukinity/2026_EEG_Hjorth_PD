from __future__ import annotations

import pickle
from pathlib import Path


def load_pickle(path: Path):
    with path.open("rb") as f:
        return pickle.load(f)


def save_pickle(value, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        pickle.dump(value, f)


def infer_layout(feature_db: dict, config_key: str) -> tuple[int, int, int]:
    n_channels = len(feature_db["common_channels"])
    feature_dim = feature_db[config_key]["jim"][0].shape[1]
    if feature_dim % (n_channels * 3) != 0:
        raise ValueError(f"Feature layout mismatch: feature_dim={feature_dim}, channels={n_channels}")
    n_bands = feature_dim // (n_channels * 3)
    return n_bands, n_channels, feature_dim


def band_names(n_bands: int) -> list[str]:
    return [f"{2 * i}-{2 * i + 2}Hz" for i in range(n_bands)]


def channel_names(n_channels: int) -> list[str]:
    return [f"Channel_{i + 1}" for i in range(n_channels)]
