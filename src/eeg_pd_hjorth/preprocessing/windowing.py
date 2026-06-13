from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class WindowingConfig:
    fs: int = 500
    window_seconds: float = 20.0
    step_seconds: float = 10.0


class WindowMaker:
    """Create fixed-length subject windows while preserving provenance."""

    def __init__(self, config: WindowingConfig | None = None):
        self.config = config or WindowingConfig()
        self.window_metadata_: pd.DataFrame | None = None

    def fit(self, data: list[np.ndarray], metadata: list[dict[str, Any]] | None = None) -> "WindowMaker":
        return self

    def transform(self, data: list[np.ndarray], metadata: list[dict[str, Any]] | None = None) -> tuple[np.ndarray, pd.DataFrame]:
        metadata = metadata or [{} for _ in data]
        window_size = int(round(self.config.window_seconds * self.config.fs))
        step_size = int(round(self.config.step_seconds * self.config.fs))
        if window_size <= 0 or step_size <= 0:
            raise ValueError("window_seconds and step_seconds must be positive")
        windows = []
        rows = []
        for subject_idx, (subject, meta) in enumerate(zip(data, metadata, strict=True)):
            arr = np.asarray(subject, dtype=np.float32)
            for window_idx, start in enumerate(range(0, arr.shape[-1] - window_size + 1, step_size)):
                end = start + window_size
                windows.append(arr[:, start:end])
                rows.append(
                    {
                        "subject_index": subject_idx,
                        "subject_id": meta.get("subject_id", f"subject_{subject_idx:03d}"),
                        "site_id": meta.get("site_id", meta.get("site", "")),
                        "label": meta.get("label", ""),
                        "split": meta.get("split", ""),
                        "outer_fold_id": meta.get("outer_fold_id", ""),
                        "inner_fold_id": meta.get("inner_fold_id", ""),
                        "window_index": window_idx,
                        "start_sample": start,
                        "end_sample": end,
                        "start_time_sec": start / self.config.fs,
                        "end_time_sec": end / self.config.fs,
                    }
                )
        window_array = np.asarray(windows, dtype=np.float32)
        self.window_metadata_ = pd.DataFrame(rows)
        return window_array, self.window_metadata_

    def fit_transform(self, data: list[np.ndarray], metadata: list[dict[str, Any]] | None = None) -> tuple[np.ndarray, pd.DataFrame]:
        return self.fit(data, metadata).transform(data, metadata)
