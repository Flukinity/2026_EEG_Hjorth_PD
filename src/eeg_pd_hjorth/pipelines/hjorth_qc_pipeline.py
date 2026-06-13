from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from eeg_pd_hjorth.features import compute_hjorth_params
from eeg_pd_hjorth.preprocessing import ArtifactQC, ArtifactQCConfig, RobustScalerConfig, TrainFittedRobustScaler


@dataclass(frozen=True)
class HjorthQCPipelineConfig:
    fs: int = 500
    derivative_scale_by_fs: bool = False
    hjorth_eps: float = 1e-12


class HjorthFeatureExtractor:
    """Compute Hjorth features within each retained window only."""

    def __init__(self, config: HjorthQCPipelineConfig | None = None):
        self.config = config or HjorthQCPipelineConfig()

    def fit(self, windows: np.ndarray, metadata: pd.DataFrame | None = None) -> "HjorthFeatureExtractor":
        return self

    def transform(self, windows: np.ndarray, metadata: pd.DataFrame | None = None) -> tuple[np.ndarray, pd.DataFrame]:
        arr = np.asarray(windows, dtype=np.float64)
        if arr.ndim != 3:
            raise ValueError("Expected windows with shape (n_windows, n_channels, n_samples)")
        features = np.asarray(
            [
                compute_hjorth_params(
                    window,
                    fs=self.config.fs,
                    derivative_scale_by_fs=self.config.derivative_scale_by_fs,
                    eps=self.config.hjorth_eps,
                )
                for window in arr
            ],
            dtype=np.float32,
        )
        flat = features.reshape(features.shape[0], -1)
        qc = self._feature_qc_frame(features, metadata)
        return flat, qc

    def fit_transform(self, windows: np.ndarray, metadata: pd.DataFrame | None = None) -> tuple[np.ndarray, pd.DataFrame]:
        return self.fit(windows, metadata).transform(windows, metadata)

    def _feature_qc_frame(self, features: np.ndarray, metadata: pd.DataFrame | None) -> pd.DataFrame:
        rows: list[dict[str, Any]] = []
        meta = metadata.reset_index(drop=True) if metadata is not None else pd.DataFrame()
        for window_idx in range(features.shape[0]):
            base = meta.iloc[window_idx].to_dict() if not meta.empty else {"window_index": window_idx}
            for channel_idx in range(features.shape[1]):
                row = dict(base)
                row.update(
                    {
                        "channel_index_1based": channel_idx + 1,
                        "activity": float(features[window_idx, channel_idx, 0]),
                        "mobility": float(features[window_idx, channel_idx, 1]),
                        "complexity": float(features[window_idx, channel_idx, 2]),
                    }
                )
                rows.append(row)
        return pd.DataFrame(rows)


class HjorthQCPipeline:
    """Minimal leakage-safe QC -> train-fitted scaling -> Hjorth pipeline.

    This class assumes unit alignment, fixed continuous filtering, and windowing
    have already been applied. It does not perform model training.
    """

    def __init__(
        self,
        *,
        artifact_qc: ArtifactQC | None = None,
        scaler: TrainFittedRobustScaler | None = None,
        extractor: HjorthFeatureExtractor | None = None,
    ):
        self.artifact_qc = artifact_qc or ArtifactQC(ArtifactQCConfig())
        self.scaler = scaler or TrainFittedRobustScaler(RobustScalerConfig())
        self.extractor = extractor or HjorthFeatureExtractor()
        self.fitted_ = False

    def fit(self, windows: np.ndarray, metadata: pd.DataFrame) -> "HjorthQCPipeline":
        retained, score_df, rejected_df = self.artifact_qc.fit_transform(windows, metadata)
        retained_windows = np.asarray(windows)[retained]
        retained_meta = metadata.reset_index(drop=True).loc[retained].reset_index(drop=True)
        self.scaler.fit(retained_windows, retained_meta)
        self.train_artifact_scores_ = score_df
        self.train_rejected_windows_ = rejected_df
        self.fitted_ = True
        return self

    def transform(self, windows: np.ndarray, metadata: pd.DataFrame) -> tuple[np.ndarray, pd.DataFrame, dict[str, pd.DataFrame]]:
        if not self.fitted_:
            raise RuntimeError("HjorthQCPipeline must be fitted before transform()")
        retained, score_df, rejected_df = self.artifact_qc.transform(windows, metadata)
        retained_windows = np.asarray(windows)[retained]
        retained_meta = metadata.reset_index(drop=True).loc[retained].reset_index(drop=True)
        scaled = self.scaler.transform(retained_windows, retained_meta)
        features, feature_qc = self.extractor.transform(scaled, retained_meta)
        reports = {
            "artifact_scores": score_df,
            "rejected_windows": rejected_df,
            "hjorth_feature_qc": feature_qc,
        }
        return features, retained_meta, reports

    def fit_transform(self, windows: np.ndarray, metadata: pd.DataFrame) -> tuple[np.ndarray, pd.DataFrame, dict[str, pd.DataFrame]]:
        return self.fit(windows, metadata).transform(windows, metadata)
