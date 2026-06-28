from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)


@dataclass(frozen=True)
class PrimaryCase:
    name: str
    base_tag: str
    raw_payload: str
    base_features: str
    model_set: str
    param_profile: str
    ens_num: str
    candidate_min_val_acc: str
    ensemble_max_per_model_type: str


EXPANDED_TAG = "expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz"
ORIG_TAG = "0p3_30hz_0_30hz"

CASES = {
    "expanded_gb3": PrimaryCase(
        name="expanded_gb3",
        base_tag=EXPANDED_TAG,
        raw_payload="data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl",
        base_features=f"data/processed/unified_features_cut_bands_{EXPANDED_TAG}.pkl",
        model_set="gb3",
        param_profile="current",
        ens_num="3",
        candidate_min_val_acc="0.76",
        ensemble_max_per_model_type="2",
    ),
    "expanded_all6": PrimaryCase(
        name="expanded_all6",
        base_tag=EXPANDED_TAG,
        raw_payload="data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl",
        base_features=f"data/processed/unified_features_cut_bands_{EXPANDED_TAG}.pkl",
        model_set="all6",
        param_profile="all6_regularized",
        ens_num="6",
        candidate_min_val_acc="0.79",
        ensemble_max_per_model_type="0",
    ),
    "orig_gb3": PrimaryCase(
        name="orig_gb3",
        base_tag=ORIG_TAG,
        raw_payload="data/processed/paper_raw_standardized_data_0p3_30.pkl",
        base_features=f"data/processed/unified_features_cut_bands_{ORIG_TAG}.pkl",
        model_set="gb3",
        param_profile="current",
        ens_num="3",
        candidate_min_val_acc="0.76",
        ensemble_max_per_model_type="2",
    ),
    "orig_all6": PrimaryCase(
        name="orig_all6",
        base_tag=ORIG_TAG,
        raw_payload="data/processed/paper_raw_standardized_data_0p3_30.pkl",
        base_features=f"data/processed/unified_features_cut_bands_{ORIG_TAG}.pkl",
        model_set="all6",
        param_profile="all6_regularized",
        ens_num="6",
        candidate_min_val_acc="0.79",
        ensemble_max_per_model_type="0",
    ),
}

WINDOWS = ("w30_s15", "w40_s20", "w60_s60")
CHANNEL_RULES = {
    "chcum60min10": ("0.60", "10"),
    "chcum80min10": ("0.80", "10"),
}
BAND_RULES = {
    "bandk3": "3",
    "bandk4": "4",
}


def parse_list(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def build_command(
    case: PrimaryCase,
    window: str,
    channel_rule: str,
    band_rule: str,
    n_candidates: int,
    *,
    base_seed: int,
    param_profile: str,
    tag_suffix: str,
) -> tuple[list[str], str]:
    channel_cumulative, channel_min_n = CHANNEL_RULES[channel_rule]
    band_k = BAND_RULES[band_rule]
    suffix = f"_{tag_suffix}" if tag_suffix else ""
    run_tag = (
        f"primary_nodrop_balacc_{case.name}_{window}_{channel_rule}_{band_rule}_"
        f"{param_profile}_n{n_candidates}_seed{base_seed}{suffix}"
    )
    summary_path = (
        PROJECT_ROOT
        / "data"
        / "processed"
        / f"drop_compare_summary_{case.base_tag}_{run_tag}.csv"
    )
    cmd = [
        sys.executable,
        "-W",
        "ignore",
        str(PROJECT_ROOT / "scripts" / "run_drop_mode_comparison.py"),
        "--raw-payload",
        case.raw_payload,
        "--base-features",
        case.base_features,
        "--base-tag",
        case.base_tag,
        "--run-tag",
        run_tag,
        "--model-set",
        case.model_set,
        "--primary-metric",
        "balanced_accuracy",
        "--drop-modes",
        "none",
        "--config-overrides",
        f"none:{window}",
        "--channel-select-mode",
        "cumulative",
        "--channel-cumulative",
        channel_cumulative,
        "--channel-min-n",
        channel_min_n,
        "--manual-band-k",
        f"none:{band_k}",
        "--n-candidates",
        str(n_candidates),
        "--base-seed",
        str(base_seed),
        "--param-profile",
        param_profile,
        "--boosting-rounds",
        "500",
        "--early",
        "45",
        "--ens-num",
        case.ens_num,
        "--overfit-penalty-weight",
        "0.58",
        "--candidate-selection-rule",
        "gate_additive",
        "--candidate-min-val-acc",
        case.candidate_min_val_acc,
        "--candidate-max-gap",
        "0.12",
        "--candidate-min-train-acc",
        "0.84",
        "--candidate-gap-scale",
        "0.30",
        "--candidate-val-std-scale",
        "0.20",
        "--skip-final-test",
        "--ensemble-min-val-delta",
        "0.08",
        "--ensemble-max-gap",
        "0.12",
        "--ensemble-max-per-model-type",
        case.ensemble_max_per_model_type,
    ]
    return cmd, str(summary_path)


def run_batch(
    case: PrimaryCase,
    window: str,
    channel_rule: str,
    band_rule: str,
    *,
    n_candidates: int,
    base_seed: int,
    param_profile: str,
    tag_suffix: str,
    dry_run: bool,
) -> None:
    cmd, summary_path = build_command(
        case,
        window,
        channel_rule,
        band_rule,
        n_candidates,
        base_seed=base_seed,
        param_profile=param_profile,
        tag_suffix=tag_suffix,
    )
    if not dry_run and (PROJECT_ROOT / summary_path).exists():
        print(f"Skipping completed primary no-drop batch: {summary_path}", flush=True)
        return

    print("\n" + "#" * 100, flush=True)
    print(
        f"Primary no-drop train-CV: {case.name}, {window}/{channel_rule}/{band_rule}, "
        f"n_candidates={n_candidates}, seed={base_seed}, profile={param_profile}",
        flush=True,
    )
    print(" ".join(cmd), flush=True)
    if dry_run:
        return

    env = os.environ.copy()
    env["PYTHONWARNINGS"] = "ignore"
    env.setdefault("MPLCONFIGDIR", tempfile.gettempdir())
    subprocess.run(cmd, cwd=PROJECT_ROOT, check=True, env=env)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Legacy group-based no-channel-drop train-CV grids. "
            "Current formal runs should use scripts/run_model_wise_no_drop_grid.py "
            "and scripts/run_model_wise_feature_grid.py unless this script is "
            "explicitly being used as a labeled sensitivity runner."
        )
    )
    parser.add_argument(
        "--allow-legacy-group-runner",
        action="store_true",
        help=(
            "Required acknowledgement that this script is the legacy GB3/all6 "
            "group runner and is not the current formal model-wise entry point."
        ),
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--n-candidates", type=int, default=25)
    parser.add_argument("--base-seed", type=int, default=42)
    parser.add_argument(
        "--param-profile",
        choices=["", "current", "mild_relax", "moderate_relax", "bounded_mild", "literature_bounded", "all6_regularized"],
        default="",
        help="Override the case default parameter profile. Empty string uses the case default.",
    )
    parser.add_argument("--tag-suffix", default="", help="Optional extra suffix for output tags.")
    parser.add_argument("--cases", default="expanded_gb3", help="Comma-separated case names.")
    parser.add_argument("--windows", default=",".join(WINDOWS), help="Comma-separated window configs.")
    parser.add_argument("--channel-rules", default=",".join(CHANNEL_RULES), help="Comma-separated channel rules.")
    parser.add_argument("--band-rules", default=",".join(BAND_RULES), help="Comma-separated band rules.")
    args = parser.parse_args()

    if not args.allow_legacy_group_runner:
        raise SystemExit(
            "Blocked: scripts/run_primary_no_drop_grid.py is a legacy group-based runner. "
            "Use scripts/run_model_wise_no_drop_grid.py for formal native-importance "
            "model-wise runs, or rerun with --allow-legacy-group-runner only for a "
            "clearly labeled sensitivity/legacy batch."
        )

    cases = parse_list(args.cases)
    windows = parse_list(args.windows)
    channel_rules = parse_list(args.channel_rules)
    band_rules = parse_list(args.band_rules)

    unknown_cases = [item for item in cases if item not in CASES]
    unknown_windows = [item for item in windows if item not in WINDOWS]
    unknown_channel_rules = [item for item in channel_rules if item not in CHANNEL_RULES]
    unknown_band_rules = [item for item in band_rules if item not in BAND_RULES]
    if unknown_cases or unknown_windows or unknown_channel_rules or unknown_band_rules:
        raise ValueError(
            "Unknown grid values: "
            f"cases={unknown_cases}, windows={unknown_windows}, "
            f"channel_rules={unknown_channel_rules}, band_rules={unknown_band_rules}"
        )

    for case_name in cases:
        case = CASES[case_name]
        param_profile = args.param_profile or case.param_profile
        for window in windows:
            for channel_rule in channel_rules:
                for band_rule in band_rules:
                    run_batch(
                        case,
                        window,
                        channel_rule,
                        band_rule,
                        n_candidates=args.n_candidates,
                        base_seed=args.base_seed,
                        param_profile=param_profile,
                        tag_suffix=args.tag_suffix,
                        dry_run=args.dry_run,
                    )


if __name__ == "__main__":
    main()
