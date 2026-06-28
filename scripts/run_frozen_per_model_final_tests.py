from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from run_model_wise_no_drop_grid import DATASETS, build_command


DATASET_KEYS = {
    ("paper", "global"): "paper_global_qc",
    ("paper", "channel"): "paper_channel_qc",
    ("expanded", "global"): "expglob_qc",
    ("expanded", "channel"): "expchan_qc",
}


def build_final_test_command(row: pd.Series, *, tag_suffix: str) -> tuple[list[str], Path]:
    dataset_key = DATASET_KEYS[(str(row["dataset"]), str(row["scaler_scope"]))]
    dataset = DATASETS[dataset_key]
    cmd, summary_path = build_command(
        dataset,
        str(row["model"]),
        str(row["config"]),
        str(row["channel_rule"]),
        str(row["band_rule"]),
        n_candidates=60,
        base_seed=42,
        ens_num=3,
        param_profile="literature_bounded",
        candidate_selection_rule="gate_ba_parsimony",
        candidate_min_val_acc=0.76,
        candidate_max_gap=0.12,
        candidate_min_train_acc=0.84,
        candidate_gap_scale=0.30,
        candidate_val_std_scale=0.20,
        tag_suffix=tag_suffix,
    )
    if "--skip-final-test" not in cmd:
        raise RuntimeError("Expected build_command to include --skip-final-test before final-test override.")
    cmd = [part for part in cmd if part != "--skip-final-test"]
    summary_path = Path(summary_path.replace("_seed42_", "_seed42_"))
    final_summary = PROJECT_ROOT / str(summary_path)
    return cmd, final_summary


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Run held-out final-test evaluation for the approved frozen per-model "
            "candidate table. This script does not select models; it executes only "
            "rows marked candidate_selected."
        )
    )
    parser.add_argument(
        "--candidates",
        default="reports/formal_modelwise_best_per_model_freeze_candidates.csv",
    )
    parser.add_argument("--tag-suffix", default="frozen_finaltest_per_model")
    parser.add_argument("--log", default="reports/frozen_per_model_final_tests.log")
    parser.add_argument("--progress", default="reports/frozen_per_model_final_tests_progress.csv")
    parser.add_argument("--batch-start", type=int, default=0)
    parser.add_argument("--batch-size", type=int, default=0)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--allow-final-test",
        action="store_true",
        help=(
            "Required for real held-out final-test execution. Dry-run remains "
            "available without this flag."
        ),
    )
    args = parser.parse_args()
    if not args.dry_run and not args.allow_final_test:
        raise SystemExit(
            "Refusing to run held-out final test without --allow-final-test. "
            "Confirm per-model and ensemble freeze decisions before using this flag."
        )

    df = pd.read_csv(PROJECT_ROOT / args.candidates)
    selected = df[df["freeze_status"].eq("candidate_selected")].copy().reset_index(drop=True)
    if selected.empty:
        raise SystemExit("No candidate_selected rows found.")
    if not selected["final_test_skipped"].astype(bool).all():
        raise SystemExit("Candidate table already contains non-skipped final-test rows; refusing to proceed.")

    total = len(selected)
    batch_stop = total if args.batch_size == 0 else min(total, args.batch_start + args.batch_size)
    batch = selected.iloc[args.batch_start:batch_stop]

    log_path = PROJECT_ROOT / args.log
    progress_path = PROJECT_ROOT / args.progress
    log_path.parent.mkdir(parents=True, exist_ok=True)
    progress_path.parent.mkdir(parents=True, exist_ok=True)
    progress_rows: list[dict[str, object]] = []
    if progress_path.exists():
        progress_rows = pd.read_csv(progress_path).to_dict("records")

    env = os.environ.copy()
    env["PYTHONWARNINGS"] = "ignore"
    env.setdefault("MPLCONFIGDIR", tempfile.gettempdir())

    print(
        f"Frozen per-model final-test jobs: total={total}, running=[{args.batch_start}, {batch_stop}) "
        f"({len(batch)} jobs). Log: {log_path}",
        flush=True,
    )

    with log_path.open("a", encoding="utf-8") as log_file:
        for absolute_idx, (_, row) in enumerate(batch.iterrows(), start=args.batch_start):
            cmd, summary_path = build_final_test_command(row, tag_suffix=args.tag_suffix)
            label = (
                f"{row['dataset']}/{row['scaler_scope']} {row['model']} "
                f"{row['config']}/{row['channel_rule']}/{row['band_rule']}"
            )
            if summary_path.exists():
                status = "skipped_existing"
                elapsed = 0.0
                print(f"[{absolute_idx + 1}/{total}] skip existing: {label}", flush=True)
            elif args.dry_run:
                status = "dry_run"
                elapsed = 0.0
                print(f"[{absolute_idx + 1}/{total}] dry-run: {label}", flush=True)
                print(" ".join(cmd), flush=True)
            else:
                print(f"[{absolute_idx + 1}/{total}] start: {label}", flush=True)
                log_file.write("\n" + "=" * 120 + "\n")
                log_file.write(f"[{absolute_idx + 1}/{total}] {label}\n")
                log_file.write(" ".join(cmd) + "\n")
                log_file.flush()
                start = time.time()
                proc = subprocess.run(cmd, cwd=PROJECT_ROOT, env=env, stdout=log_file, stderr=subprocess.STDOUT)
                elapsed = time.time() - start
                status = "complete" if proc.returncode == 0 else f"failed_{proc.returncode}"
                print(f"[{absolute_idx + 1}/{total}] {status}: {label} ({elapsed / 60:.1f} min)", flush=True)
                if proc.returncode != 0:
                    progress_rows.append(
                        {
                            "job_index": absolute_idx,
                            "dataset": row["dataset"],
                            "scaler_scope": row["scaler_scope"],
                            "model": row["model"],
                            "config": row["config"],
                            "channel_rule": row["channel_rule"],
                            "band_rule": row["band_rule"],
                            "status": status,
                            "elapsed_minutes": elapsed / 60,
                            "summary_path": str(summary_path.relative_to(PROJECT_ROOT)),
                        }
                    )
                    pd.DataFrame(progress_rows).to_csv(progress_path, index=False)
                    raise SystemExit(f"Final-test job failed: {label}; see {log_path}")

            progress_rows.append(
                {
                    "job_index": absolute_idx,
                    "dataset": row["dataset"],
                    "scaler_scope": row["scaler_scope"],
                    "model": row["model"],
                    "config": row["config"],
                    "channel_rule": row["channel_rule"],
                    "band_rule": row["band_rule"],
                    "status": status,
                    "elapsed_minutes": elapsed / 60,
                    "summary_path": str(summary_path.relative_to(PROJECT_ROOT)),
                }
            )
            pd.DataFrame(progress_rows).to_csv(progress_path, index=False)


if __name__ == "__main__":
    main()
