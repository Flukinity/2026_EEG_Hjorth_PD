from __future__ import annotations

import argparse
import os
import warnings
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/matplotlib")

import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.payload import label_to_binary, normalize_payload
from pipeline_drop_runner import DROP_CHANNEL_PRESETS, run_one_drop_mode
from pipeline_io import load_pickle
from pipeline_model_registry import set_enabled_models
from pipeline_tagging import parse_list

warnings.filterwarnings("ignore")
warnings.filterwarnings("ignore", message=".*sklearn.utils.parallel.delayed.*")
warnings.filterwarnings("ignore", message="X does not have valid feature names.*")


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
