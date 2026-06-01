from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import MinMaxScaler

from pipeline_features import make_subject_table
from pipeline_io import channel_names, infer_layout
from pipeline_model_helpers import extract_feature_importance
from pipeline_model_registry import model_templates_for_importance
from pipeline_selection import select_channel_count


def channel_importance(
    feature_db: dict,
    config_key: str,
    y_train_subjects: np.ndarray,
    *,
    output_path: Path,
    refined_output_path: Path,
    selection_mode: str = "cumulative",
    cumulative_threshold: float = 0.80,
    top_n: int = 30,
    min_n: int = 1,
    use_subject_aggregates: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame, list[str], float]:
    jim_data = feature_db[config_key]["jim"]
    n_bands, n_channels, _ = infer_layout(feature_db, config_key)
    n_subjects = len(y_train_subjects)
    if use_subject_aggregates:
        x_all = make_subject_table(jim_data)
        y_all = y_train_subjects
        groups = np.arange(n_subjects)
    else:
        x_all = np.nan_to_num(np.concatenate(jim_data, axis=0))
        y_all = np.concatenate([[y_train_subjects[i]] * len(jim_data[i]) for i in range(n_subjects)])
        groups = np.concatenate([[i] * len(jim_data[i]) for i in range(n_subjects)])

    n_splits = min(9, int(np.bincount(y_train_subjects).min()))
    gkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=42)
    all_importances = {}

    for model_name, factory in model_templates_for_importance().items():
        fold_values = []
        for train_idx, _ in gkf.split(x_all, y_all, groups=groups):
            model = factory().fit(x_all[train_idx], y_all[train_idx])
            feature_importance = extract_feature_importance(model)
            channel_values = np.zeros(n_channels)
            for channel_idx in range(n_channels):
                for band_idx in range(n_bands):
                    start = band_idx * (n_channels * 3) + channel_idx * 3
                    channel_values[channel_idx] += float(np.sum(feature_importance[start : start + 3]))
            fold_values.append(channel_values)
        all_importances[model_name] = np.mean(fold_values, axis=0)

    df = pd.DataFrame(all_importances, index=channel_names(n_channels))
    df["Overall_Avg"] = df.mean(axis=1)
    df = df.sort_values("Overall_Avg", ascending=False)
    df.to_csv(output_path)

    raw = df.drop(columns=["Overall_Avg"], errors="ignore")
    normalized = pd.DataFrame(MinMaxScaler().fit_transform(raw), columns=raw.columns, index=raw.index)
    normalized["Weighted_Rank_Score"] = normalized.sum(axis=1)
    refined = normalized.sort_values("Weighted_Rank_Score", ascending=False)
    refined.to_csv(refined_output_path)

    n_selected, reached = select_channel_count(
        refined["Weighted_Rank_Score"].to_numpy(dtype=float),
        mode=selection_mode,
        cumulative_threshold=cumulative_threshold,
        top_n=top_n,
        min_n=min_n,
    )
    selected = refined.index[:n_selected].tolist()
    return df, refined, selected, reached
