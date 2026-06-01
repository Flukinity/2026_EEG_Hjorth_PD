from __future__ import annotations

import argparse
from pathlib import Path


def parse_drop_mode_comparison_args() -> argparse.Namespace:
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


def parse_manual_band_rerun_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rerun model tuning/test using auto analysis but manual band top-k choices.")
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--raw-payload", type=Path, default=Path("data/processed/paper_raw_standardized_data_0p3_30.pkl"))
    parser.add_argument("--base-tag", default="0p3_30hz_0_30hz")
    parser.add_argument("--model-set", choices=["gb3", "all6"], default="gb3")
    parser.add_argument("--source-run-tag", default="auto")
    parser.add_argument("--output-run-tag", default="manualk")
    parser.add_argument("--drop-modes", default="drop4,drop6,drop7")
    parser.add_argument("--manual-band-k", default="drop4:4,drop6:3,drop7:3")
    parser.add_argument("--config-overrides", default="", help="Optional per-drop config override, e.g. drop7:w40_s20.")
    parser.add_argument("--min-bands", type=int, default=3)
    parser.add_argument("--n-candidates", type=int, default=50)
    parser.add_argument("--base-seed", type=int, default=42)
    parser.add_argument("--boosting-rounds", type=int, default=500)
    parser.add_argument("--early", type=int, default=45)
    parser.add_argument("--ens-num", type=int, default=5)
    parser.add_argument("--overfit-penalty-weight", type=float, default=0.58)
    parser.add_argument("--ensemble-min-val-delta", type=float, default=0.08)
    parser.add_argument("--ensemble-max-gap", type=float, default=0.24)
    parser.add_argument("--ensemble-max-per-model-type", type=int, default=2)
    return parser.parse_args()


def parse_saved_ensemble_eval_args() -> argparse.Namespace:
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
