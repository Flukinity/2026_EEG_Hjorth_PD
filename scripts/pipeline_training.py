from __future__ import annotations

import copy

import lightgbm as lgb
import numpy as np
from catboost import CatBoostClassifier
from lightgbm import LGBMClassifier
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from xgboost import XGBClassifier


def fit_boosting_model(model_name: str, params: dict, x_train: np.ndarray, y_train: np.ndarray, *, rounds: int, early: int):
    clean = copy.deepcopy(params)
    clean.pop("verbose", None)
    clean.pop("iterations", None)
    clean.pop("random_state", None)
    clean.pop("early_stopping_rounds", None)

    try:
        x_t, x_v, y_t, y_v = train_test_split(x_train, y_train, test_size=0.20, stratify=y_train, random_state=42)
    except ValueError:
        x_t, x_v, y_t, y_v = train_test_split(x_train, y_train, test_size=0.20, random_state=42)

    if model_name == "LGBM":
        clean.pop("n_estimators", None)
        model = LGBMClassifier(**clean, n_estimators=rounds, random_state=42, verbose=-1)
        model.fit(
            x_t,
            y_t,
            eval_set=[(x_v, y_v)],
            callbacks=[lgb.early_stopping(stopping_rounds=early, verbose=False), lgb.log_evaluation(period=0)],
        )
        return model
    if model_name == "XGB":
        clean.pop("n_estimators", None)
        model = XGBClassifier(**clean, n_estimators=rounds, early_stopping_rounds=early, random_state=42)
        model.fit(x_t, y_t, eval_set=[(x_v, y_v)], verbose=False)
        return model
    if model_name == "CatBoost":
        clean.pop("n_estimators", None)
        model = CatBoostClassifier(**clean, iterations=rounds, early_stopping_rounds=early, random_state=42, verbose=0)
        model.fit(x_t, y_t, eval_set=(x_v, y_v))
        return model
    if model_name == "RF":
        model = RandomForestClassifier(**clean, random_state=42, n_jobs=-1)
        model.fit(x_train, y_train)
        return model
    if model_name == "ExtraTrees":
        model = ExtraTreesClassifier(**clean, random_state=42, n_jobs=-1)
        model.fit(x_train, y_train)
        return model
    if model_name == "SVM":
        model = make_pipeline(StandardScaler(), SVC(**clean, probability=False, random_state=42))
        model.fit(x_train, y_train)
        return model
    if model_name == "LogReg":
        model = make_pipeline(
            StandardScaler(),
            LogisticRegression(**clean, random_state=42, max_iter=2000),
        )
        model.fit(x_train, y_train)
        return model
    if model_name == "LDA":
        model = make_pipeline(StandardScaler(), LinearDiscriminantAnalysis(**clean))
        model.fit(x_train, y_train)
        return model
    if model_name == "GNB":
        model = make_pipeline(StandardScaler(), GaussianNB(**clean))
        model.fit(x_train, y_train)
        return model
    if model_name == "KNN":
        model = make_pipeline(StandardScaler(), KNeighborsClassifier(**clean))
        model.fit(x_train, y_train)
        return model
    raise ValueError(f"Unknown model: {model_name}")
