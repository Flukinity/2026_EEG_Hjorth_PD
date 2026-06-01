from __future__ import annotations

from catboost import CatBoostClassifier
from lightgbm import LGBMClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from xgboost import XGBClassifier


GB3_MODEL_TYPES = ["LGBM", "XGB", "CatBoost"]
ALL6_MODEL_TYPES = ["LGBM", "XGB", "CatBoost", "RF", "SVM", "LogReg"]
ENABLED_MODEL_TYPES = GB3_MODEL_TYPES.copy()


def set_enabled_models(model_set: str) -> None:
    global ENABLED_MODEL_TYPES
    if model_set == "gb3":
        ENABLED_MODEL_TYPES = GB3_MODEL_TYPES.copy()
    elif model_set == "all6":
        ENABLED_MODEL_TYPES = ALL6_MODEL_TYPES.copy()
    else:
        raise ValueError(f"Unknown model set: {model_set!r}")


def enabled_model_types() -> list[str]:
    return ENABLED_MODEL_TYPES.copy()


def model_templates_for_importance() -> dict[str, object]:
    templates = {
        "LGBM": lambda: LGBMClassifier(n_estimators=100, random_state=42, verbose=-1, n_jobs=-1),
        "XGB": lambda: XGBClassifier(n_estimators=100, random_state=42, eval_metric="logloss", n_jobs=-1),
        "CatBoost": lambda: CatBoostClassifier(n_estimators=100, random_state=42, verbose=0, thread_count=-1),
        "RF": lambda: RandomForestClassifier(
            n_estimators=200,
            max_depth=8,
            min_samples_leaf=3,
            max_features="sqrt",
            random_state=42,
            n_jobs=-1,
        ),
        "SVM": lambda: make_pipeline(
            StandardScaler(),
            LinearSVC(C=0.2, penalty="l2", dual="auto", class_weight="balanced", random_state=42, max_iter=5000),
        ),
        "LogReg": lambda: make_pipeline(
            StandardScaler(),
            LogisticRegression(C=0.3, solver="liblinear", class_weight="balanced", random_state=42, max_iter=2000),
        ),
    }
    return {name: templates[name] for name in ENABLED_MODEL_TYPES}
