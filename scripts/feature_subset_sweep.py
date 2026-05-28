from __future__ import annotations

import argparse
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from lightgbm import LGBMClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import StratifiedKFold
from xgboost import XGBClassifier

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from eeg_pd_hjorth.payload import label_to_binary, normalize_payload


def parse_int_grid(value: str) -> list[int]:
    return [int(part.strip()) for part in value.split(",") if part.strip()]


def load_ranked_channels(path: Path, all_channel_names: list[str]) -> list[str]:
    if not path.exists():
        return all_channel_names
    if path.suffix == ".pkl":
        with path.open("rb") as f:
            values = pickle.load(f)
        return [ch for ch in values if ch in all_channel_names]
    df = pd.read_csv(path, index_col=0)
    return [ch for ch in df.index.tolist() if ch in all_channel_names]


def load_ranked_bands(path: Path, band_names: list[str]) -> list[str]:
    if not path.exists():
        return band_names
    if path.suffix == ".pkl":
        with path.open("rb") as f:
            values = pickle.load(f)
        return [band for band in values if band in band_names]
    df = pd.read_csv(path, index_col=0)
    return [band for band in df.index.tolist() if band in band_names]


def filter_feature_subset(
    data_list: list[np.ndarray],
    *,
    channel_names: list[str],
    band_names: list[str],
    all_channel_names: list[str],
    all_band_names: list[str],
    band_count: int,
    channel_count: int,
) -> list[np.ndarray]:
    ch_indices = [all_channel_names.index(ch) for ch in channel_names]
    band_indices = [all_band_names.index(band) for band in band_names]
    filtered = []
    for subject in data_list:
        num_segments = subject.shape[0]
        reshaped = subject.reshape(num_segments, band_count, channel_count, 3)
        subset = reshaped[:, band_indices, :, :]
        subset = subset[:, :, ch_indices, :]
        filtered.append(subset.reshape(num_segments, -1))
    return filtered


def subject_hard_vote(model, subject_features: np.ndarray) -> int:
    pred = model.predict(np.nan_to_num(subject_features))
    return int(np.mean(pred) > 0.5)


def model_factories() -> dict[str, object]:
    return {
        "LGBM": lambda: LGBMClassifier(
            n_estimators=100,
            max_depth=2,
            num_leaves=7,
            min_child_samples=30,
            reg_alpha=10.0,
            reg_lambda=10.0,
            random_state=42,
            verbose=-1,
        ),
        "XGB": lambda: XGBClassifier(
            n_estimators=100,
            max_depth=2,
            min_child_weight=8,
            alpha=10.0,
            reg_lambda=10.0,
            eval_metric="logloss",
            random_state=42,
        ),
        "CatBoost": lambda: CatBoostClassifier(
            iterations=100,
            depth=2,
            l2_leaf_reg=20.0,
            random_strength=3.0,
            random_state=42,
            verbose=0,
        ),
        "RF": lambda: RandomForestClassifier(
            n_estimators=200,
            max_depth=4,
            min_samples_leaf=8,
            max_features="sqrt",
            random_state=42,
            n_jobs=-1,
        ),
        "LogReg": lambda: LogisticRegression(C=0.2, max_iter=1000, random_state=42),
    }


def run_sweep(args: argparse.Namespace) -> None:
    with args.features.open("rb") as f:
        feature_db = pickle.load(f)
    with args.raw_payload.open("rb") as f:
        raw_payload = normalize_payload(pickle.load(f))

    config_key = args.config
    if config_key is None:
        step1 = pd.read_csv(args.step1_results)
        score_col = "Selection_Score" if "Selection_Score" in step1.columns else "Avg_CV_Acc"
        config_col = "Config" if "Config" in step1.columns else "Config_Key"
        config_key = str(step1.sort_values(score_col, ascending=False).iloc[0][config_col])

    if config_key not in feature_db:
        raise ValueError(f"{config_key} not found in {args.features}")

    train_data = feature_db[config_key]["jim"]
    y_train_subjects = label_to_binary(raw_payload["y_train"])
    if len(train_data) != len(y_train_subjects):
        raise ValueError(f"Subject count mismatch: features={len(train_data)}, labels={len(y_train_subjects)}")

    channel_count = len(feature_db["common_channels"])
    feature_dim = train_data[0].shape[1]
    if feature_dim % (channel_count * 3) != 0:
        raise ValueError(f"Feature layout mismatch: feature_dim={feature_dim}, channels={channel_count}")
    band_count = feature_dim // (channel_count * 3)

    all_channel_names = [f"Channel_{i + 1}" for i in range(channel_count)]
    all_band_names = [f"{i * 2}-{i * 2 + 2}Hz" for i in range(band_count)]
    ranked_channels = load_ranked_channels(args.channels, all_channel_names)
    ranked_bands = load_ranked_bands(args.bands, all_band_names)

    ch_grid = [n for n in parse_int_grid(args.ch_grid) if n <= len(ranked_channels)]
    band_grid = [n for n in parse_int_grid(args.band_grid) if n <= len(ranked_bands)]
    if not ch_grid or not band_grid:
        raise ValueError("Sweep grid is empty after applying available channel/band counts")

    print(f"Starting feature subset sweep: config={config_key}, features={args.features}")
    print(f"channels={len(ranked_channels)}, bands={len(ranked_bands)}, ch_grid={ch_grid}, band_grid={band_grid}")

    skf = StratifiedKFold(n_splits=args.cv_splits, shuffle=True, random_state=args.random_state)
    rows = []
    factories = model_factories()
    max_features = max(ch_grid) * max(band_grid) * 3

    for ch_count in ch_grid:
        channel_subset = ranked_channels[:ch_count]
        for band_top_k in band_grid:
            band_subset = ranked_bands[:band_top_k]
            subject_features = filter_feature_subset(
                train_data,
                channel_names=channel_subset,
                band_names=band_subset,
                all_channel_names=all_channel_names,
                all_band_names=all_band_names,
                band_count=band_count,
                channel_count=channel_count,
            )
            feature_count = ch_count * band_top_k * 3

            for model_name, factory in factories.items():
                fold_train_scores = []
                fold_val_scores = []
                for train_idx, val_idx in skf.split(np.zeros(len(y_train_subjects)), y_train_subjects):
                    x_train = np.nan_to_num(np.concatenate([subject_features[i] for i in train_idx]))
                    y_segments = np.concatenate([[y_train_subjects[i]] * len(subject_features[i]) for i in train_idx])
                    model = factory().fit(x_train, y_segments)

                    train_preds = [subject_hard_vote(model, subject_features[i]) for i in train_idx]
                    val_preds = [subject_hard_vote(model, subject_features[i]) for i in val_idx]
                    fold_train_scores.append(accuracy_score(y_train_subjects[train_idx], train_preds))
                    fold_val_scores.append(accuracy_score(y_train_subjects[val_idx], val_preds))

                train_acc = float(np.mean(fold_train_scores))
                val_acc = float(np.mean(fold_val_scores))
                gap = train_acc - val_acc
                selection_score = (
                    val_acc
                    - args.overfit_penalty_weight * max(gap, 0)
                    - args.subset_penalty_weight * (feature_count / max_features)
                )
                rows.append(
                    {
                        "ch_sel": ch_count,
                        "band_top_k": band_top_k,
                        "feature_count": feature_count,
                        "Model": model_name,
                        "Train_Acc": train_acc,
                        "Val_Acc": val_acc,
                        "Gap": gap,
                        "Selection_Score": selection_score,
                        "Channels": channel_subset,
                        "Bands": band_subset,
                    }
                )
            print(f"  ch={ch_count}, bands={band_top_k}: done")

    sweep_df = pd.DataFrame(rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sweep_df.to_csv(args.output, index=False)

    summary = (
        sweep_df.groupby(["ch_sel", "band_top_k", "feature_count"])
        .agg(
            Mean_Train_Acc=("Train_Acc", "mean"),
            Mean_Val_Acc=("Val_Acc", "mean"),
            Mean_Gap=("Gap", "mean"),
            Mean_Selection_Score=("Selection_Score", "mean"),
        )
        .reset_index()
        .sort_values(["Mean_Selection_Score", "Mean_Val_Acc"], ascending=False)
    )
    summary_path = args.output.with_name(args.output.stem + "_summary.csv")
    summary.to_csv(summary_path, index=False)
    print("\n--- Feature Subset Sweep Summary ---")
    print(summary.head(20).to_string(index=False))
    print(f"\nSaved: {args.output}")
    print(f"Saved: {summary_path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Diagnostic train-CV sweep over channel and band subset sizes.")
    parser.add_argument("--features", type=Path, required=True)
    parser.add_argument("--raw-payload", type=Path, default=Path("data/processed/paper_raw_standardized_data_0p3_30.pkl"))
    parser.add_argument("--step1-results", type=Path, required=True)
    parser.add_argument("--channels", type=Path, required=True)
    parser.add_argument("--bands", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--config", default=None, help="Window/step config such as w60_s30. Defaults to best Step 1 row.")
    parser.add_argument("--ch-grid", default="20,25,30,35")
    parser.add_argument("--band-grid", default="2,3,4,5")
    parser.add_argument("--cv-splits", type=int, default=5)
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument("--overfit-penalty-weight", type=float, default=0.50)
    parser.add_argument("--subset-penalty-weight", type=float, default=0.01)
    return parser.parse_args()


if __name__ == "__main__":
    run_sweep(parse_args())
