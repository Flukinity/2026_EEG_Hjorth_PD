from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

import numpy as np
import pandas as pd

from .common import assert_no_forbidden_fit_splits, require_fitted

ScalerScope = Literal["global", "channelwise"]


@dataclass(frozen=True)
class RobustScalerConfig:
    scope: ScalerScope = "channelwise"
    epsilon: float = 1e-8


class TrainFittedRobustScaler:
    """Robust scaler fitted only on retained training windows."""

    def __init__(self, config: RobustScalerConfig | None = None):
        self.config = config or RobustScalerConfig()
        self.median_: float | np.ndarray | None = None
        self.iqr_: float | np.ndarray | None = None
        self.params_: dict[str, object] | None = None
        self.fitted_ = False

    def fit(self, windows: np.ndarray, metadata: pd.DataFrame | list[dict[str, object]] | None = None) -> "TrainFittedRobustScaler":
        if metadata is not None:
            rows = metadata.to_dict("records") if isinstance(metadata, pd.DataFrame) else metadata
            assert_no_forbidden_fit_splits(rows, component="TrainFittedRobustScaler")
        arr = np.asarray(windows, dtype=np.float64)
        if arr.ndim != 3:
            raise ValueError("Expected windows with shape (n_windows, n_channels, n_samples)")
        if self.config.scope == "global":
            finite = arr[np.isfinite(arr)]
            self.median_ = float(np.median(finite))
            q25, q75 = np.percentile(finite, [25, 75])
            iqr = float(q75 - q25)
            self.iqr_ = iqr if abs(iqr) >= self.config.epsilon else self.config.epsilon
        else:
            n_channels = arr.shape[1]
            med = np.zeros((1, n_channels, 1), dtype=np.float64)
            iqr = np.ones((1, n_channels, 1), dtype=np.float64)
            for channel_idx in range(n_channels):
                values = arr[:, channel_idx, :].ravel()
                values = values[np.isfinite(values)]
                med[0, channel_idx, 0] = float(np.median(values))
                q25, q75 = np.percentile(values, [25, 75])
                channel_iqr = float(q75 - q25)
                iqr[0, channel_idx, 0] = channel_iqr if abs(channel_iqr) >= self.config.epsilon else self.config.epsilon
            self.median_ = med
            self.iqr_ = iqr
        self.params_ = {
            "config": asdict(self.config),
            "median": self._serializable(self.median_),
            "iqr": self._serializable(self.iqr_),
        }
        self.fitted_ = True
        return self

    def transform(self, windows: np.ndarray, metadata: pd.DataFrame | None = None) -> np.ndarray:
        require_fitted(self.fitted_, component="TrainFittedRobustScaler")
        assert self.median_ is not None and self.iqr_ is not None
        return ((np.asarray(windows, dtype=np.float64) - self.median_) / self.iqr_).astype(np.float32)

    def fit_transform(self, windows: np.ndarray, metadata: pd.DataFrame | list[dict[str, object]] | None = None) -> np.ndarray:
        return self.fit(windows, metadata).transform(windows)

    def _serializable(self, value: float | np.ndarray | None) -> object:
        if value is None:
            return None
        if isinstance(value, np.ndarray):
            return value.squeeze().tolist()
        return float(value)
