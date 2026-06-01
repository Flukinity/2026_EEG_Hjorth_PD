from __future__ import annotations

import numpy as np


def subject_vote(model, subject_features: np.ndarray) -> int:
    pred = model.predict(np.nan_to_num(subject_features))
    return int(np.mean(pred) > 0.5)


def extract_feature_importance(model) -> np.ndarray:
    if hasattr(model, "named_steps"):
        model = list(model.named_steps.values())[-1]
    if hasattr(model, "feature_importances_"):
        return np.asarray(model.feature_importances_)
    if hasattr(model, "coef_"):
        return np.abs(np.asarray(model.coef_[0]))
    raise ValueError(f"Cannot extract feature importances from {type(model).__name__}")
