from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import classification_report

from eeg_pd_hjorth.evaluation import binary_subject_metrics
from pipeline_features import filter_feature_subset
from pipeline_io import band_names, channel_names, infer_layout
from pipeline_model_helpers import subject_vote
from pipeline_training import fit_boosting_model


def final_test(
    feature_db: dict,
    config_key: str,
    selected_channels: list[str],
    selected_bands: list[str],
    y_train: np.ndarray,
    y_test: np.ndarray,
    candidates: pd.DataFrame,
    params_by_model: dict[str, list[dict]],
    *,
    rounds: int,
    early: int,
    threshold: int,
    output_path: Path,
    primary_metric: str = "accuracy",
) -> tuple[float, dict, pd.DataFrame]:
    n_bands, n_channels, _ = infer_layout(feature_db, config_key)
    all_channels = channel_names(n_channels)
    all_bands = band_names(n_bands)
    channel_indices = [all_channels.index(channel) for channel in selected_channels]
    band_indices = [all_bands.index(band) for band in selected_bands]

    x_train_subjects = filter_feature_subset(
        feature_db[config_key]["jim"],
        channel_indices=channel_indices,
        band_indices=band_indices,
        n_bands=n_bands,
        n_channels=n_channels,
    )
    x_test_subjects = filter_feature_subset(
        feature_db[config_key]["iowa"],
        channel_indices=channel_indices,
        band_indices=band_indices,
        n_bands=n_bands,
        n_channels=n_channels,
    )
    x_train = np.nan_to_num(np.concatenate(x_train_subjects))
    y_train_segments = np.concatenate([[y_train[i]] * len(x_train_subjects[i]) for i in range(len(y_train))])

    models = []
    for _, row in candidates.iterrows():
        model_name = str(row["Model_Type"])
        params = params_by_model[model_name][int(row["Rank"]) - 1]
        models.append(fit_boosting_model(model_name, params, x_train, y_train_segments, rounds=rounds, early=early))

    rows = []
    preds = []
    for idx, subject in enumerate(x_test_subjects):
        votes = [subject_vote(model, subject) for model in models]
        pred = int(sum(votes) >= threshold)
        preds.append(pred)
        rows.append(
            {
                "Subject_ID": f"Test_{idx + 1}",
                "True_Label": "PD" if y_test[idx] == 1 else "HC",
                "Predicted_Label": "PD" if pred == 1 else "HC",
                "Votes_PD": int(sum(votes)),
                "Votes_HC": int(len(models) - sum(votes)),
                "Threshold_PD_votes": threshold,
                "Correct": bool(pred == y_test[idx]),
            }
        )
    details = pd.DataFrame(rows)
    details.to_csv(output_path, index=False)
    report = classification_report(y_test, preds, target_names=["HC", "PD"], output_dict=True, zero_division=0)
    return binary_subject_metrics(y_test, preds)[primary_metric], report, details
