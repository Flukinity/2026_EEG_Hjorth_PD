from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from eeg_pd_hjorth.payload import label_to_binary, normalize_payload
from pipeline_drop_runner import DROP_CHANNEL_PRESETS, run_one_drop_mode
from pipeline_io import load_pickle
from pipeline_model_registry import set_enabled_models
from pipeline_tagging import experiment_tag, parse_list


def _ineligible_drop_result(args: argparse.Namespace, drop_mode: str, error: Exception) -> dict:
    tag = experiment_tag(args.base_tag, drop_mode, args.run_tag)
    candidate_path = args.processed_dir / f"step4_candidate_scores_{tag}.csv"
    best_candidate = None
    if candidate_path.exists():
        candidates = pd.read_csv(candidate_path)
        if len(candidates) > 0:
            best_candidate = candidates.iloc[0]

    def candidate_value(column: str, default=np.nan):
        if best_candidate is None or column not in best_candidate:
            return default
        return best_candidate[column]

    return {
        "drop_mode": drop_mode,
        "experiment_tag": tag,
        "config": np.nan,
        "window": np.nan,
        "step": np.nan,
        "n_channels_available": np.nan,
        "n_channels_selected": np.nan,
        "channel_selection_mode": args.channel_select_mode,
        "channel_cumulative_ratio": np.nan,
        "n_bands_selected": np.nan,
        "band_selection_method": np.nan,
        "selected_bands": np.nan,
        "param_profile": args.param_profile,
        "candidate_selection_rule": args.candidate_selection_rule,
        "primary_metric": args.primary_metric,
        "candidate_min_val_acc": float(args.candidate_min_val_acc),
        "candidate_max_gap": float(args.candidate_max_gap),
        "candidate_min_train_acc": float(args.candidate_min_train_acc),
        "candidate_gap_scale": float(args.candidate_gap_scale),
        "candidate_val_std_scale": float(args.candidate_val_std_scale),
        "best_candidate_model": candidate_value("Model_Type"),
        "best_candidate_val_acc": candidate_value("Val_Acc"),
        "best_candidate_gap": candidate_value("Gap"),
        "ensemble_models": "",
        "ensemble_cv_acc": np.nan,
        "ensemble_cv_std": np.nan,
        "cv_suggested_threshold": np.nan,
        "final_threshold": np.nan,
        "final_test_skipped": bool(args.skip_final_test),
        "test_acc": np.nan,
        "test_hc_recall": np.nan,
        "test_pd_recall": np.nan,
        "test_hc_f1": np.nan,
        "test_pd_f1": np.nan,
        "result_status": "ineligible",
        "failure_reason": str(error),
    }


def run_drop_mode_comparison(args: argparse.Namespace) -> pd.DataFrame:
    set_enabled_models(args.model_set)
    args.processed_dir.mkdir(parents=True, exist_ok=True)
    drop_modes = parse_list(args.drop_modes)
    unknown = [mode for mode in drop_modes if mode not in DROP_CHANNEL_PRESETS]
    if unknown:
        raise ValueError(f"Unknown drop modes: {unknown}. Available: {sorted(DROP_CHANNEL_PRESETS)}")
    non_empty_drop_modes = [mode for mode in drop_modes if DROP_CHANNEL_PRESETS[mode]]
    if non_empty_drop_modes and not args.allow_channel_drop_sensitivity:
        raise RuntimeError(
            "Primary pipeline policy is no-channel-drop. "
            f"Blocked non-empty channel-drop modes: {non_empty_drop_modes}. "
            "Use --drop-modes none for primary runs, or add "
            "--allow-channel-drop-sensitivity only for explicitly labeled exploratory sensitivity."
        )

    raw_payload = normalize_payload(load_pickle(args.raw_payload))
    y_train = label_to_binary(raw_payload["y_train"])
    y_test = label_to_binary(raw_payload["y_test"])
    base_db = load_pickle(args.base_features)

    results = []
    for drop_mode in drop_modes:
        try:
            result = run_one_drop_mode(args, drop_mode, base_db, y_train, y_test)
            result.setdefault("result_status", "completed")
            result.setdefault("failure_reason", "")
            results.append(result)
        except ValueError as exc:
            if "No candidates passed the configured gates" not in str(exc):
                raise
            print(f"Marking {drop_mode} as ineligible: {exc}")
            results.append(_ineligible_drop_result(args, drop_mode, exc))

    summary = pd.DataFrame(results).sort_values(
        ["ensemble_cv_acc", "ensemble_cv_std"],
        ascending=[False, True],
    )
    suffix = f"_{args.run_tag}" if args.run_tag else ""
    summary_path = args.processed_dir / f"drop_compare_summary_{args.base_tag}{suffix}.csv"
    summary.to_csv(summary_path, index=False)
    print("\nComparison summary")
    print(summary.to_string(index=False))
    print(f"\nSaved: {summary_path}")
    return summary
