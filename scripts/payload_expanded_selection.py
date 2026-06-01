from __future__ import annotations

import numpy as np
import pandas as pd


def get_balanced_subject_ids(df: pd.DataFrame, session_keyword: str, *, seed: int) -> list[str]:
    session_mask = df["session"].str.lower().str.contains(session_keyword.lower())
    sub_df = df[session_mask]
    subj_labels = sub_df.groupby("subject_id")["label"].first()
    pd_subjects = sorted(subj_labels[subj_labels.astype(str).str.upper().str.contains("PD")].index.tolist())
    hc_subjects = sorted(subj_labels[subj_labels.astype(str).str.upper().str.contains("CONTROL")].index.tolist())
    min_count = min(len(pd_subjects), len(hc_subjects))
    rng = np.random.RandomState(seed)
    balanced_pd = rng.choice(pd_subjects, min_count, replace=False).tolist()
    balanced_hc = rng.choice(hc_subjects, min_count, replace=False).tolist()
    print(f"{session_keyword}: raw PD={len(pd_subjects)}, HC={len(hc_subjects)} -> balanced each={min_count}")
    return balanced_pd + balanced_hc


def common_valid_channels(df: pd.DataFrame, subject_ids: list[str]) -> list[str]:
    metadata_cols = {"subject_id", "label", "session", "time", "group"}
    candidates = [col for col in df.columns if col not in metadata_cols]
    common: set[str] | None = None
    for subject_id in subject_ids:
        subject_df = df[df["subject_id"] == subject_id]
        valid = set(subject_df[candidates].dropna(axis=1, how="all").columns)
        common = valid if common is None else common.intersection(valid)
    if common is None:
        return []
    return sorted(common)
