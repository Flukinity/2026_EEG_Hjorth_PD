from __future__ import annotations

import pandas as pd


def summarize_qc(rejected_windows: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Create standard QC summaries without changing data."""

    summaries: dict[str, pd.DataFrame] = {}
    if rejected_windows.empty:
        return summaries
    for key in ["subject_id", "label", "site_id", "outer_fold_id"]:
        if key in rejected_windows:
            summaries[f"by_{key}"] = (
                rejected_windows.groupby(key, dropna=False)["rejected_window"]
                .agg(candidate_windows="count", rejected_windows="sum", rejection_rate="mean")
                .reset_index()
            )
    return summaries
