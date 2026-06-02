from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import MinMaxScaler

from eeg_pd_hjorth.evaluation import binary_subject_metrics
from pipeline_features import filter_by_channels, make_subject_table
from pipeline_io import band_names, channel_names, infer_layout
from pipeline_model_helpers import extract_feature_importance
from pipeline_model_registry import model_templates_for_importance
from pipeline_selection import band_elbow_count, select_channel_count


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


def band_importance(
    feature_db: dict,
    config_key: str,
    y_train_subjects: np.ndarray,
    selected_channels: list[str],
    *,
    output_path: Path,
    summary_output_path: Path,
    min_bands: int,
    use_subject_aggregates: bool = False,
    primary_metric: str = "accuracy",
) -> tuple[pd.DataFrame, list[str], int]:
    jim_data = feature_db[config_key]["jim"]
    n_bands, n_channels, _ = infer_layout(feature_db, config_key)
    all_channels = channel_names(n_channels)
    selected_indices = sorted(all_channels.index(channel) for channel in selected_channels)
    filtered = filter_by_channels(jim_data, selected_indices, n_bands, n_channels)
    n_selected_channels = len(selected_indices)

    if use_subject_aggregates:
        x_all = make_subject_table(filtered)
        y_all = y_train_subjects
        groups = np.arange(len(y_train_subjects))
    else:
        x_all = np.nan_to_num(np.concatenate(filtered, axis=0))
        y_all = np.concatenate([[y_train_subjects[i]] * len(filtered[i]) for i in range(len(y_train_subjects))])
        groups = np.concatenate([[i] * len(filtered[i]) for i in range(len(y_train_subjects))])

    n_splits = min(9, int(np.bincount(y_train_subjects).min()))
    gkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=42)
    all_band_importances = {}
    model_accuracies = {}

    for model_name, factory in model_templates_for_importance().items():
        fold_importances = []
        fold_scores = []
        for train_idx, val_idx in gkf.split(x_all, y_all, groups=groups):
            model = factory().fit(x_all[train_idx], y_all[train_idx])
            if use_subject_aggregates:
                fold_scores.append(binary_subject_metrics(y_all[val_idx], model.predict(x_all[val_idx]))[primary_metric])
            else:
                val_groups = groups[val_idx]
                val_preds = []
                val_true = []
                for subject_id in np.unique(val_groups):
                    mask = val_groups == subject_id
                    val_preds.append(1 if np.mean(model.predict(x_all[val_idx][mask])) > 0.5 else 0)
                    val_true.append(y_all[val_idx][mask][0])
                fold_scores.append(binary_subject_metrics(val_true, val_preds)[primary_metric])

            feature_importance = extract_feature_importance(model)
            values = np.zeros(n_bands)
            for band_idx in range(n_bands):
                start = band_idx * (n_selected_channels * 3)
                end = (band_idx + 1) * (n_selected_channels * 3)
                values[band_idx] = float(np.sum(feature_importance[start:end]))
            fold_importances.append(values)

        all_band_importances[model_name] = np.mean(fold_importances, axis=0)
        model_accuracies[model_name] = float(np.mean(fold_scores))

    df = pd.DataFrame(all_band_importances, index=band_names(n_bands))
    normalized = pd.DataFrame(MinMaxScaler().fit_transform(df), columns=df.columns, index=df.index)
    for model_name, accuracy in model_accuracies.items():
        normalized[model_name] *= accuracy
    normalized["Weighted_Avg"] = normalized.sum(axis=1)
    ranked = normalized.sort_values("Weighted_Avg", ascending=False)
    ranked.to_csv(output_path)

    selected_count = band_elbow_count(ranked["Weighted_Avg"].to_numpy(dtype=float), min_bands=min_bands)
    selected_bands = ranked.index[:selected_count].tolist()

    cumulative = ranked["Weighted_Avg"].cumsum()
    total = float(ranked["Weighted_Avg"].sum())
    summary = pd.DataFrame(
        {
            "Band": ranked.index,
            "Individual_Score": ranked["Weighted_Avg"].to_numpy(),
            "Cumulative_Score": cumulative.to_numpy(),
            "Cumulative_Percentage": (cumulative / total * 100).to_numpy() if total > 0 else np.nan,
            "Selected_By_Elbow": [idx < selected_count for idx in range(len(ranked))],
        }
    )
    summary.to_csv(summary_output_path, index=False)
    return ranked, selected_bands, selected_count
