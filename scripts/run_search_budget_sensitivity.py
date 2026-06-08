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
class SensitivityCase:
    name: str
    base_tag: str
    raw_payload: str
    base_features: str
    model_set: str
    param_profile: str
    window: str
    channel_cumulative: str
    channel_min_n: str
    channel_rule: str
    band_k: str
    band_rule: str
    drop_modes: tuple[str, ...]
    precomputed_drop_features: str | None = None
    exploratory_drop_sensitivity: bool = True


EXPANDED_TAG = "expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz"
EXPANDED_RAW = "data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl"
EXPANDED_FEATURES = f"data/processed/unified_features_cut_bands_{EXPANDED_TAG}.pkl"
EXPANDED_PRECOMPUTED = ",".join(
    [
        f"recdrop4:data/processed/unified_features_cut_bands_{EXPANDED_TAG}_formal_recdrop4.pkl",
        f"recdrop5:data/processed/unified_features_cut_bands_{EXPANDED_TAG}_formal_recdrop5.pkl",
        f"recdrop7:data/processed/unified_features_cut_bands_{EXPANDED_TAG}_formal_recdrop7.pkl",
    ]
)

ORIG_TAG = "0p3_30hz_0_30hz"
ORIG_RAW = "data/processed/paper_raw_standardized_data_0p3_30.pkl"
ORIG_FEATURES = f"data/processed/unified_features_cut_bands_{ORIG_TAG}.pkl"


CASES = {
    "expanded_gb3": SensitivityCase(
        name="expanded_gb3",
        base_tag=EXPANDED_TAG,
        raw_payload=EXPANDED_RAW,
        base_features=EXPANDED_FEATURES,
        model_set="gb3",
        param_profile="current",
        window="w40_s20",
        channel_cumulative="0.60",
        channel_min_n="10",
        channel_rule="chcum60min10",
        band_k="3",
        band_rule="bandk3",
        drop_modes=("recdrop4", "recdrop5", "recdrop7"),
        precomputed_drop_features=EXPANDED_PRECOMPUTED,
    ),
    "expanded_all6": SensitivityCase(
        name="expanded_all6",
        base_tag=EXPANDED_TAG,
        raw_payload=EXPANDED_RAW,
        base_features=EXPANDED_FEATURES,
        model_set="all6",
        param_profile="all6_regularized",
        window="w40_s20",
        channel_cumulative="0.60",
        channel_min_n="10",
        channel_rule="chcum60min10",
        band_k="3",
        band_rule="bandk3",
        drop_modes=("recdrop4", "recdrop5", "recdrop7"),
        precomputed_drop_features=EXPANDED_PRECOMPUTED,
    ),
    "orig_gb3": SensitivityCase(
        name="orig_gb3",
        base_tag=ORIG_TAG,
        raw_payload=ORIG_RAW,
        base_features=ORIG_FEATURES,
        model_set="gb3",
        param_profile="current",
        window="w60_s60",
        channel_cumulative="0.60",
        channel_min_n="10",
        channel_rule="chcum60min10",
        band_k="4",
        band_rule="bandk4",
        drop_modes=("drop4", "drop6", "drop7"),
    ),
    "orig_all6": SensitivityCase(
        name="orig_all6",
        base_tag=ORIG_TAG,
        raw_payload=ORIG_RAW,
        base_features=ORIG_FEATURES,
        model_set="all6",
        param_profile="all6_regularized",
        window="w60_s60",
        channel_cumulative="0.60",
        channel_min_n="10",
        channel_rule="chcum60min10",
        band_k="3",
        band_rule="bandk3",
        drop_modes=("drop4", "drop6", "drop7"),
    ),
}


def candidate_thresholds(model_set: str) -> tuple[str, str, str, str, str, str]:
    if model_set == "gb3":
        return ("0.76", "0.12", "0.84", "3", "2", "current")
    if model_set == "all6":
        return ("0.79", "0.12", "0.84", "6", "0", "all6_regularized")
    raise ValueError(f"Unknown model_set: {model_set}")


def build_command(case: SensitivityCase, n_candidates: int) -> tuple[list[str], str]:
    min_val, max_gap, min_train, ens_num, max_per_model, _ = candidate_thresholds(case.model_set)
    run_tag = (
        f"sens_n{n_candidates}_{case.name}_balacc_"
        f"{case.window}_{case.channel_rule}_{case.band_rule}"
    )
    summary_path = (
        PROJECT_ROOT
        / "data"
        / "processed"
        / f"drop_compare_summary_{case.base_tag}_{run_tag}.csv"
    )
    config_overrides = ",".join([f"{mode}:{case.window}" for mode in case.drop_modes])
    manual_band_k = ",".join([f"{mode}:{case.band_k}" for mode in case.drop_modes])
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
        ",".join(case.drop_modes),
        "--config-overrides",
        config_overrides,
        "--channel-select-mode",
        "cumulative",
        "--channel-cumulative",
        case.channel_cumulative,
        "--channel-min-n",
        case.channel_min_n,
        "--manual-band-k",
        manual_band_k,
        "--n-candidates",
        str(n_candidates),
        "--base-seed",
        "42",
        "--param-profile",
        case.param_profile,
        "--boosting-rounds",
        "500",
        "--early",
        "45",
        "--ens-num",
        ens_num,
        "--overfit-penalty-weight",
        "0.58",
        "--candidate-selection-rule",
        "gate_additive",
        "--candidate-min-val-acc",
        min_val,
        "--candidate-max-gap",
        max_gap,
        "--candidate-min-train-acc",
        min_train,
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
        max_per_model,
    ]
    if case.precomputed_drop_features:
        cmd.extend(["--precomputed-drop-features", case.precomputed_drop_features])
    if case.exploratory_drop_sensitivity:
        cmd.append("--allow-channel-drop-sensitivity")
    return cmd, str(summary_path)


def run_case(case: SensitivityCase, *, n_candidates: int, dry_run: bool, allow_exploratory_drop: bool) -> None:
    if case.exploratory_drop_sensitivity and not allow_exploratory_drop:
        raise RuntimeError(
            f"{case.name} is configured with drop/recdrop candidates. "
            "Primary pipeline policy is no-channel-drop. "
            "Use --allow-exploratory-drop only for explicitly labeled exploratory sensitivity."
        )
    cmd, summary_path = build_command(case, n_candidates)
    if not dry_run and (PROJECT_ROOT / summary_path).exists():
        print(f"Skipping completed sensitivity case: {summary_path}", flush=True)
        return
    print("\n" + "#" * 100, flush=True)
    print(
        f"Search-budget sensitivity: {case.name}, n_candidates={n_candidates}, "
        f"{case.window}/{case.channel_rule}/{case.band_rule}",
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
    parser = argparse.ArgumentParser(description="Run n-candidate search-budget sensitivity checks.")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--n-candidates", type=int, default=50)
    parser.add_argument("--cases", default=",".join(CASES), help="Comma-separated case names.")
    parser.add_argument(
        "--allow-exploratory-drop",
        action="store_true",
        help="Allow drop/recdrop search-budget sensitivity. Do not use for primary no-channel-drop selection.",
    )
    args = parser.parse_args()

    selected = [item.strip() for item in args.cases.split(",") if item.strip()]
    unknown = [item for item in selected if item not in CASES]
    if unknown:
        raise ValueError(f"Unknown cases: {unknown}")

    for name in selected:
        run_case(
            CASES[name],
            n_candidates=args.n_candidates,
            dry_run=args.dry_run,
            allow_exploratory_drop=args.allow_exploratory_drop,
        )


if __name__ == "__main__":
    main()
