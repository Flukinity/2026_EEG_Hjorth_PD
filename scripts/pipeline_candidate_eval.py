from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score
from sklearn.model_selection import StratifiedKFold

from pipeline_model_helpers import subject_vote
from pipeline_training import fit_boosting_model


def evaluate_candidates(
    x_subjects: list[np.ndarray],
    y_subjects: np.ndarray,
    params_by_model: dict[str, list[dict]],
    *,
    output_path: Path,
    rounds: int,
    early: int,
    overfit_penalty_weight: float,
) -> pd.DataFrame:
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    rows = []

    for model_name, param_list in params_by_model.items():
        print(f"Evaluate candidates: {model_name}")
        for rank, params in enumerate(param_list, start=1):
            val_scores = []
            train_subject_scores = []
            train_segment_scores = []
            for train_idx, val_idx in skf.split(np.zeros(len(y_subjects)), y_subjects):
                x_train = np.nan_to_num(np.concatenate([x_subjects[i] for i in train_idx]))
                y_train = np.concatenate([[y_subjects[i]] * len(x_subjects[i]) for i in train_idx])
                model = fit_boosting_model(model_name, params, x_train, y_train, rounds=rounds, early=early)

                train_segment_scores.append(accuracy_score(y_train, model.predict(x_train)))
                train_preds = [subject_vote(model, x_subjects[i]) for i in train_idx]
                val_preds = [subject_vote(model, x_subjects[i]) for i in val_idx]
                train_subject_scores.append(accuracy_score(y_subjects[train_idx], train_preds))
                val_scores.append(accuracy_score(y_subjects[val_idx], val_preds))

            train_acc = float(np.mean(train_subject_scores))
            val_acc = float(np.mean(val_scores))
            gap = train_acc - val_acc
            rows.append(
                {
                    "Model_Type": model_name,
                    "Rank": rank,
                    "Selection_Score": val_acc - overfit_penalty_weight * max(gap, 0),
                    "Train_Acc": train_acc,
                    "Val_Acc": val_acc,
                    "Gap": gap,
                    "Segment_Train_Acc": float(np.mean(train_segment_scores)),
                    "Params": repr(params),
                }
            )

    df = pd.DataFrame(rows).sort_values(["Selection_Score", "Val_Acc", "Gap"], ascending=[False, False, True])
    df.to_csv(output_path, index=False)
    return df
