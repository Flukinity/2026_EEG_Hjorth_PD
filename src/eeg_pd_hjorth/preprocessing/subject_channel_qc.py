from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class SubjectChannelQCConfig:
    max_bad_channel_window_rate: float = 0.30
    min_retained_windows_per_channel: int = 3
    persistent_flatline_rate: float = 0.5
    max_flagged_channel_fraction_per_subject: float = 0.30


class SubjectChannelQC:
    """Summarize persistent subject-channel artifact flags without silent repair."""

    def __init__(self, config: SubjectChannelQCConfig | None = None):
        self.config = config or SubjectChannelQCConfig()

    def fit(self, bad_channel_windows: pd.DataFrame, metadata: pd.DataFrame | None = None) -> "SubjectChannelQC":
        return self

    def transform(self, bad_channel_windows: pd.DataFrame, metadata: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
        required = {"subject_id", "channel_index_1based", "nan_or_inf_flag", "flatline_fraction"}
        missing = required - set(bad_channel_windows.columns)
        if missing:
            raise ValueError(f"bad_channel_windows missing columns: {sorted(missing)}")
        metric_cols = [
            "nan_or_inf_flag",
            "max_abs",
            "peak_to_peak",
            "robust_dispersion",
            "diff_max_abs",
            "diff_peak_to_peak",
            "flatline_fraction",
        ]
        rows = []
        for (subject_id, channel), group in bad_channel_windows.groupby(["subject_id", "channel_index_1based"], dropna=False):
            bad_rate = float(group.get("bad_channel_window", pd.Series(False, index=group.index)).mean())
            flatline_rate = float((group["flatline_fraction"] >= self.config.persistent_flatline_rate).mean())
            candidate_windows = int(len(group))
            retained_windows = int(candidate_windows - group.get("bad_channel_window", pd.Series(False, index=group.index)).sum())
            flag = (
                bad_rate > self.config.max_bad_channel_window_rate
                or retained_windows < self.config.min_retained_windows_per_channel
                or flatline_rate > self.config.persistent_flatline_rate
            )
            row = {
                "subject_id": subject_id,
                "channel_index_1based": channel,
                "candidate_windows": candidate_windows,
                "bad_channel_window_rate": bad_rate,
                "retained_windows": retained_windows,
                "persistent_flatline_rate": flatline_rate,
                "flagged_subject_channel": bool(flag),
            }
            for col in metric_cols:
                if col in group:
                    row[f"median_{col}"] = group[col].median()
                    row[f"max_{col}"] = group[col].max()
            rows.append(row)
        flagged = pd.DataFrame(rows)
        subject_summary = flagged.groupby("subject_id", dropna=False)["flagged_subject_channel"].agg(["sum", "count"]).reset_index()
        subject_summary["flagged_channel_fraction"] = subject_summary["sum"] / subject_summary["count"].clip(lower=1)
        subject_summary["qc_failed_subject"] = subject_summary["flagged_channel_fraction"] > self.config.max_flagged_channel_fraction_per_subject
        return flagged, subject_summary

    def fit_transform(self, bad_channel_windows: pd.DataFrame, metadata: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
        return self.fit(bad_channel_windows, metadata).transform(bad_channel_windows, metadata)
