from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold


def subject_labels(n_pd: int, n_hc: int) -> np.ndarray:
    return np.array([1] * n_pd + [0] * n_hc)


def segment_arrays(subject_features: Sequence[np.ndarray], y_subjects: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    x = np.nan_to_num(np.concatenate(subject_features, axis=0))
    y = np.concatenate([[y_subjects[i]] * len(subject_features[i]) for i in range(len(subject_features))])
    groups = np.concatenate([[i] * len(subject_features[i]) for i in range(len(subject_features))])
    return x, y, groups


def subject_vote_from_segment_predictions(segment_predictions: np.ndarray, threshold: float = 0.5) -> int:
    return int(np.mean(segment_predictions) > threshold)


def subject_vote_from_proba(probabilities: np.ndarray, threshold: float = 0.5) -> int:
    if probabilities.ndim == 2:
        probabilities = probabilities[:, 1]
    return int(np.mean(probabilities) > threshold)


def binary_subject_metrics(y_true: Sequence[int], y_pred: Sequence[int]) -> dict[str, float]:
    """Return subject-level binary metrics with PD encoded as 1 and HC as 0."""

    y_true_arr = np.asarray(y_true, dtype=int)
    y_pred_arr = np.asarray(y_pred, dtype=int)
    pd_mask = y_true_arr == 1
    hc_mask = y_true_arr == 0
    sensitivity = float(np.mean(y_pred_arr[pd_mask] == 1)) if np.any(pd_mask) else 0.0
    specificity = float(np.mean(y_pred_arr[hc_mask] == 0)) if np.any(hc_mask) else 0.0
    return {
        "accuracy": float(accuracy_score(y_true_arr, y_pred_arr)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true_arr, y_pred_arr)),
        "sensitivity_pd": sensitivity,
        "specificity_hc": specificity,
        "f1": float(f1_score(y_true_arr, y_pred_arr, zero_division=0)),
    }


def metric_value(y_true: Sequence[int], y_pred: Sequence[int], metric: str) -> float:
    metrics = binary_subject_metrics(y_true, y_pred)
    if metric not in metrics:
        raise ValueError(f"Unknown metric {metric!r}. Available: {sorted(metrics)}")
    return metrics[metric]


def subject_cv_score(
    model_factory,
    subject_features: Sequence[np.ndarray],
    y_subjects: np.ndarray,
    *,
    n_splits: int = 9,
    random_state: int = 42,
    metric: str = "accuracy",
) -> float:
    """Evaluate a model with subject-level voting and stratified subject folds."""

    skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=random_state)
    scores: list[float] = []
    for train_idx, val_idx in skf.split(np.zeros(len(y_subjects)), y_subjects):
        x_train = np.nan_to_num(np.concatenate([subject_features[i] for i in train_idx], axis=0))
        y_train = np.concatenate([[y_subjects[i]] * len(subject_features[i]) for i in train_idx])

        model = model_factory()
        model.fit(x_train, y_train)

        preds = []
        for i in val_idx:
            x_val = np.nan_to_num(subject_features[i])
            if hasattr(model, "predict_proba"):
                preds.append(subject_vote_from_proba(model.predict_proba(x_val)))
            else:
                preds.append(subject_vote_from_segment_predictions(model.predict(x_val)))
        scores.append(metric_value(y_subjects[val_idx], preds, metric))
    return float(np.mean(scores))
