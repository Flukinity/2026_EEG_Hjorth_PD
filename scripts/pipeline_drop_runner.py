from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from pipeline_candidate_eval import evaluate_candidates
from pipeline_ensemble import ensemble_cv, select_diverse_ensemble_candidates
from pipeline_features import drop_channels_from_feature_db, filter_feature_subset
from pipeline_final_eval import final_test
from pipeline_importance import band_importance, channel_importance
from pipeline_io import band_names, channel_names, infer_layout, load_pickle, save_pickle
from pipeline_params import sample_params
from pipeline_tagging import (
    experiment_tag,
    parse_config_overrides,
    parse_int_list,
    parse_manual_band_k,
)
from pipeline_window_search import step1_window_search

DROP_CHANNEL_PRESETS = {
    "none": [],
    "drop4": [44, 38, 6, 17],
    "drop6": [44, 38, 6, 17, 12, 43],
    "drop7": [44, 38, 6, 17, 12, 43, 5],
    "drop8": [44, 38, 6, 17, 12, 43, 5, 32],
    # Formal expanded Iowa-train/Jim-test recursive adversarial drops.
    # These are kept separate from the historical dropN presets above because
    # the old names were created under earlier channel/order assumptions.
    "recdrop4": [42, 43, 44, 52],
    "recdrop5": [42, 43, 44, 52, 46],
    "recdrop6": [42, 43, 44, 52, 46, 45],
    "recdrop7": [42, 43, 44, 52, 46, 45, 36],
}


def parse_precomputed_drop_features(value: str) -> dict[str, str]:
    mapping: dict[str, str] = {}
    if not value:
        return mapping
    for item in value.split(","):
        if not item.strip():
            continue
        if ":" not in item:
            raise ValueError(f"Invalid precomputed feature mapping {item!r}; expected drop:path")
        drop_mode, path = item.split(":", 1)
        mapping[drop_mode.strip()] = path.strip()
    return mapping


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
    print("=" * 80)

    feature_path = root / f"unified_features_cut_bands_{tag}.pkl"
    precomputed = parse_precomputed_drop_features(getattr(args, "precomputed_drop_features", ""))
    if drop_mode in precomputed:
        feature_path = Path(precomputed[drop_mode])
        feature_db = load_pickle(feature_path)
        print(f"Loaded precomputed feature DB: {feature_path}")
    elif not drop_indices:
        feature_db = base_db
        print("Using base feature DB for no-drop mode; no duplicate feature DB saved.")
    else:
        feature_db = drop_channels_from_feature_db(base_db, drop_indices)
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
            primary_metric=args.primary_metric,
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
        primary_metric=args.primary_metric,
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
        primary_metric=args.primary_metric,
    )
    cv_suggested_threshold = int(threshold_df.iloc[0]["Threshold_PD_votes"])
    if args.final_threshold > 0:
        if args.final_threshold > len(ensemble_candidates):
            raise ValueError(
                f"--final-threshold={args.final_threshold} exceeds ensemble size {len(ensemble_candidates)}"
            )
        threshold = int(args.final_threshold)

    if args.skip_final_test:
        test_acc = np.nan
        report = {
            "HC": {"recall": np.nan, "f1-score": np.nan},
            "PD": {"recall": np.nan, "f1-score": np.nan},
        }
        print("Skipping held-out final test because --skip-final-test was provided.")
    else:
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
            primary_metric=args.primary_metric,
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
        "candidate_selection_rule": args.candidate_selection_rule,
        "primary_metric": args.primary_metric,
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
        "cv_suggested_threshold": cv_suggested_threshold,
        "final_threshold": threshold,
        "final_test_skipped": bool(args.skip_final_test),
        "test_acc": test_acc,
        "test_hc_recall": float(report["HC"]["recall"]),
        "test_pd_recall": float(report["PD"]["recall"]),
        "test_hc_f1": float(report["HC"]["f1-score"]),
        "test_pd_f1": float(report["PD"]["f1-score"]),
    }
    summary_json_path = root / f"drop_result_{tag}.json"
    summary_json_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    if args.skip_final_test:
        print(f"Done {tag}: CV={ensemble_cv_mean:.4f}, final test skipped")
    else:
        print(f"Done {tag}: CV={ensemble_cv_mean:.4f}, Test={test_acc:.4f}, PD recall={result['test_pd_recall']:.4f}")
    return result
