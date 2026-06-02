from __future__ import annotations

import argparse

import pandas as pd

from eeg_pd_hjorth.payload import label_to_binary, normalize_payload
from pipeline_drop_runner import DROP_CHANNEL_PRESETS, run_one_drop_mode
from pipeline_io import load_pickle
from pipeline_model_registry import set_enabled_models
from pipeline_tagging import parse_list


def run_drop_mode_comparison(args: argparse.Namespace) -> pd.DataFrame:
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
