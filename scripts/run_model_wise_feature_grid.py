from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.payload import label_to_binary, normalize_payload
from pipeline_candidate_eval import evaluate_candidates
from pipeline_ensemble import ensemble_cv, select_diverse_ensemble_candidates
from pipeline_features import filter_feature_subset
from pipeline_io import band_names, channel_names, infer_layout, load_pickle, save_pickle
from pipeline_model_registry import set_enabled_models, supported_model_sets
from pipeline_params import sample_params


def parse_pipe_list(value: str, *, all_values: list[str]) -> list[str]:
    text = str(value).strip()
    if text.lower() == "all":
        return list(all_values)
    items = [item.strip() for item in text.replace(",", "|").split("|") if item.strip()]
    unknown = [item for item in items if item not in all_values]
    if unknown:
        raise ValueError(f"Unknown values {unknown}; allowed examples: {all_values[:5]} ...")
    return items


def load_feature_settings(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = {"setting_id", "config", "channels", "bands"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Feature-settings CSV is missing required columns: {missing}")
    if df["setting_id"].duplicated().any():
        dupes = df.loc[df["setting_id"].duplicated(), "setting_id"].tolist()
        raise ValueError(f"Duplicate setting_id values: {dupes}")
    return df


def write_template(path: Path) -> None:
    rows = [
        {
            "setting_id": "example_all_channels_low_bands",
            "config": "w40_s20",
            "channels": "all",
            "bands": "2-4Hz|4-6Hz|6-8Hz",
            "note": "Edit this template before running real model-wise feature-grid experiments.",
        },
        {
            "setting_id": "example_all_channels_all_bands",
            "config": "w40_s20",
            "channels": "all",
            "bands": "all",
            "note": "Use explicit train-CV-approved candidates only.",
        },
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(path, index=False)
    print(f"Wrote template: {path}")


def evaluate_setting(
    *,
    args: argparse.Namespace,
    row: pd.Series,
    feature_db: dict,
    y_train: np.ndarray,
) -> dict:
    config_key = str(row["config"])
    if config_key not in feature_db:
        raise ValueError(f"Config {config_key!r} is not in feature DB")

    n_bands, n_channels, _ = infer_layout(feature_db, config_key)
    all_channels = channel_names(n_channels)
    all_bands = band_names(n_bands)
    selected_channels = parse_pipe_list(str(row["channels"]), all_values=all_channels)
    selected_bands = parse_pipe_list(str(row["bands"]), all_values=all_bands)
    channel_indices = [all_channels.index(ch) for ch in selected_channels]
    band_indices = [all_bands.index(band) for band in selected_bands]

    x_train_subjects = filter_feature_subset(
        feature_db[config_key]["jim"],
        channel_indices=channel_indices,
        band_indices=band_indices,
        n_bands=n_bands,
        n_channels=n_channels,
    )

    setting_id = str(row["setting_id"])
    tag = f"{args.base_tag}_{args.run_tag}_{args.model_set}_{setting_id}_seed{args.base_seed}"
    root = args.processed_dir
    save_pickle(selected_channels, root / f"selected_channels_{tag}.pkl")
    save_pickle(selected_bands, root / f"selected_bands_{tag}.pkl")

    params_by_model = sample_params(args.n_candidates, base_seed=args.base_seed, profile=args.param_profile)
    save_pickle(params_by_model, root / f"step4_best_models_top10_{tag}.pkl")

    candidate_path = root / f"step4_candidate_scores_{tag}.csv"
    candidates_all = evaluate_candidates(
        x_train_subjects,
        y_train,
        params_by_model,
        output_path=candidate_path,
        rounds=args.boosting_rounds,
        early=args.early,
        overfit_penalty_weight=args.overfit_penalty_weight,
        selection_rule=args.candidate_selection_rule,
        min_val_acc=args.candidate_min_val_acc,
        max_gap=args.candidate_max_gap,
        min_train_acc=args.candidate_min_train_acc,
        gap_scale=args.candidate_gap_scale,
        val_std_scale=args.candidate_val_std_scale,
        primary_metric=args.primary_metric,
    )

    ensemble_candidates = select_diverse_ensemble_candidates(
        candidates_all,
        ens_num=args.ens_num,
        min_val_delta=args.ensemble_min_val_delta,
        max_gap=args.ensemble_max_gap,
        max_per_model_type=0,
    )
    ensemble_candidates.to_csv(root / f"step4_ensemble_candidates_{tag}.csv", index=False)

    threshold_path = root / f"step4_ensemble_threshold_cv_{tag}.csv"
    ensemble_cv_mean, ensemble_cv_std, threshold, threshold_df = ensemble_cv(
        x_train_subjects,
        y_train,
        ensemble_candidates,
        params_by_model,
        rounds=args.boosting_rounds,
        early=args.early,
        output_path=threshold_path,
        primary_metric=args.primary_metric,
    )
    best_candidate = candidates_all.iloc[0]
    result = {
        "setting_id": setting_id,
        "experiment_tag": tag,
        "model_set": args.model_set,
        "config": config_key,
        "n_channels_available": n_channels,
        "n_channels_selected": len(selected_channels),
        "n_bands_selected": len(selected_bands),
        "selected_bands": "|".join(selected_bands),
        "primary_metric": args.primary_metric,
        "candidate_selection_rule": args.candidate_selection_rule,
        "candidate_min_val_acc": float(args.candidate_min_val_acc),
        "candidate_max_gap": float(args.candidate_max_gap),
        "candidate_min_train_acc": float(args.candidate_min_train_acc),
        "best_candidate_model": best_candidate["Model_Type"],
        "best_candidate_val_acc": float(best_candidate["Val_Acc"]),
        "best_candidate_gap": float(best_candidate["Gap"]),
        "ensemble_models": "|".join(ensemble_candidates["Model_Type"].astype(str).tolist()),
        "ensemble_cv_acc": ensemble_cv_mean,
        "ensemble_cv_std": ensemble_cv_std,
        "cv_suggested_threshold": int(threshold_df.iloc[0]["Threshold_PD_votes"]),
        "final_threshold": threshold,
        "final_test_skipped": True,
        "result_status": "completed",
        "failure_reason": "",
    }
    (root / f"modelwise_feature_grid_result_{tag}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Evaluate explicitly provided model-wise feature settings with train-CV only. "
            "Use this for models such as GNB/KNN that should not drive native feature importance."
        )
    )
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--raw-payload", type=Path, default=Path("data/processed/paper_raw_standardized_data_0p3_30.pkl"))
    parser.add_argument("--base-features", type=Path, default=Path("data/processed/unified_features_cut_bands_0p3_30hz_0_30hz.pkl"))
    parser.add_argument("--base-tag", default="0p3_30hz_0_30hz")
    parser.add_argument("--run-tag", required=False, default="modelwise_feature_grid")
    parser.add_argument("--model-set", choices=supported_model_sets())
    parser.add_argument("--feature-settings", type=Path, help="CSV with setting_id,config,channels,bands.")
    parser.add_argument("--write-template", type=Path, help="Write an editable feature-settings CSV template and exit.")
    parser.add_argument("--dry-run", action="store_true", help="Validate settings and print planned rows without fitting models.")
    parser.add_argument("--primary-metric", choices=["accuracy", "balanced_accuracy"], default="balanced_accuracy")
    parser.add_argument(
        "--param-profile",
        choices=["current", "mild_relax", "moderate_relax", "bounded_mild", "literature_bounded", "all6_regularized"],
        default="literature_bounded",
    )
    parser.add_argument("--n-candidates", type=int, default=60)
    parser.add_argument("--base-seed", type=int, default=42)
    parser.add_argument("--boosting-rounds", type=int, default=500)
    parser.add_argument("--early", type=int, default=45)
    parser.add_argument("--ens-num", type=int, default=3)
    parser.add_argument("--overfit-penalty-weight", type=float, default=0.58)
    parser.add_argument(
        "--candidate-selection-rule",
        choices=["additive_current", "gate_additive", "multiplicative", "gate_ba_parsimony"],
        default="gate_ba_parsimony",
    )
    parser.add_argument("--candidate-min-val-acc", type=float, default=0.76)
    parser.add_argument("--candidate-max-gap", type=float, default=0.12)
    parser.add_argument("--candidate-min-train-acc", type=float, default=0.84)
    parser.add_argument("--candidate-gap-scale", type=float, default=0.30)
    parser.add_argument("--candidate-val-std-scale", type=float, default=0.20)
    parser.add_argument("--ensemble-min-val-delta", type=float, default=0.08)
    parser.add_argument("--ensemble-max-gap", type=float, default=0.12)
    args = parser.parse_args()

    if args.write_template:
        write_template(args.write_template)
        return
    if not args.model_set:
        raise SystemExit("--model-set is required unless --write-template is used")
    if not args.feature_settings:
        raise SystemExit("--feature-settings is required unless --write-template is used")

    set_enabled_models(args.model_set)
    settings = load_feature_settings(args.feature_settings)

    if args.dry_run:
        print(f"Dry run: {len(settings)} feature settings for model_set={args.model_set}")
        print(settings[["setting_id", "config", "channels", "bands"]].to_string(index=False))
        return

    args.processed_dir.mkdir(parents=True, exist_ok=True)
    raw_payload = normalize_payload(load_pickle(args.raw_payload))
    y_train = label_to_binary(raw_payload["y_train"])
    feature_db = load_pickle(args.base_features)

    results = []
    for _, row in settings.iterrows():
        try:
            print(f"Evaluating setting: {row['setting_id']} ({args.model_set})", flush=True)
            results.append(evaluate_setting(args=args, row=row, feature_db=feature_db, y_train=y_train))
        except (KeyError, ValueError) as exc:
            results.append(
                {
                    "setting_id": str(row.get("setting_id", "")),
                    "experiment_tag": "",
                    "model_set": args.model_set,
                    "config": row.get("config", np.nan),
                    "ensemble_cv_acc": np.nan,
                    "ensemble_cv_std": np.nan,
                    "result_status": "ineligible",
                    "failure_reason": str(exc),
                    "final_test_skipped": True,
                }
            )

    summary = pd.DataFrame(results).sort_values(
        ["ensemble_cv_acc", "ensemble_cv_std"],
        ascending=[False, True],
        na_position="last",
    )
    summary_path = args.processed_dir / f"modelwise_feature_grid_summary_{args.base_tag}_{args.run_tag}_{args.model_set}.csv"
    summary.to_csv(summary_path, index=False)
    print("\nModel-wise feature-grid summary")
    print(summary.to_string(index=False))
    print(f"\nSaved: {summary_path}")


if __name__ == "__main__":
    main()
