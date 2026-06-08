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
class GbdtSpaceCase:
    name: str
    base_tag: str
    raw_payload: str
    base_features: str
    window: str
    channel_cumulative: str
    channel_min_n: str
    channel_rule: str
    band_k: str
    band_rule: str
    drop_modes: tuple[str, ...]
    precomputed_drop_features: str | None = None
    exploratory_drop_sensitivity: bool = False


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
    "expanded_gb3": GbdtSpaceCase(
        name="expanded_gb3",
        base_tag=EXPANDED_TAG,
        raw_payload=EXPANDED_RAW,
        base_features=EXPANDED_FEATURES,
        window="w40_s20",
        channel_cumulative="0.60",
        channel_min_n="10",
        channel_rule="chcum60min10",
        band_k="3",
        band_rule="bandk3",
        drop_modes=("recdrop4", "recdrop5", "recdrop7"),
        precomputed_drop_features=EXPANDED_PRECOMPUTED,
        exploratory_drop_sensitivity=True,
    ),
    "orig_gb3": GbdtSpaceCase(
        name="orig_gb3",
        base_tag=ORIG_TAG,
        raw_payload=ORIG_RAW,
        base_features=ORIG_FEATURES,
        window="w60_s60",
        channel_cumulative="0.60",
        channel_min_n="10",
        channel_rule="chcum60min10",
        band_k="4",
        band_rule="bandk4",
        drop_modes=("drop4", "drop6", "drop7"),
        exploratory_drop_sensitivity=True,
    ),
}

PROFILES = ("current", "mild_relax", "moderate_relax", "bounded_mild")


def build_command(
    case: GbdtSpaceCase,
    profile: str,
    n_candidates: int,
    *,
    allow_exploratory_drop: bool,
) -> tuple[list[str], str]:
    run_tag = (
        f"sens_space_{profile}_{case.name}_balacc_"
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
        "gb3",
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
        profile,
        "--boosting-rounds",
        "500",
        "--early",
        "45",
        "--ens-num",
        "3",
        "--overfit-penalty-weight",
        "0.58",
        "--candidate-selection-rule",
        "gate_additive",
        "--candidate-min-val-acc",
        "0.76",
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
        "2",
    ]
    if case.precomputed_drop_features:
        cmd.extend(["--precomputed-drop-features", case.precomputed_drop_features])
    if case.exploratory_drop_sensitivity and allow_exploratory_drop:
        cmd.append("--allow-channel-drop-sensitivity")
    return cmd, str(summary_path)


def run_case(
    case: GbdtSpaceCase,
    *,
    profile: str,
    n_candidates: int,
    dry_run: bool,
    allow_exploratory_drop: bool,
) -> None:
    if case.exploratory_drop_sensitivity and not allow_exploratory_drop:
        raise RuntimeError(
            f"{case.name} is configured with recursive channel-drop candidates. "
            "Primary pipeline policy now requires no-channel-drop artifacts. "
            "Use --allow-exploratory-drop only for explicitly labeled exploratory sensitivity."
        )
    cmd, summary_path = build_command(
        case,
        profile,
        n_candidates,
        allow_exploratory_drop=allow_exploratory_drop,
    )
    if not dry_run and (PROJECT_ROOT / summary_path).exists():
        print(f"Skipping completed search-space sensitivity case: {summary_path}", flush=True)
        return
    print("\n" + "#" * 100, flush=True)
    print(
        f"GBDT search-space sensitivity: {case.name}, profile={profile}, "
        f"n_candidates={n_candidates}, {case.window}/{case.channel_rule}/{case.band_rule}",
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
    parser = argparse.ArgumentParser(description="Run GB3 search-space sensitivity checks.")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--n-candidates", type=int, default=25)
    parser.add_argument("--cases", default=",".join(CASES), help="Comma-separated case names.")
    parser.add_argument(
        "--allow-exploratory-drop",
        action="store_true",
        help="Allow recdrop/drop sensitivity runs. Do not use for primary no-channel-drop pipeline.",
    )
    parser.add_argument(
        "--profiles",
        default="bounded_mild",
        help="Comma-separated profiles. Use current,mild_relax,moderate_relax,bounded_mild if desired.",
    )
    args = parser.parse_args()

    selected_cases = [item.strip() for item in args.cases.split(",") if item.strip()]
    selected_profiles = [item.strip() for item in args.profiles.split(",") if item.strip()]
    unknown_cases = [item for item in selected_cases if item not in CASES]
    unknown_profiles = [item for item in selected_profiles if item not in PROFILES]
    if unknown_cases or unknown_profiles:
        raise ValueError(f"Unknown cases={unknown_cases}, profiles={unknown_profiles}")

    for case_name in selected_cases:
        for profile in selected_profiles:
            run_case(
                CASES[case_name],
                profile=profile,
                n_candidates=args.n_candidates,
                dry_run=args.dry_run,
                allow_exploratory_drop=args.allow_exploratory_drop,
            )


if __name__ == "__main__":
    main()
