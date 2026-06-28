from __future__ import annotations

import argparse
import ast
import os
import re
import warnings
from pathlib import Path

os.environ.setdefault("PYTHONWARNINGS", "ignore")
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.payload import label_to_binary, normalize_payload
from pipeline_ensemble import ensemble_cv
from pipeline_features import filter_feature_subset
from pipeline_io import band_names, channel_names, infer_layout, load_pickle
from pipeline_model_registry import set_enabled_models


DATASET_FILES = {
    ("expanded", "channel"): {
        "raw_payload": "data/processed/expanded_iowa_train_jim_test_raw_trainfit_channel_0p3_30_uv_aligned_qcfail_excluded.pkl",
        "feature_db": "data/processed/unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_rescueqc_sos_qcfail_excluded.pkl",
    },
    ("expanded", "global"): {
        "raw_payload": "data/processed/expanded_iowa_train_jim_test_raw_trainfit_global_0p3_30_uv_aligned_qcfail_excluded.pkl",
        "feature_db": "data/processed/unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_rescueqc_sos_qcfail_excluded.pkl",
    },
    ("paper", "channel"): {
        "raw_payload": "data/processed/paper_raw_trainfit_channel_0p3_30.pkl",
        "feature_db": "data/processed/unified_features_cut_bands_paper_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl",
    },
    ("paper", "global"): {
        "raw_payload": "data/processed/paper_raw_trainfit_global_0p3_30.pkl",
        "feature_db": "data/processed/unified_features_cut_bands_paper_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl",
    },
}


MODEL_SET_BY_TYPE = {
    "LogReg": "logreg",
    "LDA": "lda",
    "SVM": "svm",
    "RF": "rf",
    "ExtraTrees": "extratrees",
    "LGBM": "lgbm",
    "XGB": "xgb",
    "CatBoost": "catboost",
}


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
    out: dict[str, list[dict]] = {}
    for model_type, by_rank in params.items():
        max_rank = max(by_rank)
        values: list[dict | None] = [None] * max_rank
        for rank, param in by_rank.items():
            values[rank - 1] = param
        out[model_type] = values  # type: ignore[assignment]
    return out


def tag_from_summary_path(path_value: str) -> str:
    name = Path(path_value).name
    prefix = "drop_compare_summary_"
    suffix = ".csv"
    if not name.startswith(prefix) or not name.endswith(suffix):
        raise ValueError(f"Cannot derive tag from summary file: {path_value}")
    return name[len(prefix) : -len(suffix)]


def load_feature_subset(row: pd.Series) -> tuple[list[np.ndarray], np.ndarray]:
    files = DATASET_FILES[(str(row["dataset"]), str(row["scaler_scope"]))]
    raw = normalize_payload(load_pickle(PROJECT_ROOT / files["raw_payload"]))
    y_train = label_to_binary(raw["y_train"])
    feature_db = load_pickle(PROJECT_ROOT / files["feature_db"])
    tag = tag_from_summary_path(str(row["summary_file"]))
    selected_channels = load_pickle(PROJECT_ROOT / "data" / "processed" / f"selected_channels_{tag}.pkl")
    selected_bands = load_pickle(PROJECT_ROOT / "data" / "processed" / f"selected_bands_{tag}.pkl")
    config = str(row["config"])
    n_bands, n_channels, _ = infer_layout(feature_db, config)
    all_channels = channel_names(n_channels)
    all_bands = band_names(n_bands)
    channel_indices = [all_channels.index(channel) for channel in selected_channels]
    band_indices = [all_bands.index(band) for band in selected_bands]
    x_subjects = filter_feature_subset(
        feature_db[config]["jim"],
        channel_indices=channel_indices,
        band_indices=band_indices,
        n_bands=n_bands,
        n_channels=n_channels,
    )
    return x_subjects, y_train


def markdown_table(df: pd.DataFrame) -> str:
    headers = list(df.columns)
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(str(row[h]) for h in headers) + " |")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Train-CV-only ensemble size curve for frozen per-model candidate pools."
    )
    parser.add_argument("--candidates", default="reports/formal_modelwise_best_per_model_freeze_candidates.csv")
    parser.add_argument("--output", default="reports/formal_traincv_ensemble_size_curve.csv")
    parser.add_argument("--freeze-output", default="reports/formal_traincv_ensemble_freeze_candidates.csv")
    parser.add_argument("--md-output", default="reports/formal_traincv_ensemble_size_curve.md")
    parser.add_argument("--kmax", type=int, default=7)
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--near-tie-mode", choices=["one_se"], default="one_se")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    candidate_table = pd.read_csv(PROJECT_ROOT / args.candidates)
    selected = candidate_table[candidate_table["freeze_status"].eq("candidate_selected")].copy().reset_index(drop=True)
    if selected.empty:
        raise SystemExit("No candidate_selected rows found.")
    if not selected["final_test_skipped"].astype(bool).all():
        raise SystemExit("Candidate table contains non-skipped final-test rows; refusing to use it.")

    rows: list[dict[str, object]] = []
    freeze_rows: list[dict[str, object]] = []
    for idx, row in selected.iterrows():
        tag = tag_from_summary_path(str(row["summary_file"]))
        candidate_path = PROJECT_ROOT / "data" / "processed" / f"step4_candidate_scores_{tag}.csv"
        if not candidate_path.exists():
            raise FileNotFoundError(candidate_path)
        candidate_df = pd.read_csv(candidate_path)
        if "Candidate_Passed_Gates" in candidate_df.columns:
            pool = candidate_df[candidate_df["Candidate_Passed_Gates"].fillna(False).astype(bool)].copy()
        else:
            pool = candidate_df.copy()
        pool = pool.sort_values(["Selection_Score", "Val_Acc", "Gap"], ascending=[False, False, True]).reset_index(drop=True)
        max_k = min(args.kmax, len(pool))
        label = f"{row['dataset']}/{row['scaler_scope']} {row['model']}"
        print(f"[{idx + 1}/{len(selected)}] {label}: gate-passing candidates={len(pool)}, kmax={max_k}", flush=True)
        if args.dry_run:
            continue
        if max_k < 1:
            continue
        model_set = MODEL_SET_BY_TYPE.get(str(row["model"]))
        if model_set:
            set_enabled_models(model_set)
        x_subjects, y_train = load_feature_subset(row)
        params_by_model = params_from_candidate_table(candidate_df)

        curve_rows: list[dict[str, object]] = []
        for k in range(1, max_k + 1):
            candidates = pool.head(k).copy()
            threshold_path = (
                PROJECT_ROOT
                / "data"
                / "processed"
                / f"step4_ensemble_threshold_cv_{tag}_sizecurve_k{k}.csv"
            )
            majority_cv, majority_std, majority_threshold, threshold_df = ensemble_cv(
                x_subjects,
                y_train,
                candidates,
                params_by_model,
                rounds=500,
                early=45,
                output_path=threshold_path,
                primary_metric="balanced_accuracy",
            )
            best_threshold = threshold_df.iloc[0]
            curve_row = {
                "dataset": row["dataset"],
                "scaler_scope": row["scaler_scope"],
                "model": row["model"],
                "config": row["config"],
                "channel_rule": row["channel_rule"],
                "band_rule": row["band_rule"],
                "k": k,
                "n_gate_passing_candidates": len(pool),
                "ensemble_models": "|".join(candidates["Model_Type"].astype(str)),
                "ensemble_ranks": "|".join(candidates["Rank"].astype(str)),
                "majority_threshold": majority_threshold,
                "majority_cv_balanced_accuracy": majority_cv,
                "majority_cv_std": majority_std,
                "cv_selected_threshold": int(best_threshold["Threshold_PD_votes"]),
                "cv_selected_balanced_accuracy": float(best_threshold["Mean_CV_Acc"]),
                "cv_selected_std": float(best_threshold["Std_CV_Acc"]),
                "final_test_skipped": True,
                "source_candidate_file": str(candidate_path.relative_to(PROJECT_ROOT)),
            }
            curve_rows.append(curve_row)
            rows.append(curve_row)

        curve = pd.DataFrame(curve_rows)
        best = curve.sort_values(
            ["cv_selected_balanced_accuracy", "cv_selected_std", "k"],
            ascending=[False, True, True],
        ).iloc[0]
        margin = float(best["cv_selected_std"]) / np.sqrt(args.folds)
        near = curve[float(best["cv_selected_balanced_accuracy"]) - curve["cv_selected_balanced_accuracy"] <= margin].copy()
        chosen = near.sort_values(["k", "cv_selected_std"], ascending=[True, True]).iloc[0].to_dict()
        chosen["best_k"] = int(best["k"])
        chosen["best_cv_selected_balanced_accuracy"] = float(best["cv_selected_balanced_accuracy"])
        chosen["near_tie_margin"] = margin
        chosen["selection_rule"] = "smallest_k_within_one_se_of_best_size"
        freeze_rows.append(chosen)
        pd.DataFrame(rows).to_csv(PROJECT_ROOT / args.output, index=False)
        pd.DataFrame(freeze_rows).to_csv(PROJECT_ROOT / args.freeze_output, index=False)

    if args.dry_run:
        return

    curve_df = pd.DataFrame(rows)
    freeze_df = pd.DataFrame(freeze_rows)
    curve_path = PROJECT_ROOT / args.output
    freeze_path = PROJECT_ROOT / args.freeze_output
    md_path = PROJECT_ROOT / args.md_output
    curve_df.to_csv(curve_path, index=False)
    freeze_df.to_csv(freeze_path, index=False)

    display_cols = [
        "dataset",
        "scaler_scope",
        "model",
        "config",
        "channel_rule",
        "band_rule",
        "k",
        "n_gate_passing_candidates",
        "cv_selected_balanced_accuracy",
        "cv_selected_std",
        "cv_selected_threshold",
        "best_k",
        "best_cv_selected_balanced_accuracy",
        "near_tie_margin",
        "selection_rule",
    ]
    view = freeze_df[display_cols].copy()
    for col in ["cv_selected_balanced_accuracy", "cv_selected_std", "best_cv_selected_balanced_accuracy", "near_tie_margin"]:
        view[col] = view[col].map(lambda x: f"{float(x):.4f}")
    md_path.write_text(
        "# Formal Train-CV Ensemble Size-Curve Freeze\n\n"
        "This is train-CV only. Held-out final test remains unused. For each "
        "eligible per-model candidate pool, k=1..Kmax was evaluated from "
        "gate-passing candidates. The frozen ensemble size is the smallest k "
        "within one-SE-style margin of the best train-CV ensemble size.\n\n"
        + markdown_table(view)
        + "\n",
        encoding="utf-8",
    )
    print(f"Saved: {curve_path}")
    print(f"Saved: {freeze_path}")
    print(f"Saved: {md_path}")


if __name__ == "__main__":
    main()
