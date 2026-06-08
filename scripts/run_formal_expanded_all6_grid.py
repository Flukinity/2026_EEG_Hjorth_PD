from __future__ import annotations

import argparse
import subprocess
import sys

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)


BASE_TAG = "expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz"
RAW_PAYLOAD = "data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl"
BASE_FEATURES = f"data/processed/unified_features_cut_bands_{BASE_TAG}.pkl"
PRECOMPUTED = ",".join(
    [
        f"recdrop4:data/processed/unified_features_cut_bands_{BASE_TAG}_formal_recdrop4.pkl",
        f"recdrop5:data/processed/unified_features_cut_bands_{BASE_TAG}_formal_recdrop5.pkl",
        f"recdrop7:data/processed/unified_features_cut_bands_{BASE_TAG}_formal_recdrop7.pkl",
    ]
)

WINDOWS = ["w30_s15", "w40_s20", "w60_s60"]
CHANNEL_RULES = {
    "chcum60min10": ("0.60", "10"),
    "chcum80min10": ("0.80", "10"),
}
BAND_RULES = {
    "bandk3": "3",
    "bandk4": "4",
}


def run_batch(window: str, channel_rule: str, band_rule: str, *, dry_run: bool, allow_exploratory_drop: bool) -> None:
    if not allow_exploratory_drop:
        raise RuntimeError(
            "This legacy formal grid uses recdrop candidates. Primary pipeline policy is no-channel-drop. "
            "Use --allow-exploratory-drop only for explicitly labeled exploratory sensitivity."
        )
    channel_cumulative, channel_min_n = CHANNEL_RULES[channel_rule]
    band_k = BAND_RULES[band_rule]
    run_tag = f"formal_all6_balacc_{window}_{channel_rule}_{band_rule}"
    summary_path = PROJECT_ROOT / "data" / "processed" / f"drop_compare_summary_{BASE_TAG}_{run_tag}.csv"
    if summary_path.exists() and not dry_run:
        print(f"Skipping completed batch: {summary_path}", flush=True)
        return
    config_overrides = ",".join([f"{mode}:{window}" for mode in ["recdrop4", "recdrop5", "recdrop7"]])
    manual_band_k = ",".join([f"{mode}:{band_k}" for mode in ["recdrop4", "recdrop5", "recdrop7"]])

    cmd = [
        sys.executable,
        "-W",
        "ignore",
        str(PROJECT_ROOT / "scripts" / "run_drop_mode_comparison.py"),
        "--raw-payload",
        RAW_PAYLOAD,
        "--base-features",
        BASE_FEATURES,
        "--base-tag",
        BASE_TAG,
        "--run-tag",
        run_tag,
        "--model-set",
        "all6",
        "--primary-metric",
        "balanced_accuracy",
        "--drop-modes",
        "recdrop4,recdrop5,recdrop7",
        "--precomputed-drop-features",
        PRECOMPUTED,
        "--config-overrides",
        config_overrides,
        "--channel-select-mode",
        "cumulative",
        "--channel-cumulative",
        channel_cumulative,
        "--channel-min-n",
        channel_min_n,
        "--manual-band-k",
        manual_band_k,
        "--n-candidates",
        "25",
        "--base-seed",
        "42",
        "--param-profile",
        "all6_regularized",
        "--boosting-rounds",
        "500",
        "--early",
        "45",
        "--ens-num",
        "6",
        "--overfit-penalty-weight",
        "0.58",
        "--candidate-selection-rule",
        "gate_additive",
        "--candidate-min-val-acc",
        "0.79",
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
        "0",
        "--allow-channel-drop-sensitivity",
    ]
    print("\n" + "#" * 100, flush=True)
    print(f"Batch: window={window}, channel_rule={channel_rule}, band_rule={band_rule}", flush=True)
    print(" ".join(cmd), flush=True)
    if dry_run:
        return
    subprocess.run(cmd, cwd=PROJECT_ROOT, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the formal expanded all6 train-CV grid.")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--allow-exploratory-drop",
        action="store_true",
        help="Allow this legacy recdrop grid as exploratory sensitivity only.",
    )
    parser.add_argument("--windows", default=",".join(WINDOWS), help="Comma-separated window configs to run.")
    parser.add_argument(
        "--channel-rules",
        default=",".join(CHANNEL_RULES),
        help="Comma-separated channel-rule names to run.",
    )
    parser.add_argument("--band-rules", default=",".join(BAND_RULES), help="Comma-separated band-rule names to run.")
    args = parser.parse_args()

    windows = [item.strip() for item in args.windows.split(",") if item.strip()]
    channel_rules = [item.strip() for item in args.channel_rules.split(",") if item.strip()]
    band_rules = [item.strip() for item in args.band_rules.split(",") if item.strip()]
    unknown_windows = [item for item in windows if item not in WINDOWS]
    unknown_channel_rules = [item for item in channel_rules if item not in CHANNEL_RULES]
    unknown_band_rules = [item for item in band_rules if item not in BAND_RULES]
    if unknown_windows or unknown_channel_rules or unknown_band_rules:
        raise ValueError(
            "Unknown grid values: "
            f"windows={unknown_windows}, channel_rules={unknown_channel_rules}, band_rules={unknown_band_rules}"
        )

    for window in windows:
        for channel_rule in channel_rules:
            for band_rule in band_rules:
                run_batch(
                    window,
                    channel_rule,
                    band_rule,
                    dry_run=args.dry_run,
                    allow_exploratory_drop=args.allow_exploratory_drop,
                )


if __name__ == "__main__":
    main()
