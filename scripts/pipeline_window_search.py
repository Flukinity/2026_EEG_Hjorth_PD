from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from eeg_pd_hjorth.evaluation import binary_subject_metrics
from pipeline_features import make_subject_table
from pipeline_model_registry import model_templates_for_importance


def step1_window_search(
    feature_db: dict,
    y_train_subjects: np.ndarray,
    *,
    output_path: Path,
    step_gap_penalty_weight: float = 0.35,
    segment_count_penalty_weight: float = 0.02,
    use_subject_aggregates: bool = False,
    primary_metric: str = "accuracy",
) -> tuple[pd.DataFrame, pd.Series]:
    configs = [key for key in feature_db if key != "common_channels"]
    n_subjects = len(y_train_subjects)
    n_splits = min(9, int(np.bincount(y_train_subjects).min()))
    sgkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=42)

    rows = []
    templates = model_templates_for_importance()
    print(f"Step 1: {len(configs)} configs x {len(templates)} models")
    for config in configs:
        jim_data = feature_db[config]["jim"]
        if use_subject_aggregates:
            x_all = make_subject_table(jim_data)
            y_all = y_train_subjects
            groups = np.arange(n_subjects)
        else:
            x_all = np.nan_to_num(np.concatenate(jim_data, axis=0))
            y_all = np.concatenate([[y_train_subjects[i]] * len(jim_data[i]) for i in range(n_subjects)])
            groups = np.concatenate([[i] * len(jim_data[i]) for i in range(n_subjects)])
        mean_segments = float(np.mean([len(subject) for subject in jim_data]))

        for model_name, factory in templates.items():
            print(f"  Step 1 {config}: {model_name}", flush=True)
            cv_scores = []
            train_scores = []
            cv_accuracy_scores = []
            train_accuracy_scores = []
            cv_balanced_scores = []
            train_balanced_scores = []
            for train_idx, val_idx in sgkf.split(x_all, y_all, groups=groups):
                model = factory().fit(x_all[train_idx], y_all[train_idx])

                if use_subject_aggregates:
                    train_true = y_all[train_idx]
                    train_preds = model.predict(x_all[train_idx])
                    val_true = y_all[val_idx]
                    val_preds = model.predict(x_all[val_idx])
                else:
                    train_groups = groups[train_idx]
                    train_preds = []
                    train_true = []
                    for subject_id in np.unique(train_groups):
                        mask = train_groups == subject_id
                        train_preds.append(1 if np.mean(model.predict(x_all[train_idx][mask])) > 0.5 else 0)
                        train_true.append(y_all[train_idx][mask][0])
                    train_scores.append(accuracy_score(train_true, train_preds))

                    val_groups = groups[val_idx]
                    val_preds = []
                    val_true = []
                    for subject_id in np.unique(val_groups):
                        mask = val_groups == subject_id
                        val_preds.append(1 if np.mean(model.predict(x_all[val_idx][mask])) > 0.5 else 0)
                        val_true.append(y_all[val_idx][mask][0])

                train_metrics = binary_subject_metrics(train_true, train_preds)
                val_metrics = binary_subject_metrics(val_true, val_preds)
                train_scores.append(train_metrics[primary_metric])
                cv_scores.append(val_metrics[primary_metric])
                train_accuracy_scores.append(train_metrics["accuracy"])
                cv_accuracy_scores.append(val_metrics["accuracy"])
                train_balanced_scores.append(train_metrics["balanced_accuracy"])
                cv_balanced_scores.append(val_metrics["balanced_accuracy"])

            avg_cv = float(np.mean(cv_scores))
            avg_train = float(np.mean(train_scores))
            avg_cv_accuracy = float(np.mean(cv_accuracy_scores))
            avg_train_accuracy = float(np.mean(train_accuracy_scores))
            avg_cv_balanced = float(np.mean(cv_balanced_scores))
            avg_train_balanced = float(np.mean(train_balanced_scores))
            gap = avg_train - avg_cv
            segment_penalty = np.log1p(mean_segments) / 10.0
            score = avg_cv - step_gap_penalty_weight * max(gap, 0) - segment_count_penalty_weight * segment_penalty
            window = float(config.split("_")[0][1:])
            step = float(config.split("_")[1][1:])
            rows.append(
                {
                    "Config": config,
                    "Window": window,
                    "Step": step,
                    "Overlap_Ratio": 1.0 - (step / window),
                    "Mean_Segments_Per_Subject": mean_segments,
                    "Model": model_name,
                    "Primary_Metric": primary_metric,
                    "Train_Acc": avg_train,
                    "Avg_CV_Acc": avg_cv,
                    "Train_Accuracy": avg_train_accuracy,
                    "Avg_CV_Accuracy": avg_cv_accuracy,
                    "Train_Balanced_Acc": avg_train_balanced,
                    "Avg_CV_Balanced_Acc": avg_cv_balanced,
                    "Gap": gap,
                    "Selection_Score": score,
                }
            )

    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False)
    summary = (
        df.groupby(["Config", "Window", "Step"])
        .agg(
            Avg_CV_Acc=("Avg_CV_Acc", "mean"),
            Train_Acc=("Train_Acc", "mean"),
            Avg_CV_Accuracy=("Avg_CV_Accuracy", "mean"),
            Train_Accuracy=("Train_Accuracy", "mean"),
            Avg_CV_Balanced_Acc=("Avg_CV_Balanced_Acc", "mean"),
            Train_Balanced_Acc=("Train_Balanced_Acc", "mean"),
            Gap=("Gap", "mean"),
            Selection_Score=("Selection_Score", "mean"),
            Mean_Segments_Per_Subject=("Mean_Segments_Per_Subject", "mean"),
        )
        .reset_index()
        .sort_values(["Selection_Score", "Avg_CV_Acc", "Gap"], ascending=[False, False, True])
    )
    return df, summary.iloc[0]
