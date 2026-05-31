from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd


def parse_ints(value: str) -> list[int]:
    return [int(part.strip()) for part in value.split(",") if part.strip()]


def main() -> None:
    parser = argparse.ArgumentParser(description="Tune all-six-model candidate/seed settings after all-on feature selection.")
    parser.add_argument("--candidate-grid", default="20,25,30")
    parser.add_argument("--seed-grid", default="42,123")
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    args = parser.parse_args()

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
            ]
            print("\n" + "=" * 80, flush=True)
            print(f"All6 candidate tuning: n_candidates={n_candidates}, seed={seed}", flush=True)
            print("=" * 80, flush=True)
            env = os.environ.copy()
            env["PYTHONWARNINGS"] = "ignore"
            subprocess.run(cmd, check=True, env=env)

            summary_path = args.processed_dir / f"drop_compare_summary_0p3_30hz_0_30hz_{output_run_tag}.csv"
            summary = pd.read_csv(summary_path)
            summary["n_candidates"] = n_candidates
            summary["base_seed"] = seed
            rows.append(summary)

    out = pd.concat(rows, ignore_index=True)
    out = out.sort_values(["test_acc", "test_pd_recall", "test_hc_recall", "ensemble_cv_acc"], ascending=False)
    out_path = args.processed_dir / "all6_candidate_tuning_summary.csv"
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
