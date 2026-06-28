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

from run_model_wise_no_drop_grid import build_command, DATASETS


DATASET_KEYS = {
    ("paper", "global"): "paper_global_qc",
    ("paper", "channel"): "paper_channel_qc",
    ("expanded", "global"): "expglob_qc",
    ("expanded", "channel"): "expchan_qc",
}


def parse_seeds(value: str) -> list[int]:
    return [int(item.strip()) for item in value.split(",") if item.strip()]


def parse_int_set(value: str) -> set[int]:
    return {int(item.strip()) for item in value.split(",") if item.strip()}


def build_job(row: pd.Series, *, seed: int, tag_suffix: str) -> tuple[list[str], Path]:
    dataset_key = DATASET_KEYS[(row["dataset"], row["scaler_scope"])]
    dataset = DATASETS[dataset_key]
    cmd, summary_path = build_command(
        dataset,
        str(row["model"]),
        str(row["config"]),
        str(row["channel_rule"]),
        str(row["band_rule"]),
        n_candidates=60,
        base_seed=seed,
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
    return cmd, PROJECT_ROOT / summary_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Run pre-selected near-tie seed-stability jobs.")
    parser.add_argument("--targets", default="reports/near_tie_seed_stability_targets.csv")
    parser.add_argument("--seeds", default="123,2026")
    parser.add_argument("--tag-suffix", default="seed_stability")
    parser.add_argument("--batch-start", type=int, default=0)
    parser.add_argument("--batch-size", type=int, default=0)
    parser.add_argument("--log", default="reports/near_tie_seed_stability_run.log")
    parser.add_argument("--progress", default="reports/near_tie_seed_stability_progress.csv")
    parser.add_argument(
        "--timeout-minutes",
        type=float,
        default=0.0,
        help="Hard wall-time timeout per job. 0 disables timeout.",
    )
    parser.add_argument(
        "--skip-job-indices",
        default="",
        help="Comma-separated zero-based job indices to quarantine/skip.",
    )
    parser.add_argument(
        "--skip-target-indices",
        default="",
        help="Comma-separated target indices to quarantine/skip for every requested seed.",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    target_df = pd.read_csv(PROJECT_ROOT / args.targets)
    seeds = parse_seeds(args.seeds)
    skip_job_indices = parse_int_set(args.skip_job_indices)
    skip_target_indices = parse_int_set(args.skip_target_indices)
    jobs: list[tuple[int, int, pd.Series]] = []
    for target_idx, row in target_df.iterrows():
        for seed in seeds:
            jobs.append((int(target_idx), seed, row))

    total_jobs = len(jobs)
    batch_stop = total_jobs if args.batch_size == 0 else min(total_jobs, args.batch_start + args.batch_size)
    selected_jobs = jobs[args.batch_start:batch_stop]

    log_path = PROJECT_ROOT / args.log
    progress_path = PROJECT_ROOT / args.progress
    log_path.parent.mkdir(parents=True, exist_ok=True)
    progress_path.parent.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["PYTHONWARNINGS"] = "ignore"
    env.setdefault("MPLCONFIGDIR", tempfile.gettempdir())

    progress_rows: list[dict[str, object]] = []
    if progress_path.exists():
        progress_rows = pd.read_csv(progress_path).to_dict("records")

    print(
        f"Near-tie seed-stability jobs: total={total_jobs}, running=[{args.batch_start}, {batch_stop}) "
        f"({len(selected_jobs)} jobs). Log: {log_path}",
        flush=True,
    )

    with log_path.open("a", encoding="utf-8") as log_file:
        for absolute_idx, (target_idx, seed, row) in enumerate(selected_jobs, start=args.batch_start):
            cmd, summary_path = build_job(row, seed=seed, tag_suffix=args.tag_suffix)
            job_label = (
                f"{row['condition']} {row['model']} {row['config']}/"
                f"{row['channel_rule']}/{row['band_rule']} seed={seed}"
            )
            if absolute_idx in skip_job_indices or target_idx in skip_target_indices:
                status = "quarantined_skipped"
                elapsed = 0.0
                print(f"[{absolute_idx + 1}/{total_jobs}] quarantine skip: {job_label}", flush=True)
            elif summary_path.exists():
                status = "skipped_existing"
                elapsed = 0.0
                print(f"[{absolute_idx + 1}/{total_jobs}] skip existing: {job_label}", flush=True)
            else:
                print(f"[{absolute_idx + 1}/{total_jobs}] start: {job_label}", flush=True)
                log_file.write("\n" + "=" * 120 + "\n")
                log_file.write(f"[{absolute_idx + 1}/{total_jobs}] {job_label}\n")
                log_file.write(" ".join(cmd) + "\n")
                log_file.flush()
                start = time.time()
                if args.dry_run:
                    status = "dry_run"
                    elapsed = 0.0
                else:
                    timeout = args.timeout_minutes * 60 if args.timeout_minutes > 0 else None
                    returncode = 0
                    try:
                        proc = subprocess.run(
                            cmd,
                            cwd=PROJECT_ROOT,
                            env=env,
                            stdout=log_file,
                            stderr=subprocess.STDOUT,
                            timeout=timeout,
                        )
                        elapsed = time.time() - start
                        returncode = proc.returncode
                        status = "complete" if returncode == 0 else f"failed_{returncode}"
                    except subprocess.TimeoutExpired:
                        elapsed = time.time() - start
                        returncode = 124
                        status = "timeout_killed"
                    if returncode != 0 and status != "timeout_killed":
                        progress_rows.append(
                            {
                                "job_index": absolute_idx,
                                "target_index": target_idx,
                                "condition": row["condition"],
                                "model": row["model"],
                                "config": row["config"],
                                "channel_rule": row["channel_rule"],
                                "band_rule": row["band_rule"],
                                "seed": seed,
                                "status": status,
                                "elapsed_minutes": elapsed / 60,
                                "summary_path": str(summary_path.relative_to(PROJECT_ROOT)),
                            }
                        )
                        pd.DataFrame(progress_rows).to_csv(progress_path, index=False)
                        raise SystemExit(f"Job failed: {job_label}; see {log_path}")
                print(f"[{absolute_idx + 1}/{total_jobs}] {status}: {job_label} ({elapsed / 60:.1f} min)", flush=True)

            progress_rows.append(
                {
                    "job_index": absolute_idx,
                    "target_index": target_idx,
                    "condition": row["condition"],
                    "model": row["model"],
                    "config": row["config"],
                    "channel_rule": row["channel_rule"],
                    "band_rule": row["band_rule"],
                    "seed": seed,
                    "status": status,
                    "elapsed_minutes": elapsed / 60,
                    "summary_path": str(summary_path.relative_to(PROJECT_ROOT)),
                }
            )
            pd.DataFrame(progress_rows).to_csv(progress_path, index=False)


if __name__ == "__main__":
    main()
