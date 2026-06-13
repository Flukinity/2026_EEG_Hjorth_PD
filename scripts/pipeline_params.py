from __future__ import annotations

import numpy as np
from scipy.stats import loguniform, randint, uniform
from sklearn.model_selection import ParameterSampler

from pipeline_model_registry import enabled_model_types


def param_distributions(profile: str = "current") -> dict[str, dict]:
    if profile == "literature_bounded":
        profile = "bounded_mild"
    if profile == "current":
        distributions = {
            "LGBM": {
                "learning_rate": uniform(0.01, 0.055),
                "max_depth": randint(2, 5),
                "num_leaves": randint(7, 44),
                "min_child_samples": randint(10, 56),
                "subsample": uniform(0.65, 0.30),
                "subsample_freq": randint(1, 8),
                "colsample_bytree": uniform(0.50, 0.40),
                "reg_alpha": uniform(1.5, 16.5),
                "reg_lambda": uniform(1.5, 16.5),
                "verbose": [-1],
            },
            "XGB": {
                "learning_rate": uniform(0.01, 0.05),
                "max_depth": randint(2, 5),
                "min_child_weight": randint(3, 15),
                "subsample": uniform(0.60, 0.35),
                "colsample_bytree": uniform(0.50, 0.40),
                "gamma": uniform(0.1, 1.2),
                "alpha": uniform(2.0, 17.0),
                "lambda": uniform(2.0, 17.0),
                "eval_metric": ["logloss"],
            },
            "CatBoost": {
                "learning_rate": uniform(0.009, 0.046),
                "depth": randint(2, 5),
                "l2_leaf_reg": uniform(6.0, 30.0),
                "random_strength": uniform(0.8, 5.8),
                "bootstrap_type": ["Bernoulli"],
                "subsample": uniform(0.60, 0.35),
                "verbose": [0],
            },
        }
    elif profile == "mild_relax":
        distributions = {
            "LGBM": {
                "learning_rate": uniform(0.011, 0.058),
                "max_depth": randint(2, 5),
                "num_leaves": randint(8, 48),
                "min_child_samples": randint(8, 50),
                "subsample": uniform(0.64, 0.32),
                "subsample_freq": randint(1, 8),
                "colsample_bytree": uniform(0.51, 0.41),
                "reg_alpha": uniform(0.8, 13.0),
                "reg_lambda": uniform(0.8, 14.0),
                "verbose": [-1],
            },
            "XGB": {
                "learning_rate": uniform(0.011, 0.054),
                "max_depth": randint(2, 5),
                "min_child_weight": randint(3, 13),
                "subsample": uniform(0.61, 0.36),
                "colsample_bytree": uniform(0.51, 0.41),
                "gamma": uniform(0.05, 1.05),
                "alpha": uniform(1.0, 14.0),
                "lambda": uniform(1.0, 15.0),
                "eval_metric": ["logloss"],
            },
            "CatBoost": {
                "learning_rate": uniform(0.010, 0.048),
                "depth": randint(2, 5),
                "l2_leaf_reg": uniform(5.0, 24.0),
                "random_strength": uniform(0.6, 5.2),
                "bootstrap_type": ["Bernoulli"],
                "subsample": uniform(0.61, 0.36),
                "verbose": [0],
            },
        }
    elif profile == "moderate_relax":
        distributions = {
            "LGBM": {
                "learning_rate": uniform(0.012, 0.065),
                "max_depth": randint(2, 5),
                "num_leaves": randint(10, 56),
                "min_child_samples": randint(6, 42),
                "subsample": uniform(0.62, 0.35),
                "subsample_freq": randint(1, 8),
                "colsample_bytree": uniform(0.52, 0.43),
                "reg_alpha": uniform(0.3, 10.0),
                "reg_lambda": uniform(0.3, 12.0),
                "verbose": [-1],
            },
            "XGB": {
                "learning_rate": uniform(0.012, 0.058),
                "max_depth": randint(2, 5),
                "min_child_weight": randint(2, 11),
                "subsample": uniform(0.62, 0.35),
                "colsample_bytree": uniform(0.52, 0.43),
                "gamma": uniform(0.0, 0.9),
                "alpha": uniform(0.5, 11.0),
                "lambda": uniform(0.5, 12.0),
                "eval_metric": ["logloss"],
            },
            "CatBoost": {
                "learning_rate": uniform(0.010, 0.052),
                "depth": randint(2, 5),
                "l2_leaf_reg": uniform(3.0, 20.0),
                "random_strength": uniform(0.4, 4.6),
                "bootstrap_type": ["Bernoulli"],
                "subsample": uniform(0.62, 0.35),
                "verbose": [0],
            },
        }
    elif profile == "bounded_mild":
        distributions = {
            "LGBM": {
                "learning_rate": uniform(0.01, 0.065),
                "max_depth": randint(2, 6),
                "num_leaves": randint(8, 57),
                "min_child_samples": randint(8, 51),
                "subsample": uniform(0.60, 0.35),
                "subsample_freq": randint(1, 8),
                "colsample_bytree": uniform(0.50, 0.45),
                "reg_alpha": uniform(0.5, 11.5),
                "reg_lambda": uniform(0.5, 11.5),
                "verbose": [-1],
            },
            "XGB": {
                "learning_rate": uniform(0.01, 0.06),
                "max_depth": randint(2, 6),
                "min_child_weight": randint(2, 13),
                "subsample": uniform(0.60, 0.35),
                "colsample_bytree": uniform(0.50, 0.45),
                "gamma": uniform(0.0, 1.0),
                "alpha": uniform(0.5, 11.5),
                "lambda": uniform(0.5, 11.5),
                "eval_metric": ["logloss"],
            },
            "CatBoost": {
                "learning_rate": uniform(0.01, 0.055),
                "depth": randint(2, 6),
                "l2_leaf_reg": uniform(3.0, 17.0),
                "random_strength": uniform(0.4, 4.6),
                "bootstrap_type": ["Bernoulli"],
                "subsample": uniform(0.60, 0.35),
                "verbose": [0],
            },
        }
    elif profile == "all6_regularized":
        distributions = param_distributions("current")
    else:
        raise ValueError(f"Unknown parameter profile: {profile!r}")

    if profile == "all6_regularized":
        shared = {
            "RF": {
                "n_estimators": randint(300, 900),
                "max_depth": randint(2, 8),
                "min_samples_split": randint(8, 26),
                "min_samples_leaf": randint(4, 16),
                "max_features": ["sqrt", "log2", 0.20, 0.30, 0.40],
                "bootstrap": [True],
                "class_weight": ["balanced", "balanced_subsample"],
            },
            "SVM": {
                "C": uniform(0.001, 0.35),
                "kernel": ["linear", "rbf"],
                "gamma": ["scale"],
                "class_weight": ["balanced", None],
            },
            "LogReg": {
                "C": uniform(0.001, 0.80),
                "penalty": ["l2"],
                "solver": ["liblinear"],
                "class_weight": ["balanced", None],
            },
        }
    else:
        shared = {
        "LGBM": {
        },
        "XGB": {
        },
        "RF": {
            "n_estimators": randint(250, 1000),
            "max_depth": randint(3, 16),
            "min_samples_split": randint(3, 20),
            "min_samples_leaf": randint(1, 11),
            "max_features": ["sqrt", "log2", 0.25, 0.35, 0.50],
            "bootstrap": [True],
            "class_weight": ["balanced", "balanced_subsample", None],
        },
        "SVM": {
            "C": uniform(0.03, 3.0),
            "kernel": ["linear", "rbf"],
            "gamma": ["scale", "auto"],
            "class_weight": ["balanced", None],
        },
        "LogReg": {
            "C": uniform(0.02, 3.0),
            "penalty": ["l2"],
            "solver": ["liblinear"],
            "class_weight": ["balanced", None],
        },
        }
    model_wise_shared = {
        "ExtraTrees": {
            "max_depth": randint(2, 10),
            "min_samples_split": randint(4, 24),
            "min_samples_leaf": randint(2, 14),
            "max_features": ["sqrt", "log2", 0.20, 0.30, 0.40],
            "bootstrap": [False, True],
            "class_weight": ["balanced", "balanced_subsample", None],
        },
        "LDA": {
            "solver": ["lsqr"],
            "shrinkage": ["auto", *list(np.linspace(0.0, 1.0, 6))],
        },
        "GNB": {
            "var_smoothing": loguniform(1e-12, 1e-6),
        },
        "KNN": {
            "n_neighbors": randint(3, 18),
            "weights": ["uniform", "distance"],
            "metric": ["minkowski"],
            "p": [1, 2],
        },
    }
    distributions.update({name: value for name, value in shared.items() if value})
    distributions.update(model_wise_shared)
    return {name: distributions[name] for name in enabled_model_types()}


def sample_params(n_candidates: int, *, base_seed: int = 42, profile: str = "current") -> dict[str, list[dict]]:
    sampled = {}
    for seed_offset, (model_name, distribution) in enumerate(param_distributions(profile).items()):
        sampled[model_name] = list(ParameterSampler(distribution, n_iter=n_candidates, random_state=base_seed + seed_offset))
    return sampled
