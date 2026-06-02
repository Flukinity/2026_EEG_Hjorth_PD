from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold

from eeg_pd_hjorth.evaluation import binary_subject_metrics
from pipeline_model_helpers import subject_vote
from pipeline_model_registry import enabled_model_types
from pipeline_training import fit_boosting_model


def select_diverse_ensemble_candidates(
    df: pd.DataFrame,
    *,
    ens_num: int,
    min_val_delta: float,
    max_gap: float,
    max_per_model_type: int,
) -> pd.DataFrame:
    df = df.sort_values(["Selection_Score", "Val_Acc", "Gap"], ascending=[False, False, True]).copy()
    if "Candidate_Passed_Gates" in df.columns:
        df = df[df["Candidate_Passed_Gates"].fillna(False).astype(bool)].copy()
        if df.empty:
            raise ValueError("No candidates passed the configured gates; relax the gates or rerun the candidate search.")

    best_val = float(df["Val_Acc"].max())
    min_val = best_val - min_val_delta
    primary_pool = df[(df["Val_Acc"] >= min_val) & (df["Gap"] <= max_gap)].copy()
    if len(primary_pool) < ens_num:
        relaxed_pool = df[df["Val_Acc"] >= min_val].copy()
        primary_pool = pd.concat([primary_pool, relaxed_pool], ignore_index=True).drop_duplicates(["Model_Type", "Rank"])
    if len(primary_pool) < ens_num:
        primary_pool = pd.concat([primary_pool, df], ignore_index=True).drop_duplicates(["Model_Type", "Rank"])

    selected = []
    selected_keys = set()
    type_counts: dict[str, int] = {}

    use_family_cap = max_per_model_type > 0

    if use_family_cap:
        for model_type in enabled_model_types():
            model_pool = primary_pool[primary_pool["Model_Type"] == model_type].sort_values(
                ["Selection_Score", "Val_Acc", "Gap"], ascending=[False, False, True]
            )
            if len(model_pool) == 0:
                continue
            row = model_pool.iloc[0]
            key = (row["Model_Type"], int(row["Rank"]))
            selected.append(row)
            selected_keys.add(key)
            type_counts[row["Model_Type"]] = type_counts.get(row["Model_Type"], 0) + 1
            if len(selected) >= ens_num:
                break

    for _, row in primary_pool.sort_values(["Selection_Score", "Val_Acc", "Gap"], ascending=[False, False, True]).iterrows():
        key = (row["Model_Type"], int(row["Rank"]))
        if key in selected_keys:
            continue
        if use_family_cap and type_counts.get(row["Model_Type"], 0) >= max_per_model_type:
            continue
        selected.append(row)
        selected_keys.add(key)
        type_counts[row["Model_Type"]] = type_counts.get(row["Model_Type"], 0) + 1
        if len(selected) >= ens_num:
            break

    for _, row in df.iterrows():
        if len(selected) >= ens_num:
            break
        key = (row["Model_Type"], int(row["Rank"]))
        if key in selected_keys:
            continue
        selected.append(row)
        selected_keys.add(key)

    return pd.DataFrame(selected).head(ens_num).reset_index(drop=True)


def ensemble_cv(
    x_subjects: list[np.ndarray],
    y_subjects: np.ndarray,
    candidates: pd.DataFrame,
    params_by_model: dict[str, list[dict]],
    *,
    rounds: int,
    early: int,
    output_path: Path,
    primary_metric: str = "accuracy",
) -> tuple[float, float, int, pd.DataFrame]:
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    fold_scores = []
    vote_records = []

    for fold, (train_idx, val_idx) in enumerate(skf.split(np.zeros(len(y_subjects)), y_subjects), start=1):
        x_train = np.nan_to_num(np.concatenate([x_subjects[i] for i in train_idx]))
        y_train = np.concatenate([[y_subjects[i]] * len(x_subjects[i]) for i in train_idx])
        models = []
        for _, row in candidates.iterrows():
            model_name = str(row["Model_Type"])
            params = params_by_model[model_name][int(row["Rank"]) - 1]
            models.append(fit_boosting_model(model_name, params, x_train, y_train, rounds=rounds, early=early))

        vote_sums = []
        true = []
        for subject_id in val_idx:
            votes = [subject_vote(model, x_subjects[subject_id]) for model in models]
            vote_sums.append(sum(votes))
            true.append(int(y_subjects[subject_id]))
        vote_sums_array = np.asarray(vote_sums)
        true_array = np.asarray(true)
        threshold = len(models) // 2 + 1
        preds = (vote_sums_array >= threshold).astype(int)
        fold_scores.append(binary_subject_metrics(true_array, preds)[primary_metric])
        vote_records.append({"fold": fold, "n_models": len(models), "vote_sums": vote_sums_array, "true": true_array})

    rows = []
    max_models = max(record["n_models"] for record in vote_records)
    for threshold in range(1, max_models + 1):
        scores = []
        for record in vote_records:
            if threshold <= record["n_models"]:
                preds = (record["vote_sums"] >= threshold).astype(int)
                scores.append(binary_subject_metrics(record["true"], preds)[primary_metric])
        rows.append(
            {
                "Threshold_PD_votes": threshold,
                "Primary_Metric": primary_metric,
                "Mean_CV_Acc": float(np.mean(scores)),
                "Std_CV_Acc": float(np.std(scores)),
            }
        )
    threshold_df = pd.DataFrame(rows).sort_values(["Mean_CV_Acc", "Threshold_PD_votes"], ascending=[False, False])
    threshold_df.to_csv(output_path, index=False)
    majority_threshold = max_models // 2 + 1
    return float(np.mean(fold_scores)), float(np.std(fold_scores)), majority_threshold, threshold_df
