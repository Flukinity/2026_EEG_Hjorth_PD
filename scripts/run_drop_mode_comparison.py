from __future__ import annotations

import argparse
import copy
import json
import os
import pickle
import sys
import warnings
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/matplotlib")

import lightgbm as lgb
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from lightgbm import LGBMClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from scipy.stats import randint, uniform
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import ParameterSampler, StratifiedGroupKFold, StratifiedKFold, train_test_split
from sklearn.preprocessing import MinMaxScaler
from sklearn.svm import LinearSVC, SVC
from xgboost import XGBClassifier

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from eeg_pd_hjorth.payload import label_to_binary, normalize_payload

warnings.filterwarnings("ignore")
warnings.filterwarnings("ignore", message=".*sklearn.utils.parallel.delayed.*")
warnings.filterwarnings("ignore", message="X does not have valid feature names.*")

DROP_CHANNEL_PRESETS = {
    "none": [],
    "drop4": [44, 38, 6, 17],
    "drop6": [44, 38, 6, 17, 12, 43],
    "drop7": [44, 38, 6, 17, 12, 43, 5],
    "drop8": [44, 38, 6, 17, 12, 43, 5, 32],
}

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


def format_seconds_for_key(value: float) -> str:
    value = float(value)
    return str(int(value)) if value.is_integer() else str(value).rstrip("0").rstrip(".")


def make_config_key(window_sec: float, step_sec: float) -> str:
    return f"w{format_seconds_for_key(window_sec)}_s{format_seconds_for_key(step_sec)}"


def parse_list(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]


def parse_manual_band_k(value: str) -> dict[str, int]:
    if not value.strip():
        return {}
    parsed: dict[str, int] = {}
    for part in value.split(","):
        if not part.strip():
            continue
        if ":" not in part:
            raise ValueError(f"manual band spec must look like drop7:3, got {part!r}")
        mode, count = part.split(":", 1)
        parsed[mode.strip()] = int(count.strip())
    return parsed


def parse_config_overrides(value: str) -> dict[str, str]:
    if not value.strip():
        return {}
    parsed: dict[str, str] = {}
    for part in value.split(","):
        if not part.strip():
            continue
        if ":" not in part:
            raise ValueError(f"config override must look like drop7:w60_s15, got {part!r}")
        mode, config = part.split(":", 1)
        parsed[mode.strip()] = config.strip()
    return parsed


def parse_int_list(value: str) -> list[int]:
    if not value.strip():
        return []
    return [int(part.strip()) for part in value.split(",") if part.strip()]


def load_pickle(path: Path):
    with path.open("rb") as f:
        return pickle.load(f)


def save_pickle(value, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        pickle.dump(value, f)


def experiment_tag(base_tag: str, drop_mode: str, run_tag: str) -> str:
    tag = base_tag if drop_mode == "none" else f"{base_tag}_{drop_mode}"
    return f"{tag}_{run_tag}" if run_tag else tag


def infer_layout(feature_db: dict, config_key: str) -> tuple[int, int, int]:
    n_channels = len(feature_db["common_channels"])
    feature_dim = feature_db[config_key]["jim"][0].shape[1]
    if feature_dim % (n_channels * 3) != 0:
        raise ValueError(f"Feature layout mismatch: feature_dim={feature_dim}, channels={n_channels}")
    n_bands = feature_dim // (n_channels * 3)
    return n_bands, n_channels, feature_dim


def band_names(n_bands: int) -> list[str]:
    return [f"{2 * i}-{2 * i + 2}Hz" for i in range(n_bands)]


def channel_names(n_channels: int) -> list[str]:
    return [f"Channel_{i + 1}" for i in range(n_channels)]


def drop_channels_from_feature_db(base_db: dict, drop_indices: list[int]) -> dict:
    if not drop_indices:
        return copy.deepcopy(base_db)

    first_config = next(key for key in base_db if key != "common_channels")
    n_bands, n_channels, _ = infer_layout(base_db, first_config)
    drop_indices = sorted(set(int(idx) for idx in drop_indices))
    if drop_indices and (min(drop_indices) < 0 or max(drop_indices) >= n_channels):
        raise IndexError(f"Drop indices {drop_indices} are out of range for {n_channels} channels")

    keep_indices = [idx for idx in range(n_channels) if idx not in drop_indices]
    out = {"common_channels": [base_db["common_channels"][idx] for idx in keep_indices]}

    for config_key, payload in base_db.items():
        if config_key == "common_channels":
            continue
        out[config_key] = {}
        for split in ["jim", "iowa"]:
            filtered_subjects = []
            for subject in payload[split]:
                reshaped = subject.reshape(subject.shape[0], n_bands, n_channels, 3)
                filtered_subjects.append(reshaped[:, :, keep_indices, :].reshape(subject.shape[0], -1))
            out[config_key][split] = filtered_subjects
    return out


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


def step1_window_search(
    feature_db: dict,
    y_train_subjects: np.ndarray,
    *,
    output_path: Path,
    step_gap_penalty_weight: float = 0.35,
    segment_count_penalty_weight: float = 0.02,
    use_subject_aggregates: bool = False,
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
            for train_idx, val_idx in sgkf.split(x_all, y_all, groups=groups):
                model = factory().fit(x_all[train_idx], y_all[train_idx])

                if use_subject_aggregates:
                    train_scores.append(accuracy_score(y_all[train_idx], model.predict(x_all[train_idx])))
                    cv_scores.append(accuracy_score(y_all[val_idx], model.predict(x_all[val_idx])))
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
                    cv_scores.append(accuracy_score(val_true, val_preds))

            avg_cv = float(np.mean(cv_scores))
            avg_train = float(np.mean(train_scores))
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
                    "Train_Acc": avg_train,
                    "Avg_CV_Acc": avg_cv,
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
            Gap=("Gap", "mean"),
            Selection_Score=("Selection_Score", "mean"),
            Mean_Segments_Per_Subject=("Mean_Segments_Per_Subject", "mean"),
        )
        .reset_index()
        .sort_values(["Selection_Score", "Avg_CV_Acc", "Gap"], ascending=[False, False, True])
    )
    return df, summary.iloc[0]


def extract_feature_importance(model) -> np.ndarray:
    if hasattr(model, "named_steps"):
        model = list(model.named_steps.values())[-1]
    if hasattr(model, "feature_importances_"):
        return np.asarray(model.feature_importances_)
    if hasattr(model, "coef_"):
        return np.abs(np.asarray(model.coef_[0]))
    raise ValueError(f"Cannot extract feature importances from {type(model).__name__}")


def channel_importance(
    feature_db: dict,
    config_key: str,
    y_train_subjects: np.ndarray,
    *,
    output_path: Path,
    refined_output_path: Path,
    selection_mode: str = "cumulative",
    cumulative_threshold: float = 0.80,
    top_n: int = 30,
    min_n: int = 1,
    use_subject_aggregates: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame, list[str], float]:
    jim_data = feature_db[config_key]["jim"]
    n_bands, n_channels, _ = infer_layout(feature_db, config_key)
    n_subjects = len(y_train_subjects)
    if use_subject_aggregates:
        x_all = make_subject_table(jim_data)
        y_all = y_train_subjects
        groups = np.arange(n_subjects)
    else:
        x_all = np.nan_to_num(np.concatenate(jim_data, axis=0))
        y_all = np.concatenate([[y_train_subjects[i]] * len(jim_data[i]) for i in range(n_subjects)])
        groups = np.concatenate([[i] * len(jim_data[i]) for i in range(n_subjects)])

    n_splits = min(9, int(np.bincount(y_train_subjects).min()))
    gkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=42)
    all_importances = {}

    for model_name, factory in model_templates_for_importance().items():
        fold_values = []
        for train_idx, _ in gkf.split(x_all, y_all, groups=groups):
            model = factory().fit(x_all[train_idx], y_all[train_idx])
            feature_importance = extract_feature_importance(model)
            channel_values = np.zeros(n_channels)
            for channel_idx in range(n_channels):
                for band_idx in range(n_bands):
                    start = band_idx * (n_channels * 3) + channel_idx * 3
                    channel_values[channel_idx] += float(np.sum(feature_importance[start : start + 3]))
            fold_values.append(channel_values)
        all_importances[model_name] = np.mean(fold_values, axis=0)

    df = pd.DataFrame(all_importances, index=channel_names(n_channels))
    df["Overall_Avg"] = df.mean(axis=1)
    df = df.sort_values("Overall_Avg", ascending=False)
    df.to_csv(output_path)

    raw = df.drop(columns=["Overall_Avg"], errors="ignore")
    normalized = pd.DataFrame(MinMaxScaler().fit_transform(raw), columns=raw.columns, index=raw.index)
    normalized["Weighted_Rank_Score"] = normalized.sum(axis=1)
    refined = normalized.sort_values("Weighted_Rank_Score", ascending=False)
    refined.to_csv(refined_output_path)

    n_selected, reached = select_channel_count(
        refined["Weighted_Rank_Score"].to_numpy(dtype=float),
        mode=selection_mode,
        cumulative_threshold=cumulative_threshold,
        top_n=top_n,
        min_n=min_n,
    )
    selected = refined.index[:n_selected].tolist()
    return df, refined, selected, reached


def select_channel_count(
    scores: np.ndarray,
    *,
    mode: str,
    cumulative_threshold: float,
    top_n: int,
    min_n: int,
) -> tuple[int, float]:
    scores = np.asarray(scores, dtype=float)
    n = len(scores)
    if n == 0:
        raise ValueError("Cannot select channels from an empty importance table")

    min_n = max(1, min(int(min_n), n))
    top_n = max(1, min(int(top_n), n))
    total = float(scores.sum())
    cumulative = np.cumsum(scores) / total if total > 0 else np.linspace(1 / n, 1, n)

    if mode == "cumulative":
        threshold = max(0.0, min(float(cumulative_threshold), 1.0))
        selected = int(np.searchsorted(cumulative, threshold) + 1)
    elif mode == "topn":
        selected = top_n
    elif mode == "elbow_score":
        selected = curve_elbow_count(scores, min_n=min_n)
    elif mode == "elbow_cumulative":
        selected = curve_elbow_count(cumulative, min_n=min_n)
    elif mode == "elbow_logscore":
        selected = curve_elbow_count(np.log1p(np.maximum(scores, 0.0)), min_n=min_n)
    elif mode == "elbow_second_derivative":
        selected = second_derivative_elbow_count(scores, min_n=min_n)
    elif mode == "elbow_min10":
        selected = curve_elbow_count(scores, min_n=max(min_n, min(10, n)))
    else:
        raise ValueError(f"Unknown channel selection mode: {mode!r}")

    selected = max(min_n, min(int(selected), n))
    return selected, float(cumulative[selected - 1])


def curve_elbow_count(values: np.ndarray, *, min_n: int) -> int:
    values = np.asarray(values, dtype=float)
    n = len(values)
    if n <= min_n:
        return n
    if np.allclose(values, values[0]):
        return min_n

    x = np.linspace(0.0, 1.0, n)
    y = (values - values.min()) / (values.max() - values.min() + 1e-12)
    start = np.array([x[0], y[0]])
    end = np.array([x[-1], y[-1]])
    line = end - start
    line_norm = np.linalg.norm(line)
    if line_norm == 0:
        return min_n

    points = np.column_stack([x, y])
    rel = points - start
    distances = np.abs(line[0] * rel[:, 1] - line[1] * rel[:, 0]) / line_norm
    elbow_idx = int(np.argmax(distances))
    return max(min_n, min(elbow_idx + 1, n))


def second_derivative_elbow_count(values: np.ndarray, *, min_n: int) -> int:
    values = np.asarray(values, dtype=float)
    n = len(values)
    if n <= min_n or n < 3:
        return min(n, min_n)
    if np.allclose(values, values[0]):
        return min_n

    y = (values - values.min()) / (values.max() - values.min() + 1e-12)
    second = np.diff(y, n=2)
    elbow_idx = int(np.argmax(np.abs(second)) + 2)
    return max(min_n, min(elbow_idx, n))


def filter_by_channels(data_list: list[np.ndarray], channel_indices: list[int], n_bands: int, n_channels: int) -> list[np.ndarray]:
    filtered = []
    for subject in data_list:
        reshaped = subject.reshape(subject.shape[0], n_bands, n_channels, 3)
        subset = reshaped[:, :, channel_indices, :]
        filtered.append(subset.reshape(subject.shape[0], -1))
    return filtered


def band_importance(
    feature_db: dict,
    config_key: str,
    y_train_subjects: np.ndarray,
    selected_channels: list[str],
    *,
    output_path: Path,
    summary_output_path: Path,
    min_bands: int,
    use_subject_aggregates: bool = False,
) -> tuple[pd.DataFrame, list[str], int]:
    jim_data = feature_db[config_key]["jim"]
    n_bands, n_channels, _ = infer_layout(feature_db, config_key)
    all_channels = channel_names(n_channels)
    selected_indices = sorted(all_channels.index(channel) for channel in selected_channels)
    filtered = filter_by_channels(jim_data, selected_indices, n_bands, n_channels)
    n_selected_channels = len(selected_indices)

    if use_subject_aggregates:
        x_all = make_subject_table(filtered)
        y_all = y_train_subjects
        groups = np.arange(len(y_train_subjects))
    else:
        x_all = np.nan_to_num(np.concatenate(filtered, axis=0))
        y_all = np.concatenate([[y_train_subjects[i]] * len(filtered[i]) for i in range(len(y_train_subjects))])
        groups = np.concatenate([[i] * len(filtered[i]) for i in range(len(y_train_subjects))])

    n_splits = min(9, int(np.bincount(y_train_subjects).min()))
    gkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=42)
    all_band_importances = {}
    model_accuracies = {}

    for model_name, factory in model_templates_for_importance().items():
        fold_importances = []
        fold_scores = []
        for train_idx, val_idx in gkf.split(x_all, y_all, groups=groups):
            model = factory().fit(x_all[train_idx], y_all[train_idx])
            if use_subject_aggregates:
                fold_scores.append(accuracy_score(y_all[val_idx], model.predict(x_all[val_idx])))
            else:
                val_groups = groups[val_idx]
                val_preds = []
                val_true = []
                for subject_id in np.unique(val_groups):
                    mask = val_groups == subject_id
                    val_preds.append(1 if np.mean(model.predict(x_all[val_idx][mask])) > 0.5 else 0)
                    val_true.append(y_all[val_idx][mask][0])
                fold_scores.append(accuracy_score(val_true, val_preds))

            feature_importance = extract_feature_importance(model)
            values = np.zeros(n_bands)
            for band_idx in range(n_bands):
                start = band_idx * (n_selected_channels * 3)
                end = (band_idx + 1) * (n_selected_channels * 3)
                values[band_idx] = float(np.sum(feature_importance[start:end]))
            fold_importances.append(values)

        all_band_importances[model_name] = np.mean(fold_importances, axis=0)
        model_accuracies[model_name] = float(np.mean(fold_scores))

    df = pd.DataFrame(all_band_importances, index=band_names(n_bands))
    normalized = pd.DataFrame(MinMaxScaler().fit_transform(df), columns=df.columns, index=df.index)
    for model_name, accuracy in model_accuracies.items():
        normalized[model_name] *= accuracy
    normalized["Weighted_Avg"] = normalized.sum(axis=1)
    ranked = normalized.sort_values("Weighted_Avg", ascending=False)
    ranked.to_csv(output_path)

    selected_count = band_elbow_count(ranked["Weighted_Avg"].to_numpy(dtype=float), min_bands=min_bands)
    selected_bands = ranked.index[:selected_count].tolist()

    cumulative = ranked["Weighted_Avg"].cumsum()
    total = float(ranked["Weighted_Avg"].sum())
    summary = pd.DataFrame(
        {
            "Band": ranked.index,
            "Individual_Score": ranked["Weighted_Avg"].to_numpy(),
            "Cumulative_Score": cumulative.to_numpy(),
            "Cumulative_Percentage": (cumulative / total * 100).to_numpy() if total > 0 else np.nan,
            "Selected_By_Elbow": [idx < selected_count for idx in range(len(ranked))],
        }
    )
    summary.to_csv(summary_output_path, index=False)
    return ranked, selected_bands, selected_count


def band_elbow_count(scores: np.ndarray, *, min_bands: int) -> int:
    scores = np.asarray(scores, dtype=float)
    n = len(scores)
    if n <= min_bands:
        return n
    if np.allclose(scores, scores[0]):
        return min_bands

    x = np.linspace(0.0, 1.0, n)
    y = (scores - scores.min()) / (scores.max() - scores.min() + 1e-12)
    start = np.array([x[0], y[0]])
    end = np.array([x[-1], y[-1]])
    line = end - start
    line_norm = np.linalg.norm(line)
    if line_norm == 0:
        return min_bands
    points = np.column_stack([x, y])
    distances = np.abs(np.cross(line, points - start) / line_norm)
    elbow_idx = int(np.argmax(distances))
    return max(min_bands, min(elbow_idx + 1, n))


def filter_feature_subset(
    data_list: list[np.ndarray],
    *,
    channel_indices: list[int],
    band_indices: list[int],
    n_bands: int,
    n_channels: int,
) -> list[np.ndarray]:
    filtered = []
    for subject in data_list:
        reshaped = subject.reshape(subject.shape[0], n_bands, n_channels, 3)
        subset = reshaped[:, band_indices, :, :]
        subset = subset[:, :, channel_indices, :]
        filtered.append(subset.reshape(subject.shape[0], -1))
    return filtered


def param_distributions(profile: str = "current") -> dict[str, dict]:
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
    distributions.update({name: value for name, value in shared.items() if value})
    return {name: distributions[name] for name in ENABLED_MODEL_TYPES}


def sample_params(n_candidates: int, *, base_seed: int = 42, profile: str = "current") -> dict[str, list[dict]]:
    sampled = {}
    for seed_offset, (model_name, distribution) in enumerate(param_distributions(profile).items()):
        sampled[model_name] = list(ParameterSampler(distribution, n_iter=n_candidates, random_state=base_seed + seed_offset))
    return sampled


def make_subject_table(subject_features: list[np.ndarray]) -> np.ndarray:
    return np.nan_to_num(np.vstack([np.nanmean(subject, axis=0) for subject in subject_features]))


def fit_boosting_model(model_name: str, params: dict, x_train: np.ndarray, y_train: np.ndarray, *, rounds: int, early: int):
    clean = copy.deepcopy(params)
    clean.pop("verbose", None)
    clean.pop("n_estimators", None)
    clean.pop("iterations", None)
    clean.pop("random_state", None)
    clean.pop("early_stopping_rounds", None)

    try:
        x_t, x_v, y_t, y_v = train_test_split(x_train, y_train, test_size=0.20, stratify=y_train, random_state=42)
    except ValueError:
        x_t, x_v, y_t, y_v = train_test_split(x_train, y_train, test_size=0.20, random_state=42)

    if model_name == "LGBM":
        model = LGBMClassifier(**clean, n_estimators=rounds, random_state=42, verbose=-1)
        model.fit(
            x_t,
            y_t,
            eval_set=[(x_v, y_v)],
            callbacks=[lgb.early_stopping(stopping_rounds=early, verbose=False), lgb.log_evaluation(period=0)],
        )
        return model
    if model_name == "XGB":
        model = XGBClassifier(**clean, n_estimators=rounds, early_stopping_rounds=early, random_state=42)
        model.fit(x_t, y_t, eval_set=[(x_v, y_v)], verbose=False)
        return model
    if model_name == "CatBoost":
        model = CatBoostClassifier(**clean, iterations=rounds, early_stopping_rounds=early, random_state=42, verbose=0)
        model.fit(x_t, y_t, eval_set=(x_v, y_v))
        return model
    if model_name == "RF":
        model = RandomForestClassifier(**clean, random_state=42, n_jobs=-1)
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
    raise ValueError(f"Unknown model: {model_name}")


def subject_vote(model, subject_features: np.ndarray) -> int:
    pred = model.predict(np.nan_to_num(subject_features))
    return int(np.mean(pred) > 0.5)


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


def select_diverse_ensemble_candidates(
    df: pd.DataFrame,
    *,
    ens_num: int,
    min_val_delta: float,
    max_gap: float,
    max_per_model_type: int,
) -> pd.DataFrame:
    df = df.sort_values(["Selection_Score", "Val_Acc", "Gap"], ascending=[False, False, True]).copy()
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
        for model_type in ENABLED_MODEL_TYPES:
            model_pool = primary_pool[primary_pool["Model_Type"] == model_type].sort_values(
                ["Val_Acc", "Selection_Score", "Gap"], ascending=[False, False, True]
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
        fold_scores.append(accuracy_score(true_array, preds))
        vote_records.append({"fold": fold, "n_models": len(models), "vote_sums": vote_sums_array, "true": true_array})

    rows = []
    max_models = max(record["n_models"] for record in vote_records)
    for threshold in range(1, max_models + 1):
        scores = []
        for record in vote_records:
            if threshold <= record["n_models"]:
                preds = (record["vote_sums"] >= threshold).astype(int)
                scores.append(accuracy_score(record["true"], preds))
        rows.append({"Threshold_PD_votes": threshold, "Mean_CV_Acc": float(np.mean(scores)), "Std_CV_Acc": float(np.std(scores))})
    threshold_df = pd.DataFrame(rows).sort_values(["Mean_CV_Acc", "Threshold_PD_votes"], ascending=[False, False])
    threshold_df.to_csv(output_path, index=False)
    majority_threshold = max_models // 2 + 1
    return float(np.mean(fold_scores)), float(np.std(fold_scores)), majority_threshold, threshold_df


def final_test(
    feature_db: dict,
    config_key: str,
    selected_channels: list[str],
    selected_bands: list[str],
    y_train: np.ndarray,
    y_test: np.ndarray,
    candidates: pd.DataFrame,
    params_by_model: dict[str, list[dict]],
    *,
    rounds: int,
    early: int,
    threshold: int,
    output_path: Path,
) -> tuple[float, dict, pd.DataFrame]:
    n_bands, n_channels, _ = infer_layout(feature_db, config_key)
    all_channels = channel_names(n_channels)
    all_bands = band_names(n_bands)
    channel_indices = [all_channels.index(channel) for channel in selected_channels]
    band_indices = [all_bands.index(band) for band in selected_bands]

    x_train_subjects = filter_feature_subset(
        feature_db[config_key]["jim"],
        channel_indices=channel_indices,
        band_indices=band_indices,
        n_bands=n_bands,
        n_channels=n_channels,
    )
    x_test_subjects = filter_feature_subset(
        feature_db[config_key]["iowa"],
        channel_indices=channel_indices,
        band_indices=band_indices,
        n_bands=n_bands,
        n_channels=n_channels,
    )
    x_train = np.nan_to_num(np.concatenate(x_train_subjects))
    y_train_segments = np.concatenate([[y_train[i]] * len(x_train_subjects[i]) for i in range(len(y_train))])

    models = []
    for _, row in candidates.iterrows():
        model_name = str(row["Model_Type"])
        params = params_by_model[model_name][int(row["Rank"]) - 1]
        models.append(fit_boosting_model(model_name, params, x_train, y_train_segments, rounds=rounds, early=early))

    rows = []
    preds = []
    for idx, subject in enumerate(x_test_subjects):
        votes = [subject_vote(model, subject) for model in models]
        pred = int(sum(votes) >= threshold)
        preds.append(pred)
        rows.append(
            {
                "Subject_ID": f"Test_{idx + 1}",
                "True_Label": "PD" if y_test[idx] == 1 else "HC",
                "Predicted_Label": "PD" if pred == 1 else "HC",
                "Votes_PD": int(sum(votes)),
                "Votes_HC": int(len(models) - sum(votes)),
                "Threshold_PD_votes": threshold,
                "Correct": bool(pred == y_test[idx]),
            }
        )
    details = pd.DataFrame(rows)
    details.to_csv(output_path, index=False)
    report = classification_report(y_test, preds, target_names=["HC", "PD"], output_dict=True, zero_division=0)
    return float(accuracy_score(y_test, preds)), report, details


def run_one_drop_mode(args: argparse.Namespace, drop_mode: str, base_db: dict, y_train: np.ndarray, y_test: np.ndarray) -> dict:
    base_tag = args.base_tag
    tag = experiment_tag(base_tag, drop_mode, args.run_tag)
    root = args.processed_dir
    drop_indices = DROP_CHANNEL_PRESETS[drop_mode]
    if args.custom_drop_indices:
        drop_indices = parse_int_list(args.custom_drop_indices)

    print("\n" + "=" * 80)
    print(f"Running {drop_mode} -> {tag}")
    print("=" * 80)

    feature_db = drop_channels_from_feature_db(base_db, drop_indices)
    feature_path = root / f"unified_features_cut_bands_{tag}.pkl"
    save_pickle(feature_db, feature_path)
    print(f"Saved feature DB: {feature_path}")

    config_overrides = parse_config_overrides(args.config_overrides)
    step1_path = root / f"step1_window_step_results_{tag}.csv"
    if drop_mode in config_overrides:
        config_key = config_overrides[drop_mode]
        if config_key not in feature_db:
            raise ValueError(f"Config override {config_key!r} is not in feature DB")
        window = float(config_key.split("_")[0][1:])
        step = float(config_key.split("_")[1][1:])
        best_step = pd.Series({"Config": config_key, "Window": window, "Step": step})
        if not step1_path.exists():
            print("Skipping Step 1 search because config override was provided.", flush=True)
        print(f"Selected window/step by override: {config_key}")
    else:
        _, best_step = step1_window_search(
            feature_db,
            y_train,
            output_path=step1_path,
            use_subject_aggregates=args.step1_subject_aggregates,
        )
        config_key = str(best_step["Config"])
        print(f"Selected window/step: {config_key}")

    channel_path = root / f"step2_channel_importance_{tag}.csv"
    refined_channel_path = root / f"step2_refined_channel_importance_{tag}.csv"
    _, refined_channels, selected_channels, channel_cum = channel_importance(
        feature_db,
        config_key,
        y_train,
        output_path=channel_path,
        refined_output_path=refined_channel_path,
        selection_mode=args.channel_select_mode,
        cumulative_threshold=args.channel_cumulative,
        top_n=args.channel_top_n,
        min_n=args.channel_min_n,
        use_subject_aggregates=args.importance_subject_aggregates,
    )
    selected_channels_path = root / f"selected_channels_{tag}.pkl"
    save_pickle(selected_channels, selected_channels_path)
    print(f"Selected channels: {len(selected_channels)} (cumulative={channel_cum:.3f})")

    band_path = root / f"step3_band_importance_{tag}.csv"
    band_summary_path = root / f"step3_band_elbow_summary_{tag}.csv"
    manual_band_k_by_mode = parse_manual_band_k(args.manual_band_k)
    _, selected_bands, band_count = band_importance(
        feature_db,
        config_key,
        y_train,
        selected_channels,
        output_path=band_path,
        summary_output_path=band_summary_path,
        min_bands=args.min_bands,
        use_subject_aggregates=args.importance_subject_aggregates,
    )
    band_selection_method = "elbow"
    if drop_mode in manual_band_k_by_mode:
        all_ranked_bands = pd.read_csv(band_path, index_col=0).sort_values("Weighted_Avg", ascending=False).index.tolist()
        band_count = max(args.min_bands, min(int(manual_band_k_by_mode[drop_mode]), len(all_ranked_bands)))
        selected_bands = all_ranked_bands[:band_count]
        band_selection_method = "manual_top_k"
    selected_bands_path = root / f"selected_bands_{tag}.pkl"
    save_pickle(selected_bands, selected_bands_path)
    print(f"Selected bands: {len(selected_bands)} ({band_selection_method}={band_count}) {selected_bands}")

    n_bands, n_channels, _ = infer_layout(feature_db, config_key)
    all_channels = channel_names(n_channels)
    all_bands = band_names(n_bands)
    channel_indices = [all_channels.index(channel) for channel in selected_channels]
    band_indices = [all_bands.index(band) for band in selected_bands]
    x_train_subjects = filter_feature_subset(
        feature_db[config_key]["jim"],
        channel_indices=channel_indices,
        band_indices=band_indices,
        n_bands=n_bands,
        n_channels=n_channels,
    )

    params_by_model = sample_params(args.n_candidates, base_seed=args.base_seed, profile=args.param_profile)
    params_path = root / f"step4_best_models_top10_{tag}.pkl"
    save_pickle(params_by_model, params_path)

    candidate_path = root / f"step4_candidate_scores_{tag}.csv"
    candidates_all = evaluate_candidates(
        x_train_subjects,
        y_train,
        params_by_model,
        output_path=candidate_path,
        rounds=args.boosting_rounds,
        early=args.early,
        overfit_penalty_weight=args.overfit_penalty_weight,
    )
    ensemble_candidates = select_diverse_ensemble_candidates(
        candidates_all,
        ens_num=args.ens_num,
        min_val_delta=args.ensemble_min_val_delta,
        max_gap=args.ensemble_max_gap,
        max_per_model_type=args.ensemble_max_per_model_type,
    )
    ensemble_candidates_path = root / f"step4_ensemble_candidates_{tag}.csv"
    ensemble_candidates.to_csv(ensemble_candidates_path, index=False)

    threshold_path = root / f"step4_ensemble_threshold_cv_{tag}.csv"
    ensemble_cv_mean, ensemble_cv_std, threshold, threshold_df = ensemble_cv(
        x_train_subjects,
        y_train,
        ensemble_candidates,
        params_by_model,
        rounds=args.boosting_rounds,
        early=args.early,
        output_path=threshold_path,
    )

    test_details_path = root / f"test_subject_predictions_{tag}.csv"
    test_acc, report, _ = final_test(
        feature_db,
        config_key,
        selected_channels,
        selected_bands,
        y_train,
        y_test,
        ensemble_candidates,
        params_by_model,
        rounds=args.boosting_rounds,
        early=args.early,
        threshold=threshold,
        output_path=test_details_path,
    )

    best_candidate = candidates_all.iloc[0]
    result = {
        "drop_mode": drop_mode,
        "experiment_tag": tag,
        "config": config_key,
        "window": float(best_step["Window"]),
        "step": float(best_step["Step"]),
        "n_channels_available": n_channels,
        "n_channels_selected": len(selected_channels),
        "channel_selection_mode": args.channel_select_mode,
        "channel_cumulative_ratio": channel_cum,
        "n_bands_selected": len(selected_bands),
        "band_selection_method": band_selection_method,
        "selected_bands": "|".join(selected_bands),
        "param_profile": args.param_profile,
        "best_candidate_model": best_candidate["Model_Type"],
        "best_candidate_val_acc": float(best_candidate["Val_Acc"]),
        "best_candidate_gap": float(best_candidate["Gap"]),
        "ensemble_models": "|".join(ensemble_candidates["Model_Type"].astype(str).tolist()),
        "ensemble_cv_acc": ensemble_cv_mean,
        "ensemble_cv_std": ensemble_cv_std,
        "cv_suggested_threshold": int(threshold_df.iloc[0]["Threshold_PD_votes"]),
        "final_threshold": threshold,
        "test_acc": test_acc,
        "test_hc_recall": float(report["HC"]["recall"]),
        "test_pd_recall": float(report["PD"]["recall"]),
        "test_hc_f1": float(report["HC"]["f1-score"]),
        "test_pd_f1": float(report["PD"]["f1-score"]),
    }
    summary_json_path = root / f"drop_result_{tag}.json"
    summary_json_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Done {tag}: CV={ensemble_cv_mean:.4f}, Test={test_acc:.4f}, PD recall={result['test_pd_recall']:.4f}")
    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Automated drop-mode comparison for tune2 EEG PD experiments.")
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--raw-payload", type=Path, default=Path("data/processed/paper_raw_standardized_data_0p3_30.pkl"))
    parser.add_argument("--base-features", type=Path, default=Path("data/processed/unified_features_cut_bands_0p3_30hz_0_30hz.pkl"))
    parser.add_argument("--base-tag", default="0p3_30hz_0_30hz")
    parser.add_argument("--run-tag", default="auto", help="Suffix added to output tags. Use empty string to overwrite canonical drop tags.")
    parser.add_argument("--model-set", choices=["gb3", "all6"], default="gb3")
    parser.add_argument("--step1-subject-aggregates", action="store_true")
    parser.add_argument("--importance-subject-aggregates", action="store_true")
    parser.add_argument("--drop-modes", default="drop4,drop6,drop7")
    parser.add_argument("--custom-drop-indices", default="", help="Comma-separated 0-based channel indices overriding the preset drop list.")
    parser.add_argument("--config-overrides", default="", help="Optional per-drop config override, e.g. drop7:w60_s15.")
    parser.add_argument(
        "--channel-select-mode",
        choices=[
            "cumulative",
            "topn",
            "elbow_score",
            "elbow_cumulative",
            "elbow_logscore",
            "elbow_second_derivative",
            "elbow_min10",
        ],
        default="cumulative",
        help="Channel selection rule after channel-importance ranking. Default preserves the historical 80%% cumulative rule.",
    )
    parser.add_argument("--channel-cumulative", type=float, default=0.80)
    parser.add_argument("--channel-top-n", type=int, default=30)
    parser.add_argument("--channel-min-n", type=int, default=1)
    parser.add_argument("--min-bands", type=int, default=3)
    parser.add_argument(
        "--manual-band-k",
        default="",
        help="Optional per-drop top-k override, e.g. drop4:4,drop6:3,drop7:3. Empty string uses elbow.",
    )
    parser.add_argument("--n-candidates", type=int, default=50)
    parser.add_argument("--base-seed", type=int, default=42)
    parser.add_argument("--param-profile", choices=["current", "mild_relax", "moderate_relax", "all6_regularized"], default="current")
    parser.add_argument("--boosting-rounds", type=int, default=500)
    parser.add_argument("--early", type=int, default=45)
    parser.add_argument("--ens-num", type=int, default=5)
    parser.add_argument("--overfit-penalty-weight", type=float, default=0.58)
    parser.add_argument("--ensemble-min-val-delta", type=float, default=0.08)
    parser.add_argument("--ensemble-max-gap", type=float, default=0.24)
    parser.add_argument(
        "--ensemble-max-per-model-type",
        type=int,
        default=2,
        help="Maximum ensemble members per model family. Use 0 for no family cap and no family prefill.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    set_enabled_models(args.model_set)
    args.processed_dir.mkdir(parents=True, exist_ok=True)
    drop_modes = parse_list(args.drop_modes)
    unknown = [mode for mode in drop_modes if mode not in DROP_CHANNEL_PRESETS]
    if unknown:
        raise ValueError(f"Unknown drop modes: {unknown}. Available: {sorted(DROP_CHANNEL_PRESETS)}")

    raw_payload = normalize_payload(load_pickle(args.raw_payload))
    y_train = label_to_binary(raw_payload["y_train"])
    y_test = label_to_binary(raw_payload["y_test"])
    base_db = load_pickle(args.base_features)

    results = []
    for drop_mode in drop_modes:
        results.append(run_one_drop_mode(args, drop_mode, base_db, y_train, y_test))

    summary = pd.DataFrame(results).sort_values(["ensemble_cv_acc", "test_acc"], ascending=False)
    suffix = f"_{args.run_tag}" if args.run_tag else ""
    summary_path = args.processed_dir / f"drop_compare_summary_{args.base_tag}{suffix}.csv"
    summary.to_csv(summary_path, index=False)
    print("\nComparison summary")
    print(summary.to_string(index=False))
    print(f"\nSaved: {summary_path}")


if __name__ == "__main__":
    main()
