from __future__ import annotations

import argparse
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from pipeline_runtime import configure_runtime

configure_runtime()


def load_pickle(path: Path):
    with path.open("rb") as f:
        return pickle.load(f)


def parse_int_list(value: str) -> list[int]:
    if not value.strip():
        return []
    return [int(part.strip()) for part in value.split(",") if part.strip()]


def subject_means(feature_db: dict, config: str, *, drop_channels: list[int] | None = None) -> tuple[np.ndarray, np.ndarray]:
    train = np.asarray([np.nanmean(sub, axis=0) for sub in feature_db[config]["jim"]])
    test = np.asarray([np.nanmean(sub, axis=0) for sub in feature_db[config]["iowa"]])
    if drop_channels:
        n_channels = len(feature_db["common_channels"])
        n_hjorth = 3
        n_bands = train.shape[1] // (n_channels * n_hjorth)
        mask = np.ones((n_bands, n_channels, n_hjorth), dtype=bool)
        for channel in drop_channels:
            if 0 <= channel < n_channels:
                mask[:, channel, :] = False
        keep = np.arange(train.shape[1]).reshape(n_bands, n_channels, n_hjorth)[mask]
        train = train[:, keep]
        test = test[:, keep]
    return train, test


def channel_importance_for_config(
    feature_db: dict,
    config: str,
    *,
    random_state: int = 42,
    drop_channels: list[int] | None = None,
) -> tuple[float, pd.DataFrame]:
    x_train, x_test = subject_means(feature_db, config, drop_channels=drop_channels)
    x = np.vstack([x_train, x_test])
    y = np.concatenate([np.zeros(len(x_train)), np.ones(len(x_test))])

    n_channels = len(feature_db["common_channels"])
    n_hjorth = 3
    effective_channels = [idx for idx in range(n_channels) if idx not in set(drop_channels or [])]
    n_effective_channels = len(effective_channels)
    n_bands = x.shape[1] // (n_effective_channels * n_hjorth)
    indices = np.arange(x.shape[1]).reshape(n_bands, n_effective_channels, n_hjorth)

    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=random_state)
    oof = np.zeros(len(y))
    importances = np.zeros(x.shape[1])
    for train_idx, val_idx in skf.split(x, y):
        clf = LGBMClassifier(
            n_estimators=80,
            max_depth=3,
            learning_rate=0.04,
            min_child_samples=5,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=random_state,
            verbose=-1,
            n_jobs=-1,
        )
        clf.fit(x[train_idx], y[train_idx])
        oof[val_idx] = clf.predict_proba(x[val_idx])[:, 1]
        importances += clf.feature_importances_ / skf.n_splits

    auc = float(roc_auc_score(y, oof))
    rows = []
    for effective_idx, channel_idx in enumerate(effective_channels):
        channel_name = feature_db["common_channels"][channel_idx]
        feature_idx = indices[:, effective_idx, :].ravel()
        rows.append(
            {
                "Config": config,
                "AUC": auc,
                "Channel_Index": channel_idx,
                "Channel_Name": channel_name,
                "Importance": float(importances[feature_idx].sum()),
            }
        )
    return auc, pd.DataFrame(rows)


def rank_channels_across_configs(
    feature_db: dict,
    configs: list[str],
    *,
    drop_channels: list[int] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    auc_rows = []
    channel_rows = []
    for idx, config in enumerate(configs, start=1):
        print(f"[{idx}/{len(configs)}] {config}", flush=True)
        auc, channel_df = channel_importance_for_config(feature_db, config, drop_channels=drop_channels)
        auc_rows.append({"Config": config, "AUC": auc})
        channel_rows.append(channel_df)

    auc_df = pd.DataFrame(auc_rows)
    per_config = pd.concat(channel_rows, ignore_index=True)
    per_config["Importance_Share"] = per_config.groupby("Config")["Importance"].transform(
        lambda s: s / (s.sum() if s.sum() > 0 else 1.0)
    )
    per_config["Rank_In_Config"] = per_config.groupby("Config")["Importance"].rank(ascending=False, method="min")

    stability = (
        per_config.groupby(["Channel_Index", "Channel_Name"], as_index=False)
        .agg(
            Mean_Importance_Share=("Importance_Share", "mean"),
            Median_Rank=("Rank_In_Config", "median"),
            Top10_Presence=("Rank_In_Config", lambda s: float(np.mean(s <= 10))),
            Mean_AUC=("AUC", "mean"),
        )
        .sort_values(["Mean_Importance_Share", "Top10_Presence", "Median_Rank"], ascending=[False, False, True])
    )
    return auc_df, per_config, stability


def run_recursive_drop(
    feature_db: dict,
    configs: list[str],
    *,
    max_drop: int,
    initial_drop_channels: list[int] | None = None,
    target_mean_auc: float | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, list[int]]:
    dropped = list(initial_drop_channels or [])
    history_rows = []

    for round_idx in range(1, max_drop + 1):
        print(f"\n=== Recursive drop round {round_idx}/{max_drop} | current_drop={dropped} ===")
        auc_df, _, stability = rank_channels_across_configs(feature_db, configs, drop_channels=dropped)
        mean_auc = float(auc_df["AUC"].mean())
        median_auc = float(auc_df["AUC"].median())
        min_auc = float(auc_df["AUC"].min())
        max_auc = float(auc_df["AUC"].max())

        if target_mean_auc is not None and mean_auc <= target_mean_auc:
            print(f"Target reached before next drop: mean AUC={mean_auc:.4f} <= {target_mean_auc:.4f}")
            break

        candidates = stability[~stability["Channel_Index"].isin(dropped)]
        if candidates.empty:
            print("No remaining candidate channels.")
            break

        selected = candidates.iloc[0]
        selected_idx = int(selected["Channel_Index"])
        dropped.append(selected_idx)
        history_rows.append(
            {
                "Round": round_idx,
                "Dropped_Channel_Index": selected_idx,
                "Dropped_Channel_Name": selected["Channel_Name"],
                "Mean_AUC_Before_Drop": mean_auc,
                "Median_AUC_Before_Drop": median_auc,
                "Min_AUC_Before_Drop": min_auc,
                "Max_AUC_Before_Drop": max_auc,
                "Mean_Importance_Share": float(selected["Mean_Importance_Share"]),
                "Median_Rank": float(selected["Median_Rank"]),
                "Top10_Presence": float(selected["Top10_Presence"]),
                "Dropped_Channels_After_Round": ",".join(map(str, dropped)),
            }
        )
        print(
            f"Selected: {selected_idx} / {selected['Channel_Name']} | "
            f"mean AUC before drop={mean_auc:.4f}"
        )

    print(f"\nEvaluating final dropped set: {dropped}")
    final_auc_df, _, _ = rank_channels_across_configs(feature_db, configs, drop_channels=dropped)
    return pd.DataFrame(history_rows), final_auc_df, dropped


def main() -> None:
    parser = argparse.ArgumentParser(description="Rank domain-separating channels across window/step configs.")
    parser.add_argument("--features", type=Path, required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--max-drop", type=int, default=7)
    parser.add_argument("--max-configs", type=int, default=20)
    parser.add_argument("--drop-channels", default="", help="Comma-separated 0-based channels to remove before AUC evaluation.")
    parser.add_argument("--recursive-drop", action="store_true", help="Drop channels one by one, re-ranking after each drop.")
    parser.add_argument("--target-mean-auc", type=float, default=None, help="Stop recursive dropping once mean adversarial AUC is at or below this value.")
    args = parser.parse_args()

    feature_db = load_pickle(args.features)
    configs = [key for key in feature_db.keys() if key != "common_channels"][: args.max_configs]
    drop_channels = parse_int_list(args.drop_channels)
    print(f"Adversarial configs: {len(configs)}")
    if drop_channels:
        print(f"Evaluating after dropping channels: {drop_channels}")

    if args.recursive_drop:
        history_df, final_auc_df, recursive_drop_indices = run_recursive_drop(
            feature_db,
            configs,
            max_drop=args.max_drop,
            initial_drop_channels=drop_channels,
            target_mean_auc=args.target_mean_auc,
        )
        args.output_dir.mkdir(parents=True, exist_ok=True)
        history_path = args.output_dir / f"adversarial_recursive_drop_{args.tag}.csv"
        final_auc_path = args.output_dir / f"adversarial_recursive_final_auc_{args.tag}.csv"
        drop_path = args.output_dir / f"adversarial_drop_channels_{args.tag}.pkl"
        history_df.to_csv(history_path, index=False)
        final_auc_df.to_csv(final_auc_path, index=False)
        with drop_path.open("wb") as f:
            pickle.dump(
                {
                    "tag": args.tag,
                    "features": str(args.features),
                    "method": "recursive_one_by_one_greedy",
                    "max_drop": args.max_drop,
                    "target_mean_auc": args.target_mean_auc,
                    "drop_channel_indices": recursive_drop_indices,
                    "drop_channel_names": [feature_db["common_channels"][idx] for idx in recursive_drop_indices],
                    "final_mean_auc": float(final_auc_df["AUC"].mean()),
                },
                f,
            )
        print("\nRecursive drop history")
        print(history_df.to_string(index=False))
        print(f"\nFinal mean AUC: {final_auc_df['AUC'].mean():.4f}")
        print(f"Recursive drop indices: {recursive_drop_indices}")
        print(f"Saved: {history_path}")
        print(f"Saved: {final_auc_path}")
        print(f"Saved: {drop_path}")
        return

    auc_df, per_config, stability = rank_channels_across_configs(feature_db, configs, drop_channels=drop_channels)
    drop_indices = stability["Channel_Index"].head(args.max_drop).astype(int).tolist()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    auc_path = args.output_dir / f"adversarial_config_auc_{args.tag}.csv"
    per_config_path = args.output_dir / f"adversarial_channel_per_config_{args.tag}.csv"
    stability_path = args.output_dir / f"adversarial_channel_stability_{args.tag}.csv"
    drop_path = args.output_dir / f"adversarial_drop_channels_{args.tag}.pkl"
    auc_df.to_csv(auc_path, index=False)
    per_config.to_csv(per_config_path, index=False)
    stability.to_csv(stability_path, index=False)
    with drop_path.open("wb") as f:
        pickle.dump(
            {
                "tag": args.tag,
                "features": str(args.features),
                "max_drop": args.max_drop,
                "drop_channel_indices": drop_indices,
                "drop_channel_names": stability["Channel_Name"].head(args.max_drop).tolist(),
                "mean_auc": float(auc_df["AUC"].mean()),
            },
            f,
        )

    print("\nTop channels")
    print(stability.head(15).to_string(index=False))
    print(f"\nSuggested drop indices: {drop_indices}")
    print(f"Saved: {auc_path}")
    print(f"Saved: {stability_path}")
    print(f"Saved: {drop_path}")


if __name__ == "__main__":
    main()
