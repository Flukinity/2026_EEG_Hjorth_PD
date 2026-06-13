from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from eeg_pd_hjorth.features import cheby2_bandpass_filter


@dataclass(frozen=True)
class BandpassFilterConfig:
    low_cut_hz: float = 0.3
    high_cut_hz: float = 30.0
    fs: int = 500
    filter_type: str = "cheby2_sosfiltfilt"
    order: int = 4
    rs: float = 40.0
    phase_mode: str = "zero_phase"
    trim_edge_seconds: float = 0.0


class BandpassFilter:
    """Fixed, pre-specified continuous-recording band-pass filter."""

    def __init__(self, config: BandpassFilterConfig | None = None):
        self.config = config or BandpassFilterConfig()
        self.filter_config_ = asdict(self.config)
        self.warnings_: list[dict[str, Any]] = []

    def fit(self, data: list[np.ndarray], metadata: list[dict[str, Any]] | None = None) -> "BandpassFilter":
        return self

    def transform(self, data: list[np.ndarray], metadata: list[dict[str, Any]] | None = None) -> list[np.ndarray]:
        out = []
        self.warnings_ = []
        trim = int(round(self.config.trim_edge_seconds * self.config.fs))
        for idx, arr in enumerate(data):
            filtered = cheby2_bandpass_filter(
                np.asarray(arr, dtype=np.float64),
                self.config.low_cut_hz,
                self.config.high_cut_hz,
                self.config.fs,
                rs=self.config.rs,
                order=self.config.order,
            )
            if trim > 0 and filtered.shape[-1] > 2 * trim:
                filtered = filtered[..., trim:-trim]
            elif trim > 0:
                self.warnings_.append({"index": idx, "warning": "trim_edge_seconds_longer_than_recording"})
            out.append(filtered.astype(np.float32))
        return out

    def fit_transform(self, data: list[np.ndarray], metadata: list[dict[str, Any]] | None = None) -> list[np.ndarray]:
        return self.fit(data, metadata).transform(data, metadata)
