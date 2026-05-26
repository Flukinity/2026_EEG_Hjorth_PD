from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .payload import normalize_payload


@dataclass(frozen=True)
class SplitSummary:
    name: str
    n_subjects: int
    n_pd: int
    n_hc: int
    n_channels: tuple[int, ...]
    min_samples: int
    median_samples: int
    max_samples: int


def summarize_raw_payload(payload: dict[str, Any]) -> pd.DataFrame:
    """Summarize `raw_standardized_data.pkl` without assuming a notebook state."""

    payload = normalize_payload(payload)
    rows = [
        _summarize_split("train", payload["X_train"], payload["y_train"]),
        _summarize_split("test", payload["X_test"], payload["y_test"]),
    ]
    return pd.DataFrame([row.__dict__ for row in rows])


def _summarize_split(name: str, x_list: list[np.ndarray], y: list[Any]) -> SplitSummary:
    labels = [str(v).upper() for v in y]
    lengths = [int(x.shape[1]) for x in x_list]
    channel_counts = tuple(sorted({int(x.shape[0]) for x in x_list}))
    return SplitSummary(
        name=name,
        n_subjects=len(x_list),
        n_pd=sum(label == "PD" or label == "1" for label in labels),
        n_hc=sum(label in {"HC", "CONTROL", "0"} for label in labels),
        n_channels=channel_counts,
        min_samples=min(lengths),
        median_samples=int(np.median(lengths)),
        max_samples=max(lengths),
    )


def compare_expected_counts(
    summary: pd.DataFrame,
    *,
    expected_jim: tuple[int, int] = (27, 27),
    expected_iowa: tuple[int, int] = (14, 14),
) -> list[str]:
    """Return human-readable warnings for subject-count drift."""

    warnings: list[str] = []
    expected = {"train": expected_jim, "test": expected_iowa}
    for _, row in summary.iterrows():
        exp_pd, exp_hc = expected[row["name"]]
        if int(row["n_pd"]) != exp_pd or int(row["n_hc"]) != exp_hc:
            warnings.append(
                f"{row['name']}: expected PD/HC {exp_pd}/{exp_hc}, "
                f"found {int(row['n_pd'])}/{int(row['n_hc'])}"
            )
    return warnings


def load_excel_manifest(path: str | Path) -> pd.DataFrame:
    """Load the first sheet from the local UNM/Iowa manifest workbooks."""

    return pd.read_excel(path)


def format_audit_report(payload: dict[str, Any]) -> str:
    summary = summarize_raw_payload(payload)
    warnings = compare_expected_counts(summary)
    lines = ["Raw payload audit", summary.to_string(index=False)]
    if warnings:
        lines.append("")
        lines.append("Warnings:")
        lines.extend(f"- {msg}" for msg in warnings)
    return "\n".join(lines)
