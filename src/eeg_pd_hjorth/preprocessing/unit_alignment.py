from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class UnitAlignmentConfig:
    final_unit: str = "microvolt"
    default_conversion_factor: float = 1.0
    require_known_source_scale: bool = True


class UnitAligner:
    """Apply pre-specified physical-unit conversions without data fitting."""

    def __init__(self, conversion_factors: dict[str, float] | None = None, config: UnitAlignmentConfig | None = None):
        self.conversion_factors = dict(conversion_factors or {})
        self.config = config or UnitAlignmentConfig()
        self.log_: pd.DataFrame | None = None

    def fit(self, data: list[np.ndarray], metadata: list[dict[str, Any]] | None = None) -> "UnitAligner":
        return self

    def transform(self, data: list[np.ndarray], metadata: list[dict[str, Any]] | None = None) -> list[np.ndarray]:
        metadata = metadata or [{} for _ in data]
        aligned = []
        rows = []
        for idx, (arr, meta) in enumerate(zip(data, metadata, strict=True)):
            site = str(meta.get("site_id", meta.get("site", "")))
            subject_id = str(meta.get("subject_id", idx))
            factor = meta.get("unit_conversion_factor")
            warning_flags: list[str] = []
            if factor is None and site in self.conversion_factors:
                factor = self.conversion_factors[site]
            if factor is None:
                factor = self.config.default_conversion_factor
                if self.config.require_known_source_scale:
                    warning_flags.append("used_default_conversion_factor")
            aligned.append((np.asarray(arr, dtype=np.float64) * float(factor)).astype(np.float32))
            rows.append(
                {
                    "subject_id": subject_id,
                    "site_id": site,
                    "original_unit": meta.get("original_unit", "unknown"),
                    "final_unit": self.config.final_unit,
                    "conversion_factor": float(factor),
                    "warning_flags": "|".join(warning_flags),
                }
            )
        self.log_ = pd.DataFrame(rows)
        return aligned

    def fit_transform(self, data: list[np.ndarray], metadata: list[dict[str, Any]] | None = None) -> list[np.ndarray]:
        return self.fit(data, metadata).transform(data, metadata)
