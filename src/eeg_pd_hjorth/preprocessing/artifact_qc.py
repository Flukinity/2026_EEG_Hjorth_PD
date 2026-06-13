from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Literal

import numpy as np
import pandas as pd

from .common import assert_no_forbidden_fit_splits, require_fitted

ThresholdMode = Literal["none", "fixed", "train_quantile", "train_mad", "robust_quantile_mad"]
ThresholdScope = Literal["global", "channelwise"]


@dataclass(frozen=True)
class ArtifactQCConfig:
    threshold_mode: ThresholdMode = "robust_quantile_mad"
    threshold_scope: ThresholdScope = "channelwise"
    within_window_quantile: float = 0.995
    train_tail_quantile: float | None = 0.990
    ordinary_quantile: float = 0.995
    extreme_quantile: float = 0.990
    mad_z: float | None = 4.0
    mad_multiplier: float = 4.0
    use_scaled_mad: bool = True
    complete_window_rejection: bool = False
    bad_channel_fraction_to_reject_window: float | None = 0.20
    max_bad_channel_fraction_per_window: float = 0.20
    flatline_fraction_threshold: float = 0.98
    flat_std_uv: float = 1e-6
    flat_mad_uv: float = 1e-6
    near_zero_diff_epsilon: float = 1e-12
    fixed_thresholds: dict[str, float] | None = None


METRIC_NAMES = [
    "amp_q",
    "max_abs",
    "peak_to_peak",
    "robust_dispersion",
    "diff_q",
    "diff_max_abs",
    "diff_peak_to_peak",
    "flatline_fraction",
]


def _mad(values: np.ndarray, axis: int = -1) -> np.ndarray:
    median = np.nanmedian(values, axis=axis, keepdims=True)
    return np.nanmedian(np.abs(values - median), axis=axis)


class ArtifactQC:
    """Fit train-only artifact thresholds and mark bad subject-window-channels."""

    def __init__(self, config: ArtifactQCConfig | None = None):
        self.config = config or ArtifactQCConfig()
        self.thresholds_: dict[str, Any] | None = None
        self.fitted_ = False

    def score(self, windows: np.ndarray) -> dict[str, np.ndarray]:
        arr = np.asarray(windows, dtype=np.float64)
        if arr.ndim != 3:
            raise ValueError("Expected windows with shape (n_windows, n_channels, n_samples)")
        diff = np.diff(arr, axis=-1)
        channel_std = np.nanstd(arr, axis=-1)
        channel_mad = _mad(arr, axis=-1)
        return {
            "amp_q": np.nanquantile(np.abs(arr), self.config.within_window_quantile, axis=-1),
            "max_abs": np.nanmax(np.abs(arr), axis=-1),
            "peak_to_peak": np.nanmax(arr, axis=-1) - np.nanmin(arr, axis=-1),
            "robust_dispersion": channel_mad,
            "diff_q": np.nanquantile(np.abs(diff), self.config.within_window_quantile, axis=-1),
            "diff_max_abs": np.nanmax(np.abs(diff), axis=-1),
            "diff_peak_to_peak": np.nanmax(diff, axis=-1) - np.nanmin(diff, axis=-1),
            "flatline_fraction": np.mean(np.abs(diff) <= self.config.near_zero_diff_epsilon, axis=-1),
            "flat_signal_flag": (channel_std < self.config.flat_std_uv) | (channel_mad < self.config.flat_mad_uv),
            "nan_or_inf_flag": np.any(~np.isfinite(arr), axis=-1),
        }

    def fit(self, windows: np.ndarray, metadata: pd.DataFrame | list[dict[str, Any]] | None = None) -> "ArtifactQC":
        if metadata is not None:
            rows = metadata.to_dict("records") if isinstance(metadata, pd.DataFrame) else metadata
            assert_no_forbidden_fit_splits(rows, component="ArtifactQC")
        scores = self.score(windows)
        return self.fit_scores(scores, metadata)

    def fit_scores(
        self,
        scores: dict[str, np.ndarray],
        metadata: pd.DataFrame | list[dict[str, Any]] | None = None,
    ) -> "ArtifactQC":
        if metadata is not None:
            rows = metadata.to_dict("records") if isinstance(metadata, pd.DataFrame) else metadata
            assert_no_forbidden_fit_splits(rows, component="ArtifactQC")
        self.thresholds_ = self._fit_thresholds(scores)
        self.fitted_ = True
        return self

    def _fit_thresholds(self, scores: dict[str, np.ndarray]) -> dict[str, Any]:
        if self.config.threshold_mode == "none":
            return {"mode": "none", "scope": self.config.threshold_scope, "thresholds": {}}
        if self.config.threshold_mode == "fixed":
            if not self.config.fixed_thresholds:
                raise ValueError("fixed_thresholds must be provided when threshold_mode='fixed'")
            return {"mode": "fixed", "scope": self.config.threshold_scope, "thresholds": dict(self.config.fixed_thresholds)}

        thresholds: dict[str, Any] = {
            "mode": self.config.threshold_mode,
            "scope": self.config.threshold_scope,
            "config": asdict(self.config),
            "thresholds": {},
        }
        for name in METRIC_NAMES:
            values = np.asarray(scores[name], dtype=np.float64)
            if name == "flatline_fraction":
                thresholds["thresholds"][name] = self.config.flatline_fraction_threshold
                continue
            if self.config.threshold_scope == "global":
                flat = values[np.isfinite(values)]
                thresholds["thresholds"][name] = float(self._threshold_from_values(flat))
            else:
                per_channel = []
                for channel_idx in range(values.shape[1]):
                    channel_values = values[:, channel_idx]
                    channel_values = channel_values[np.isfinite(channel_values)]
                    per_channel.append(float(self._threshold_from_values(channel_values)))
                thresholds["thresholds"][name] = per_channel
        return thresholds

    def _threshold_from_values(self, values: np.ndarray) -> float:
        if values.size == 0:
            return 0.0
        if self.config.threshold_mode == "train_quantile":
            return float(np.quantile(values, self.config.train_tail_quantile or self.config.extreme_quantile))
        median = float(np.median(values))
        mad = float(np.median(np.abs(values - median)))
        scale = 1.4826 * mad if self.config.use_scaled_mad else mad
        if self.config.threshold_mode == "train_mad":
            return median + (self.config.mad_z or self.config.mad_multiplier) * (scale if scale > 0 else 1.0)
        quantile_threshold = float(np.quantile(values, self.config.train_tail_quantile or self.config.extreme_quantile))
        if scale <= 0:
            return quantile_threshold
        mad_threshold = median + (self.config.mad_z or self.config.mad_multiplier) * scale
        return float(min(quantile_threshold, mad_threshold))

    def transform(
        self,
        windows: np.ndarray,
        metadata: pd.DataFrame | None = None,
    ) -> tuple[np.ndarray, pd.DataFrame, pd.DataFrame]:
        require_fitted(self.fitted_, component="ArtifactQC")
        scores = self.score(windows)
        return self.transform_scores(scores, metadata)

    def transform_scores(
        self,
        scores: dict[str, np.ndarray],
        metadata: pd.DataFrame | None = None,
    ) -> tuple[np.ndarray, pd.DataFrame, pd.DataFrame]:
        require_fitted(self.fitted_, component="ArtifactQC")
        bad = np.asarray(scores["nan_or_inf_flag"], dtype=bool).copy()
        bad |= np.asarray(scores["flat_signal_flag"], dtype=bool)
        assert self.thresholds_ is not None
        if self.thresholds_["mode"] != "none":
            for name in METRIC_NAMES:
                if name not in self.thresholds_["thresholds"]:
                    continue
                thresholds = self.thresholds_["thresholds"][name]
                values = scores[name]
                if self.config.threshold_scope == "channelwise" and isinstance(thresholds, list):
                    threshold_arr = np.asarray(thresholds, dtype=np.float64).reshape(1, -1)
                else:
                    threshold_arr = float(thresholds)
                bad |= values > threshold_arr
        bad_fraction = bad.mean(axis=1)
        if self.config.complete_window_rejection:
            rejected_window = bad.any(axis=1)
        else:
            fraction_threshold = (
                self.config.bad_channel_fraction_to_reject_window
                if self.config.bad_channel_fraction_to_reject_window is not None
                else self.config.max_bad_channel_fraction_per_window
            )
            rejected_window = bad_fraction >= fraction_threshold
        retained_mask = ~rejected_window
        score_df = self._scores_to_frame(scores, metadata, bad)
        rejected_df = self._rejected_to_frame(rejected_window, bad_fraction, metadata)
        return retained_mask, score_df, rejected_df

    def fit_transform(
        self,
        windows: np.ndarray,
        metadata: pd.DataFrame | list[dict[str, Any]] | None = None,
    ) -> tuple[np.ndarray, pd.DataFrame, pd.DataFrame]:
        meta_df = metadata if isinstance(metadata, pd.DataFrame) else pd.DataFrame(metadata or [])
        return self.fit(windows, meta_df).transform(windows, meta_df)

    def _scores_to_frame(self, scores: dict[str, np.ndarray], metadata: pd.DataFrame | None, bad: np.ndarray) -> pd.DataFrame:
        rows = []
        meta = metadata.reset_index(drop=True) if metadata is not None else pd.DataFrame()
        n_windows, n_channels = scores["max_abs"].shape
        for window_idx in range(n_windows):
            base = meta.iloc[window_idx].to_dict() if not meta.empty else {"window_index": window_idx}
            for channel_idx in range(n_channels):
                row = dict(base)
                row["channel_index_1based"] = channel_idx + 1
                row["bad_channel_window"] = bool(bad[window_idx, channel_idx])
                for name, values in scores.items():
                    row[name] = (
                        bool(values[window_idx, channel_idx])
                        if name in {"nan_or_inf_flag", "flat_signal_flag"}
                        else float(values[window_idx, channel_idx])
                    )
                rows.append(row)
        return pd.DataFrame(rows)

    def _rejected_to_frame(self, rejected_window: np.ndarray, bad_fraction: np.ndarray, metadata: pd.DataFrame | None) -> pd.DataFrame:
        frame = metadata.copy().reset_index(drop=True) if metadata is not None else pd.DataFrame({"window_index": np.arange(len(rejected_window))})
        frame["rejected_window"] = rejected_window.astype(bool)
        frame["bad_channel_fraction"] = bad_fraction.astype(float)
        return frame
