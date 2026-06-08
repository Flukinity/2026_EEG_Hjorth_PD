from __future__ import annotations

import os
import subprocess
import sys

from pipeline_cli_args import parse_all6_candidate_tuning_args
from run_grid_helpers import concat_and_sort, parse_ints, print_run_banner, read_summary_with_grid_metadata


SUMMARY_SORT_COLUMNS = ["test_acc", "test_pd_recall", "test_hc_recall", "ensemble_cv_acc"]
SUMMARY_OUTPUT_NAME = "all6_candidate_tuning_summary.csv"


def main() -> None:
    args = parse_all6_candidate_tuning_args()
    if not args.allow_final_test:
        raise RuntimeError(
            "This legacy all6 candidate tuning wrapper evaluates the held-out final test. "
            "Use train-CV-only scripts during tuning/model selection, or add "
            "--allow-final-test only after the full pipeline is frozen."
        )

    rows = []
    for n_candidates in parse_ints(args.candidate_grid):
        for seed in parse_ints(args.seed_grid):
            output_run_tag = f"all6_tuned_n{n_candidates}_seed{seed}"
            cmd = [
                sys.executable,
                "-u",
                "scripts/rerun_manual_band_k_from_auto.py",
                "--model-set",
                "all6",
                "--drop-modes",
                "drop7",
                "--source-run-tag",
                "all6_auto",
                "--output-run-tag",
                output_run_tag,
                "--config-overrides",
                "drop7:w60_s30",
                "--manual-band-k",
                "drop7:3",
                "--n-candidates",
                str(n_candidates),
                "--base-seed",
                str(seed),
                "--ens-num",
                "6",
                "--ensemble-max-per-model-type",
                "1",
                "--ensemble-min-val-delta",
                "0.12",
                "--ensemble-max-gap",
                "0.30",
                "--allow-final-test",
            ]
            print_run_banner(f"All6 candidate tuning: n_candidates={n_candidates}, seed={seed}")
            env = os.environ.copy()
            env["PYTHONWARNINGS"] = "ignore"
            subprocess.run(cmd, check=True, env=env)

            summary_path = args.processed_dir / f"drop_compare_summary_0p3_30hz_0_30hz_{output_run_tag}.csv"
            rows.append(read_summary_with_grid_metadata(summary_path, n_candidates=n_candidates, seed=seed))

    out = concat_and_sort(rows, SUMMARY_SORT_COLUMNS)
    out_path = args.processed_dir / SUMMARY_OUTPUT_NAME
    out.to_csv(out_path, index=False)

    cols = [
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
    print("\nAll6 tuning summary")
    print(out[cols].to_string(index=False), flush=True)
    print(f"\nSaved: {out_path}", flush=True)


if __name__ == "__main__":
    main()
