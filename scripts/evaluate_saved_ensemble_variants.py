from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.payload import label_to_binary, normalize_payload
from pipeline_ensemble import ensemble_cv, select_diverse_ensemble_candidates
from pipeline_features import filter_feature_subset
from pipeline_io import band_names, channel_names, infer_layout, load_pickle
from run_drop_mode_comparison import (
    final_test,
)


DEFAULT_MIN_VAL_DELTA = 0.08
DEFAULT_MAX_GAP = 0.24
DEFAULT_THRESHOLD_POLICY = "majority"
ENSEMBLE_SIZE_RANGE = range(3, 8)
MODEL_FAMILY_CAPS = [(0, "nocap"), (2, "cap2")]
SUMMARY_SORT_COLUMNS = ["ensemble_cv_acc", "test_acc"]


def parse_numpy_repr(value: str) -> dict:
    text = re.sub(r"np\.float64\(([^()]*)\)", r"\1", value)
    text = re.sub(r"np\.int64\(([^()]*)\)", r"\1", text)
    return ast.literal_eval(text)


def params_from_candidate_table(df: pd.DataFrame) -> dict[str, list[dict]]:
    params: dict[str, dict[int, dict]] = {}
    for _, row in df.iterrows():
        model_type = str(row["Model_Type"])
        rank = int(row["Rank"])
        params.setdefault(model_type, {})[rank] = parse_numpy_repr(str(row["Params"]))
    out = {}
    for model_type, by_rank in params.items():
        max_rank = max(by_rank)
        values = [None] * max_rank
        for rank, param in by_rank.items():
            values[rank - 1] = param
        out[model_type] = values
    return out


def threshold_test_sensitivity(predictions: pd.DataFrame) -> pd.DataFrame:
    y = (predictions["True_Label"] == "PD").astype(int).to_numpy()
    votes = predictions["Votes_PD"].to_numpy()
    rows = []
    for threshold in range(1, int(votes.max()) + 1):
        pred = (votes >= threshold).astype(int)
        hc = y == 0
        pd_mask = y == 1
        rows.append(
            {
                "Threshold_PD_votes": threshold,
                "Test_Acc": float(np.mean(pred == y)),
                "HC_Recall": float(np.mean(pred[hc] == 0)),
                "PD_Recall": float(np.mean(pred[pd_mask] == 1)),
                "Predicted_PD": int(pred.sum()),
            }
        )
    return pd.DataFrame(rows)


def run_variant(args: argparse.Namespace, candidate_df: pd.DataFrame, params_by_model: dict, variant: dict) -> dict:
    root = args.processed_dir
    output_tag = args.output_tag or args.tag
    out_tag = f"{output_tag}_{variant['name']}"

    raw = normalize_payload(load_pickle(args.raw_payload))
    y_train = label_to_binary(raw["y_train"])
    y_test = label_to_binary(raw["y_test"])
    feature_tag = args.feature_tag or tag
    feature_db = load_pickle(root / f"unified_features_cut_bands_{feature_tag}.pkl")
    selected_channels = load_pickle(root / f"selected_channels_{feature_tag}.pkl")
    selected_bands = load_pickle(root / f"selected_bands_{feature_tag}.pkl")

    n_bands, n_channels, _ = infer_layout(feature_db, args.config)
    all_channels = channel_names(n_channels)
    all_bands = band_names(n_bands)
    channel_indices = [all_channels.index(channel) for channel in selected_channels]
    band_indices = [all_bands.index(band) for band in selected_bands]
    x_train_subjects = filter_feature_subset(
        feature_db[args.config]["jim"],
        channel_indices=channel_indices,
        band_indices=band_indices,
        n_bands=n_bands,
        n_channels=n_channels,
    )

    candidates = select_diverse_ensemble_candidates(
        candidate_df,
        ens_num=variant["ens_num"],
        min_val_delta=variant["min_val_delta"],
        max_gap=variant["max_gap"],
        max_per_model_type=variant["max_per_model_type"],
    )
    candidates.to_csv(root / f"step4_ensemble_candidates_{out_tag}.csv", index=False)

    cv_mean, cv_std, majority_threshold, threshold_df = ensemble_cv(
        x_train_subjects,
        y_train,
        candidates,
        params_by_model,
        rounds=args.boosting_rounds,
        early=args.early,
        output_path=root / f"step4_ensemble_threshold_cv_{out_tag}.csv",
    )

    threshold = int(threshold_df.iloc[0]["Threshold_PD_votes"]) if variant["threshold"] == "cv" else majority_threshold
    test_acc, report, predictions = final_test(
        feature_db,
        args.config,
        selected_channels,
        selected_bands,
        y_train,
        y_test,
        candidates,
        params_by_model,
        rounds=args.boosting_rounds,
        early=args.early,
        threshold=threshold,
        output_path=root / f"test_subject_predictions_{out_tag}.csv",
    )
    threshold_test_sensitivity(predictions).to_csv(root / f"test_threshold_sensitivity_{out_tag}.csv", index=False)

    return {
        "variant": variant["name"],
        "ens_num": variant["ens_num"],
        "threshold_policy": variant["threshold"],
        "final_threshold": threshold,
        "ensemble_models": "|".join(candidates["Model_Type"].astype(str)),
        "ensemble_ranks": "|".join(candidates["Rank"].astype(str)),
        "ensemble_cv_acc": cv_mean,
        "ensemble_cv_std": cv_std,
        "cv_best_threshold": int(threshold_df.iloc[0]["Threshold_PD_votes"]),
        "test_acc": test_acc,
        "test_hc_recall": float(report["HC"]["recall"]),
        "test_pd_recall": float(report["PD"]["recall"]),
        "test_hc_f1": float(report["HC"]["f1-score"]),
        "test_pd_f1": float(report["PD"]["f1-score"]),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate ensemble variants from saved candidate scores without rerunning hyperparameter search.")
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--raw-payload", type=Path, default=Path("data/processed/paper_raw_standardized_data_0p3_30.pkl"))
    parser.add_argument("--tag", default="0p3_30hz_0_30hz_drop7_cfg_w40_s20_full")
    parser.add_argument("--output-tag", default="", help="Optional output tag to avoid overwriting baseline variant files.")
    parser.add_argument("--feature-tag", default="0p3_30hz_0_30hz_drop7_cfg_w40_s20_q25")
    parser.add_argument("--config", default="w40_s20")
    parser.add_argument("--boosting-rounds", type=int, default=500)
    parser.add_argument("--early", type=int, default=45)
    return parser.parse_args()


def build_default_variants() -> list[dict]:
    variants = []
    for ens_num in ENSEMBLE_SIZE_RANGE:
        for max_per_model_type, label in MODEL_FAMILY_CAPS:
            variants.append(
                {
                    "name": f"ens{ens_num}_{label}_majority",
                    "ens_num": ens_num,
                    "min_val_delta": DEFAULT_MIN_VAL_DELTA,
                    "max_gap": DEFAULT_MAX_GAP,
                    "max_per_model_type": max_per_model_type,
                    "threshold": DEFAULT_THRESHOLD_POLICY,
                }
            )
    return variants


def main() -> None:
    args = parse_args()
    root = args.processed_dir
    candidate_df = pd.read_csv(root / f"step4_candidate_scores_{args.tag}.csv")
    params_by_model = params_from_candidate_table(candidate_df)

    variants = build_default_variants()
    rows = []
    for variant in variants:
        print(f"Running ensemble variant: {variant['name']}", flush=True)
        rows.append(run_variant(args, candidate_df, params_by_model, variant))
    summary = pd.DataFrame(rows).sort_values(SUMMARY_SORT_COLUMNS, ascending=False)
    output_tag = args.output_tag or args.tag
    out = root / f"ensemble_variant_summary_{output_tag}.csv"
    summary.to_csv(out, index=False)
    print("\nEnsemble variant summary")
    print(summary.to_string(index=False), flush=True)
    print(f"\nSaved: {out}", flush=True)


if __name__ == "__main__":
    main()
