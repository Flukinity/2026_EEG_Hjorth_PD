from __future__ import annotations

import argparse
from pathlib import Path

from pipeline_model_registry import supported_model_sets


def parse_drop_mode_comparison_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Automated drop-mode comparison for tune2 EEG PD experiments.")
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--raw-payload", type=Path, default=Path("data/processed/paper_raw_standardized_data_0p3_30.pkl"))
    parser.add_argument("--base-features", type=Path, default=Path("data/processed/unified_features_cut_bands_0p3_30hz_0_30hz.pkl"))
    parser.add_argument("--base-tag", default="0p3_30hz_0_30hz")
    parser.add_argument("--run-tag", default="auto", help="Suffix added to output tags. Use empty string to overwrite canonical drop tags.")
    parser.add_argument("--model-set", choices=supported_model_sets(), default="gb3")
    add_primary_metric_arg(parser)
    parser.add_argument("--step1-subject-aggregates", action="store_true")
    parser.add_argument("--importance-subject-aggregates", action="store_true")
    parser.add_argument("--drop-modes", default="drop4,drop6,drop7")
    parser.add_argument(
        "--allow-channel-drop-sensitivity",
        action="store_true",
        help=(
            "Allow non-empty channel-drop modes. Primary pipeline policy is no-channel-drop; "
            "use this only for explicitly labeled exploratory sensitivity runs."
        ),
    )
    parser.add_argument(
        "--precomputed-drop-features",
        default="",
        help=(
            "Optional mapping of drop mode to precomputed feature DB, e.g. "
            "recdrop4:path4.pkl,recdrop5:path5.pkl. When provided, the drop "
            "feature DB is loaded instead of rebuilt/saved."
        ),
    )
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
    parser.add_argument(
        "--param-profile",
        choices=["current", "mild_relax", "moderate_relax", "bounded_mild", "literature_bounded", "all6_regularized"],
        default="current",
    )
    parser.add_argument("--boosting-rounds", type=int, default=500)
    parser.add_argument("--early", type=int, default=45)
    parser.add_argument("--ens-num", type=int, default=5)
    parser.add_argument(
        "--final-threshold",
        type=int,
        default=0,
        help="Override final ensemble PD-vote threshold. Use 0 for majority threshold from ensemble CV.",
    )
    parser.add_argument("--overfit-penalty-weight", type=float, default=0.58)
    add_candidate_selection_args(parser)
    parser.add_argument(
        "--skip-final-test",
        action="store_true",
        help="Do not run held-out final test. Use during pre-freeze tuning.",
    )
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
    parser.add_argument("--model-set", choices=supported_model_sets(), default="gb3")
    add_primary_metric_arg(parser)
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
    add_candidate_selection_args(parser)
    parser.add_argument("--ensemble-min-val-delta", type=float, default=0.08)
    parser.add_argument("--ensemble-max-gap", type=float, default=0.24)
    parser.add_argument("--ensemble-max-per-model-type", type=int, default=2)
    parser.add_argument(
        "--allow-final-test",
        action="store_true",
        help="Explicitly allow held-out final test evaluation. Do not use during tuning/model selection.",
    )
    return parser.parse_args()


def add_candidate_selection_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--candidate-selection-rule",
        choices=["additive_current", "gate_additive", "multiplicative", "gate_ba_parsimony"],
        default="additive_current",
        help="Train-CV-only candidate ranking rule. Default preserves historical additive scoring.",
    )
    parser.add_argument("--candidate-min-val-acc", type=float, default=0.0)
    parser.add_argument("--candidate-max-gap", type=float, default=1.0)
    parser.add_argument("--candidate-min-train-acc", type=float, default=0.0)
    parser.add_argument("--candidate-gap-scale", type=float, default=0.30)
    parser.add_argument("--candidate-val-std-scale", type=float, default=0.20)


def add_primary_metric_arg(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--primary-metric",
        choices=["accuracy", "balanced_accuracy"],
        default="accuracy",
        help="Primary train-CV selection metric. Default preserves historical accuracy-based outputs.",
    )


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
    parser.add_argument(
        "--allow-final-test",
        action="store_true",
        help="Explicitly allow held-out final test evaluation. Do not use during tuning/model selection.",
    )
    return parser.parse_args()


def parse_rebuild_paper_payload_args(unm_choices, default_unm_variant) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rebuild the paper-like UNM/Iowa raw payload.")
    parser.add_argument("--raw-dir", default="data/raw/paper_original/interim")
    parser.add_argument("--output", default="data/processed/paper_raw_standardized_data_0p3_30.pkl")
    parser.add_argument("--unm-variant", choices=unm_choices, default=default_unm_variant)
    parser.add_argument("--fs", type=int, default=500)
    parser.add_argument("--low-hz", type=float, default=0.3)
    parser.add_argument("--high-hz", type=float, default=30.0)
    parser.add_argument("--min-required-len", type=int, default=5_000)
    parser.add_argument(
        "--include-cpz",
        action="store_true",
        help="Keep CPz/Pz if it is common. By default it is excluded to match the 62-channel paper payload.",
    )
    return parser.parse_args()


def parse_rebuild_expanded_iowa_train_payload_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rebuild expanded Iowa-train/Jim-test payload from master_df.")
    parser.add_argument("--master-df", type=Path, default=Path("data/processed/master_df.pkl"))
    parser.add_argument("--output", type=Path, default=Path("data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30.pkl"))
    parser.add_argument("--fs", type=int, default=500)
    parser.add_argument("--low-hz", type=float, default=0.3)
    parser.add_argument("--high-hz", type=float, default=30.0)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--iowa-input-scale",
        type=float,
        default=1e6,
        help="Scale Iowa/BrainVision rows from master_df to microvolts. Current master_df stores them in volts.",
    )
    parser.add_argument(
        "--jim-input-scale",
        type=float,
        default=1.0,
        help="Scale Jim/UNM .mat rows from master_df. They are already microvolt-scale in the current data.",
    )
    return parser.parse_args()


def parse_make_swapped_expanded_payload_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create expanded payload with Iowa as train and Jim as held-out test.")
    parser.add_argument("--input", type=Path, default=Path("data/processed/raw_standardized_data_v2.pkl"))
    parser.add_argument("--output", type=Path, default=Path("data/processed/expanded_iowa_train_jim_test_raw.pkl"))
    return parser.parse_args()


def parse_upgrade_payload_schema_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Add X_train/X_test keys to an old raw_standardized_data.pkl payload."
    )
    parser.add_argument("input", help="Existing raw_standardized_data.pkl")
    parser.add_argument("output", help="Output path for the upgraded payload")
    parser.add_argument("--dataset-version", default=None)
    parser.add_argument("--train-site", default=None)
    parser.add_argument("--test-site", default=None)
    return parser.parse_args()


def parse_audit_raw_payload_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Audit an EEG raw_standardized_data.pkl payload.")
    parser.add_argument("payload", help="Path to raw_standardized_data.pkl")
    return parser.parse_args()


def parse_payload_snapshot_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Write a read-only JSON snapshot of a raw EEG payload.")
    parser.add_argument("payload", type=Path, help="Path to a raw payload pickle.")
    parser.add_argument("--output", type=Path, default=None, help="Output JSON path. Defaults to reports/payload_snapshots/<payload-stem>.json.")
    parser.add_argument(
        "--include-array-hashes",
        action="store_true",
        help="Include SHA-256 hashes for every subject array. Slower, but useful for strict refactor validation.",
    )
    return parser.parse_args()


def parse_inventory_raw_data_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Summarize raw EEG files in one directory.")
    parser.add_argument("raw_dir", nargs="?", default="data/interim/raw")
    parser.add_argument("--csv", help="Optional CSV path for the detailed inventory table.")
    return parser.parse_args()


def parse_build_unified_features_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build unified Hjorth feature DB from a train/test raw payload.")
    parser.add_argument("--payload", type=Path, required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--low-band", type=int, default=0)
    parser.add_argument("--high-band", type=int, default=30)
    parser.add_argument("--band-width", type=int, default=2)
    parser.add_argument(
        "--artifact-qc-mode",
        choices=[
            "off",
            "minimal_no_extra_rejection",
            "robust_window_qc_mild",
            "robust_window_qc_retention_rescue",
            "robust_window_qc_standard",
            "robust_window_qc_strict",
        ],
        default="off",
        help="Optional train-fitted window-level artifact QC applied before Hjorth feature extraction.",
    )
    parser.add_argument("--qc-report-dir", type=Path, default=Path("reports/qc"))
    parser.add_argument("--max-subjects-per-split", type=int, default=None, help="Smoke-test limit; do not use for formal builds.")
    parser.add_argument("--max-configs", type=int, default=None, help="Smoke-test limit; do not use for formal builds.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned build settings without writing feature DBs.")
    parser.add_argument("--overwrite", action="store_true", help="Allow overwriting an existing output feature DB.")
    parser.add_argument(
        "--hjorth-backend",
        choices=["python", "julia"],
        default="python",
        help="Backend for window-level Hjorth extraction. Julia is experimental and must pass parity checks.",
    )
    parser.add_argument(
        "--julia-work-dir",
        type=Path,
        default=Path("/private/tmp/eeg_hjorth_julia_backend"),
        help="Temporary directory used when --hjorth-backend=julia.",
    )
    return parser.parse_args()


def parse_all6_candidate_tuning_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Tune all-six-model candidate/seed settings after all-on feature selection.")
    parser.add_argument("--candidate-grid", default="20,25,30")
    parser.add_argument("--seed-grid", default="42,123")
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument(
        "--allow-final-test",
        action="store_true",
        help="Explicitly allow held-out final test evaluation. Do not use during tuning/model selection.",
    )
    return parser.parse_args()


def parse_candidate_stability_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run candidate-count/seed stability checks for the selected drop7 pipeline.")
    parser.add_argument("--candidate-grid", default="20,25,30")
    parser.add_argument("--seed-grid", default="42,123,2026")
    parser.add_argument("--drop-modes", default="drop7")
    parser.add_argument("--source-run-tag", default="cfg_w40_s20_q25")
    parser.add_argument("--config-overrides", default="drop7:w40_s20")
    parser.add_argument("--manual-band-k", default="drop7:3")
    parser.add_argument("--summary-prefix", default="drop_compare_summary_0p3_30hz_0_30hz")
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument(
        "--allow-final-test",
        action="store_true",
        help="Explicitly allow held-out final test evaluation. Do not use during tuning/model selection.",
    )
    return parser.parse_args()


def parse_compare_refactor_outputs_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compare saved outputs before/after behavior-preserving refactors."
    )
    parser.add_argument("left", type=Path, help="Baseline file or directory.")
    parser.add_argument("right", type=Path, help="Refactored file or directory.")
    parser.add_argument("--rtol", type=float, default=1e-12)
    parser.add_argument("--atol", type=float, default=1e-12)
    parser.add_argument(
        "--patterns",
        default="*.csv,*.json,*.pkl",
        help="Comma-separated glob patterns when comparing directories.",
    )
    return parser.parse_args()


def parse_rescore_candidates_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rescore saved candidate tables using train-CV-only selection rules.")
    parser.add_argument("input", type=Path, help="Saved step4_candidate_scores_*.csv file.")
    parser.add_argument("--output", type=Path, default=None, help="Output CSV path. Defaults to <input-stem>_rescored.csv.")
    parser.add_argument("--overfit-penalty-weight", type=float, default=0.58)
    add_candidate_selection_args(parser)
    return parser.parse_args()


def parse_adversarial_channel_ranking_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rank domain-separating channels across window/step configs.")
    parser.add_argument("--features", type=Path, required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--max-drop", type=int, default=7)
    parser.add_argument("--max-configs", type=int, default=20)
    parser.add_argument("--drop-channels", default="", help="Comma-separated 0-based channels to remove before AUC evaluation.")
    parser.add_argument("--recursive-drop", action="store_true", help="Drop channels one by one, re-ranking after each drop.")
    parser.add_argument(
        "--target-mean-auc",
        type=float,
        default=None,
        help="Stop recursive dropping once mean adversarial AUC is at or below this value.",
    )
    return parser.parse_args()


def parse_feature_subset_sweep_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Diagnostic train-CV sweep over channel and band subset sizes.")
    parser.add_argument("--features", type=Path, required=True)
    parser.add_argument("--raw-payload", type=Path, default=Path("data/processed/paper_raw_standardized_data_0p3_30.pkl"))
    parser.add_argument("--step1-results", type=Path, required=True)
    parser.add_argument("--channels", type=Path, required=True)
    parser.add_argument("--bands", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--config", default=None, help="Window/step config such as w60_s30. Defaults to best Step 1 row.")
    parser.add_argument("--ch-grid", default="20,25,30,35")
    parser.add_argument("--band-grid", default="2,3,4,5")
    parser.add_argument(
        "--model-set",
        choices=["all5", "gb3"],
        default="all5",
        help="Model families used in this diagnostic sweep. Default preserves historical behavior.",
    )
    add_primary_metric_arg(parser)
    parser.add_argument(
        "--expected-band-count",
        type=int,
        default=None,
        help="Fail fast if the feature DB does not contain this many bands.",
    )
    parser.add_argument("--cv-splits", type=int, default=5)
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument("--overfit-penalty-weight", type=float, default=0.50)
    parser.add_argument("--subset-penalty-weight", type=float, default=0.01)
    return parser.parse_args()
