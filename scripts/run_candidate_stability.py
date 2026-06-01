from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from run_grid_helpers import concat_and_sort, parse_ints, print_run_banner, read_summary_with_grid_metadata


SUMMARY_SORT_COLUMNS = ["ensemble_cv_acc", "test_acc"]
SUMMARY_OUTPUT_NAME = "candidate_seed_stability_drop7_w40_s20.csv"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run candidate-count/seed stability checks for the selected drop7 pipeline.")
    parser.add_argument("--candidate-grid", default="20,25,30")
    parser.add_argument("--seed-grid", default="42,123,2026")
    parser.add_argument("--drop-modes", default="drop7")
    parser.add_argument("--source-run-tag", default="cfg_w40_s20_q25")
    parser.add_argument("--config-overrides", default="drop7:w40_s20")
    parser.add_argument("--manual-band-k", default="drop7:3")
    parser.add_argument("--summary-prefix", default="drop_compare_summary_0p3_30hz_0_30hz")
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    args = parser.parse_args()

    rows = []
    for n_candidates in parse_ints(args.candidate_grid):
        for seed in parse_ints(args.seed_grid):
            output_run_tag = f"stab_n{n_candidates}_seed{seed}"
            cmd = [
                sys.executable,
                "-u",
                "scripts/rerun_manual_band_k_from_auto.py",
                "--drop-modes",
                args.drop_modes,
                "--source-run-tag",
                args.source_run_tag,
                "--output-run-tag",
                output_run_tag,
                "--config-overrides",
                args.config_overrides,
                "--manual-band-k",
                args.manual_band_k,
                "--n-candidates",
                str(n_candidates),
                "--base-seed",
                str(seed),
            ]
            print_run_banner(f"Stability run: n_candidates={n_candidates}, seed={seed}")
            subprocess.run(cmd, check=True)

            summary_path = args.processed_dir / f"{args.summary_prefix}_{output_run_tag}.csv"
            rows.append(read_summary_with_grid_metadata(summary_path, n_candidates=n_candidates, seed=seed))

    out = concat_and_sort(rows, SUMMARY_SORT_COLUMNS)
    out_path = args.processed_dir / SUMMARY_OUTPUT_NAME
    out.to_csv(out_path, index=False)

    metric_cols = [
        "n_candidates",
        "base_seed",
        "ensemble_cv_acc",
        "test_acc",
        "test_hc_recall",
        "test_pd_recall",
        "best_candidate_model",
        "best_candidate_val_acc",
        "best_candidate_gap",
        "ensemble_models",
    ]
    print("\nCandidate/seed stability summary")
    print(out[metric_cols].to_string(index=False), flush=True)
    print(f"\nSaved: {out_path}", flush=True)


if __name__ == "__main__":
    main()
