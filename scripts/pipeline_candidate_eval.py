from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold

from eeg_pd_hjorth.evaluation import binary_subject_metrics
from pipeline_model_helpers import subject_vote
from pipeline_training import fit_boosting_model


def candidate_selection_score(
    *,
    train_acc: float,
    val_acc: float,
    val_std: float,
    gap: float,
    overfit_penalty_weight: float,
    selection_rule: str,
    min_val_acc: float,
    max_gap: float,
    min_train_acc: float,
    gap_scale: float,
    val_std_scale: float,
) -> tuple[float, bool]:
    additive = val_acc - overfit_penalty_weight * max(gap, 0)
    passed_gates = val_acc >= min_val_acc and gap <= max_gap and train_acc >= min_train_acc

    if selection_rule == "additive_current":
        return additive, passed_gates
    if selection_rule == "gate_additive":
        return (additive if passed_gates else -999.0 + additive), passed_gates
    if selection_rule == "multiplicative":
        safe_gap_scale = max(float(gap_scale), 1e-12)
        safe_std_scale = max(float(val_std_scale), 1e-12)
        gap_factor = max(0.0, 1.0 - min(max(gap, 0.0) / safe_gap_scale, 1.0))
        stability_factor = max(0.0, 1.0 - min(max(val_std, 0.0) / safe_std_scale, 1.0))
        return val_acc * gap_factor * stability_factor, passed_gates
    if selection_rule == "gate_ba_parsimony":
        return (val_acc if passed_gates else -999.0 + val_acc), passed_gates
    raise ValueError(f"Unknown candidate selection rule: {selection_rule!r}")


def model_complexity_rank(model_name: str) -> int:
    ranks = {
        "GNB": 1,
        "LDA": 2,
        "LogReg": 3,
        "KNN": 4,
        "SVM": 5,
        "RF": 6,
        "ExtraTrees": 7,
        "LGBM": 8,
        "XGB": 9,
        "CatBoost": 10,
    }
    return ranks.get(str(model_name), 99)


def evaluate_candidates(
    x_subjects: list[np.ndarray],
    y_subjects: np.ndarray,
    params_by_model: dict[str, list[dict]],
    *,
    output_path: Path,
    rounds: int,
    early: int,
    overfit_penalty_weight: float,
    selection_rule: str = "additive_current",
    min_val_acc: float = 0.0,
    max_gap: float = 1.0,
    min_train_acc: float = 0.0,
    gap_scale: float = 0.30,
    val_std_scale: float = 0.20,
    primary_metric: str = "accuracy",
) -> pd.DataFrame:
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    rows = []

    for model_name, param_list in params_by_model.items():
        print(f"Evaluate candidates: {model_name}")
        for rank, params in enumerate(param_list, start=1):
            val_scores = []
            train_subject_scores = []
            val_accuracy_scores = []
            train_accuracy_scores = []
            val_balanced_scores = []
            train_balanced_scores = []
            train_segment_scores = []
            for train_idx, val_idx in skf.split(np.zeros(len(y_subjects)), y_subjects):
                x_train = np.nan_to_num(np.concatenate([x_subjects[i] for i in train_idx]))
                y_train = np.concatenate([[y_subjects[i]] * len(x_subjects[i]) for i in train_idx])
                model = fit_boosting_model(model_name, params, x_train, y_train, rounds=rounds, early=early)

                train_segment_metrics = binary_subject_metrics(y_train, model.predict(x_train))
                train_segment_scores.append(train_segment_metrics["accuracy"])
                train_preds = [subject_vote(model, x_subjects[i]) for i in train_idx]
                val_preds = [subject_vote(model, x_subjects[i]) for i in val_idx]
                train_metrics = binary_subject_metrics(y_subjects[train_idx], train_preds)
                val_metrics = binary_subject_metrics(y_subjects[val_idx], val_preds)
                train_subject_scores.append(train_metrics[primary_metric])
                val_scores.append(val_metrics[primary_metric])
                train_accuracy_scores.append(train_metrics["accuracy"])
                val_accuracy_scores.append(val_metrics["accuracy"])
                train_balanced_scores.append(train_metrics["balanced_accuracy"])
                val_balanced_scores.append(val_metrics["balanced_accuracy"])

            train_acc = float(np.mean(train_subject_scores))
            val_acc = float(np.mean(val_scores))
            val_std = float(np.std(val_scores))
            gap = train_acc - val_acc
            selection_score, passed_gates = candidate_selection_score(
                train_acc=train_acc,
                val_acc=val_acc,
                val_std=val_std,
                gap=gap,
                overfit_penalty_weight=overfit_penalty_weight,
                selection_rule=selection_rule,
                min_val_acc=min_val_acc,
                max_gap=max_gap,
                min_train_acc=min_train_acc,
                gap_scale=gap_scale,
                val_std_scale=val_std_scale,
            )
            rows.append(
                {
                    "Model_Type": model_name,
                    "Rank": rank,
                    "Primary_Metric": primary_metric,
                    "Selection_Rule": selection_rule,
                    "Selection_Score": selection_score,
                    "Candidate_Passed_Gates": bool(passed_gates),
                    "Train_Acc": train_acc,
                    "Val_Acc": val_acc,
                    "Train_Accuracy": float(np.mean(train_accuracy_scores)),
                    "Val_Accuracy": float(np.mean(val_accuracy_scores)),
                    "Train_Balanced_Acc": float(np.mean(train_balanced_scores)),
                    "Val_Balanced_Acc": float(np.mean(val_balanced_scores)),
                    "Val_Std": val_std,
                    "Gap": gap,
                    "Segment_Train_Acc": float(np.mean(train_segment_scores)),
                    "Params": repr(params),
                }
            )

    df = pd.DataFrame(rows).sort_values(["Selection_Score", "Val_Acc", "Gap"], ascending=[False, False, True])
    if not df.empty:
        df["Model_Complexity_Rank"] = df["Model_Type"].map(model_complexity_rank).astype(int)
        df["N_Features"] = int(x_subjects[0].shape[1]) if x_subjects and np.asarray(x_subjects[0]).ndim == 2 else np.nan
    if selection_rule == "gate_ba_parsimony" and not df.empty:
        df = df.sort_values(
            [
                "Candidate_Passed_Gates",
                "Val_Acc",
                "Gap",
                "Val_Std",
                "N_Features",
                "Model_Complexity_Rank",
            ],
            ascending=[False, False, True, True, True, True],
        )
    else:
        df = df.sort_values(["Selection_Score", "Val_Acc", "Gap"], ascending=[False, False, True])
    df.to_csv(output_path, index=False)
    return df
