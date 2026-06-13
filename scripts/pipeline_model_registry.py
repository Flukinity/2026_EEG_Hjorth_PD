from __future__ import annotations

from catboost import CatBoostClassifier
from lightgbm import LGBMClassifier
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC
from xgboost import XGBClassifier


GB3_MODEL_TYPES = ["LGBM", "XGB", "CatBoost"]
ALL6_MODEL_TYPES = ["LGBM", "XGB", "CatBoost", "RF", "SVM", "LogReg"]
MODEL_WISE_TYPES = ["LogReg", "LDA", "GNB", "KNN", "SVM", "RF", "ExtraTrees", "LGBM", "XGB", "CatBoost"]
MODEL_SET_ALIASES = {
    "gb3": GB3_MODEL_TYPES,
    "all6": ALL6_MODEL_TYPES,
    "logreg": ["LogReg"],
    "lda": ["LDA"],
    "gnb": ["GNB"],
    "knn": ["KNN"],
    "svm": ["SVM"],
    "rf": ["RF"],
    "extratrees": ["ExtraTrees"],
    "lgbm": ["LGBM"],
    "xgb": ["XGB"],
    "catboost": ["CatBoost"],
}
ENABLED_MODEL_TYPES = GB3_MODEL_TYPES.copy()


def set_enabled_models(model_set: str) -> None:
    global ENABLED_MODEL_TYPES
    try:
        ENABLED_MODEL_TYPES = MODEL_SET_ALIASES[model_set].copy()
    except KeyError as exc:
        raise ValueError(f"Unknown model set: {model_set!r}") from exc


def enabled_model_types() -> list[str]:
    return ENABLED_MODEL_TYPES.copy()


def supported_model_sets() -> list[str]:
    return list(MODEL_SET_ALIASES)


def models_without_native_importance() -> set[str]:
    return {"GNB", "KNN"}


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
        "ExtraTrees": lambda: ExtraTreesClassifier(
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
        "LDA": lambda: make_pipeline(
            StandardScaler(),
            LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto"),
        ),
    }
    unsupported = [name for name in ENABLED_MODEL_TYPES if name in models_without_native_importance()]
    if unsupported:
        raise ValueError(
            "Native feature-importance selection is not supported for "
            f"{unsupported}. Use a bounded train-CV feature-setting grid instead."
        )
    return {name: templates[name] for name in ENABLED_MODEL_TYPES}
