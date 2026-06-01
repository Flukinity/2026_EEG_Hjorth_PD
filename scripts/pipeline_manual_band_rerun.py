from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from pipeline_candidate_eval import evaluate_candidates
from pipeline_ensemble import ensemble_cv, select_diverse_ensemble_candidates
from pipeline_features import filter_feature_subset
from pipeline_final_eval import final_test
from pipeline_io import band_names, channel_names, infer_layout, load_pickle, save_pickle
from pipeline_params import sample_params
from pipeline_tagging import parse_config_overrides, parse_manual_band_k
from run_grid_helpers import print_run_banner


def resolve_config_key(root: Path, source_tag: str, mode: str, config_overrides: dict[str, str]) -> str:
    if mode in config_overrides:
        return config_overrides[mode]

    step1 = pd.read_csv(root / f"step1_window_step_results_{source_tag}.csv")
    step_summary = (
        step1.groupby(["Config", "Window", "Step"])
        .agg(
            Avg_CV_Acc=("Avg_CV_Acc", "mean"),
            Gap=("Gap", "mean"),
            Selection_Score=("Selection_Score", "mean"),
        )
        .reset_index()
        .sort_values(["Selection_Score", "Avg_CV_Acc", "Gap"], ascending=[False, False, True])
    )
    return str(step_summary.iloc[0]["Config"])


def run_one(args: argparse.Namespace, mode: str, y_train: np.ndarray, y_test: np.ndarray) -> dict:
    root = args.processed_dir
    source_tag = f"{args.base_tag}_{mode}_{args.source_run_tag}"
    out_tag = f"{args.base_tag}_{mode}_{args.output_run_tag}"
    manual_k = parse_manual_band_k(args.manual_band_k)
    config_overrides = parse_config_overrides(args.config_overrides)
    if mode not in manual_k:
        raise ValueError(f"{mode} is missing from --manual-band-k")

    print_run_banner(f"Manual band rerun {mode}: {source_tag} -> {out_tag}")

    feature_db = load_pickle(root / f"unified_features_cut_bands_{source_tag}.pkl")
    config_key = resolve_config_key(root, source_tag, mode, config_overrides)

    selected_channels = load_pickle(root / f"selected_channels_{source_tag}.pkl")
    ranked_bands = pd.read_csv(root / f"step3_band_importance_{source_tag}.csv", index_col=0).sort_values(
        "Weighted_Avg", ascending=False
    )
    k = max(args.min_bands, min(int(manual_k[mode]), len(ranked_bands)))
    selected_bands = ranked_bands.index[:k].tolist()

    save_pickle(selected_channels, root / f"selected_channels_{out_tag}.pkl")
    save_pickle(selected_bands, root / f"selected_bands_{out_tag}.pkl")
    print(f"Config: {config_key}", flush=True)
    print(f"Channels: {len(selected_channels)} reused from {source_tag}", flush=True)
    print(f"Bands top-{k}: {selected_bands}", flush=True)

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

    params_by_model = sample_params(args.n_candidates, base_seed=args.base_seed)
    save_pickle(params_by_model, root / f"step4_best_models_top10_{out_tag}.pkl")

    candidate_path = root / f"step4_candidate_scores_{out_tag}.csv"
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
    )
    ensemble_candidates = select_diverse_ensemble_candidates(
        candidates_all,
        ens_num=args.ens_num,
        min_val_delta=args.ensemble_min_val_delta,
        max_gap=args.ensemble_max_gap,
        max_per_model_type=args.ensemble_max_per_model_type,
    )
    ensemble_candidates.to_csv(root / f"step4_ensemble_candidates_{out_tag}.csv", index=False)

    ensemble_cv_mean, ensemble_cv_std, threshold, threshold_df = ensemble_cv(
        x_train_subjects,
        y_train,
        ensemble_candidates,
        params_by_model,
        rounds=args.boosting_rounds,
        early=args.early,
        output_path=root / f"step4_ensemble_threshold_cv_{out_tag}.csv",
    )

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
        output_path=root / f"test_subject_predictions_{out_tag}.csv",
    )

    best_candidate = candidates_all.iloc[0]
    result = {
        "drop_mode": mode,
        "source_tag": source_tag,
        "experiment_tag": out_tag,
        "config": config_key,
        "n_channels_selected": len(selected_channels),
        "n_bands_selected": len(selected_bands),
        "band_selection_method": "manual_top_k",
        "selected_bands": "|".join(selected_bands),
        "candidate_selection_rule": args.candidate_selection_rule,
        "candidate_min_val_acc": float(args.candidate_min_val_acc),
        "candidate_max_gap": float(args.candidate_max_gap),
        "candidate_min_train_acc": float(args.candidate_min_train_acc),
        "candidate_gap_scale": float(args.candidate_gap_scale),
        "candidate_val_std_scale": float(args.candidate_val_std_scale),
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
    (root / f"drop_result_{out_tag}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Done {out_tag}: CV={ensemble_cv_mean:.4f}, Test={test_acc:.4f}, PD recall={result['test_pd_recall']:.4f}", flush=True)
    return result
