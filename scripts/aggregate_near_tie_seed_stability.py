from __future__ import annotations

from pathlib import Path

import pandas as pd

from script_bootstrap import add_project_paths


PROJECT_ROOT = add_project_paths(__file__)
REPORT_DIR = PROJECT_ROOT / "reports"


TARGETS_PATH = REPORT_DIR / "near_tie_seed_stability_targets.csv"
PROGRESS_PATH = REPORT_DIR / "near_tie_seed_stability_actual_progress.csv"
ROW_OUTPUT = REPORT_DIR / "near_tie_seed_stability_rows.csv"
SUMMARY_OUTPUT = REPORT_DIR / "near_tie_seed_stability_summary.csv"
BEST_OUTPUT = REPORT_DIR / "near_tie_seed_stability_best_by_condition.csv"
MARKDOWN_OUTPUT = REPORT_DIR / "near_tie_seed_stability_summary.md"


def read_result(summary_file: str) -> dict[str, object]:
    path = PROJECT_ROOT / summary_file
    if not path.exists():
        return {
            "result_status": "missing_summary",
            "cv_balanced_accuracy": pd.NA,
            "cv_std": pd.NA,
            "best_candidate_gap": pd.NA,
            "final_test_skipped": pd.NA,
        }
    df = pd.read_csv(path)
    if df.empty:
        return {
            "result_status": "empty_summary",
            "cv_balanced_accuracy": pd.NA,
            "cv_std": pd.NA,
            "best_candidate_gap": pd.NA,
            "final_test_skipped": pd.NA,
        }
    row = df.iloc[0]
    return {
        "result_status": row.get("result_status"),
        "cv_balanced_accuracy": row.get("ensemble_cv_acc"),
        "cv_std": row.get("ensemble_cv_std"),
        "best_candidate_gap": row.get("best_candidate_gap"),
        "final_test_skipped": row.get("final_test_skipped"),
    }


def safe_bool(value: object) -> object:
    if pd.isna(value):
        return pd.NA
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"true", "1", "yes"}:
        return True
    if text in {"false", "0", "no"}:
        return False
    return pd.NA


def df_to_markdown(df: pd.DataFrame) -> str:
    if df.empty:
        return "No rows."
    text_df = df.copy()
    for col in text_df.columns:
        text_df[col] = text_df[col].map(lambda value: "" if pd.isna(value) else str(value))
    headers = list(text_df.columns)
    rows = text_df.values.tolist()
    widths = [max(len(header), *(len(row[idx]) for row in rows)) for idx, header in enumerate(headers)]

    def render_row(values: list[str]) -> str:
        return "| " + " | ".join(value.ljust(widths[idx]) for idx, value in enumerate(values)) + " |"

    sep = "| " + " | ".join("-" * width for width in widths) + " |"
    return "\n".join([render_row(headers), sep, *(render_row(row) for row in rows)])


def build_seed_rows() -> pd.DataFrame:
    targets = pd.read_csv(TARGETS_PATH)
    progress = pd.read_csv(PROGRESS_PATH)
    rows: list[dict[str, object]] = []

    for target_index, target in targets.iterrows():
        base = read_result(str(target["summary_file"]))
        rows.append(
            {
                "target_index": target_index,
                "seed": 42,
                "seed_role": "base",
                "condition": target["condition"],
                "dataset": target["dataset"],
                "scaler_scope": target["scaler_scope"],
                "model": target["model"],
                "config": target["config"],
                "channel_rule": target["channel_rule"],
                "band_rule": target["band_rule"],
                "near_tie_rank": target["near_tie_rank"],
                "job_status": "base_complete" if base["result_status"] == "completed" else base["result_status"],
                "summary_file": target["summary_file"],
                **base,
            }
        )

    for _, item in progress.iterrows():
        result = read_result(str(item["summary_path"])) if item["status"] == "complete" else {
            "result_status": item["status"],
            "cv_balanced_accuracy": pd.NA,
            "cv_std": pd.NA,
            "best_candidate_gap": pd.NA,
            "final_test_skipped": True,
        }
        rows.append(
            {
                "target_index": int(item["target_index"]),
                "seed": int(item["seed"]),
                "seed_role": "stability",
                "condition": item["condition"],
                "dataset": str(item["condition"]).split("_")[0],
                "scaler_scope": str(item["condition"]).split("_", 1)[1],
                "model": item["model"],
                "config": item["config"],
                "channel_rule": item["channel_rule"],
                "band_rule": item["band_rule"],
                "near_tie_rank": pd.NA,
                "job_status": item["status"],
                "summary_file": item["summary_path"],
                **result,
            }
        )

    seed_rows = pd.DataFrame(rows)
    for col in ["cv_balanced_accuracy", "cv_std", "best_candidate_gap"]:
        seed_rows[col] = pd.to_numeric(seed_rows[col], errors="coerce")
    seed_rows["final_test_skipped"] = seed_rows["final_test_skipped"].map(safe_bool)
    seed_rows = seed_rows.sort_values(["condition", "target_index", "seed"])
    return seed_rows


def summarize(seed_rows: pd.DataFrame) -> pd.DataFrame:
    group_cols = ["target_index", "condition", "model", "config", "channel_rule", "band_rule"]
    summaries = []
    for keys, group in seed_rows.groupby(group_cols, dropna=False, sort=True):
        completed = group[group["result_status"].eq("completed") | group["job_status"].eq("base_complete")]
        values = completed["cv_balanced_accuracy"].dropna()
        statuses = "|".join(f"{int(row.seed)}:{row.job_status}" for row in group.itertuples())
        row = dict(zip(group_cols, keys))
        row.update(
            {
                "n_seed_rows": len(group),
                "n_completed_seed_rows": len(values),
                "statuses": statuses,
                "mean_cv_balanced_accuracy": values.mean() if len(values) else pd.NA,
                "seed_sd_cv_balanced_accuracy": values.std(ddof=1) if len(values) > 1 else 0.0 if len(values) == 1 else pd.NA,
                "min_cv_balanced_accuracy": values.min() if len(values) else pd.NA,
                "max_cv_balanced_accuracy": values.max() if len(values) else pd.NA,
                "range_cv_balanced_accuracy": values.max() - values.min() if len(values) else pd.NA,
                "mean_fold_cv_std": completed["cv_std"].dropna().mean() if len(completed) else pd.NA,
                "mean_best_candidate_gap": completed["best_candidate_gap"].dropna().mean() if len(completed) else pd.NA,
                "all_final_test_skipped": bool(group["final_test_skipped"].fillna(True).all()),
                "has_timeout_or_quarantine": bool(group["job_status"].astype(str).str.contains("timeout|quarantine|stuck").any()),
            }
        )
        summaries.append(row)
    summary = pd.DataFrame(summaries)
    summary = summary.sort_values(
        ["condition", "mean_cv_balanced_accuracy", "seed_sd_cv_balanced_accuracy", "mean_best_candidate_gap"],
        ascending=[True, False, True, True],
        na_position="last",
    )
    return summary


def best_by_condition(summary: pd.DataFrame) -> pd.DataFrame:
    eligible = summary[~summary["has_timeout_or_quarantine"]].copy()
    if eligible.empty:
        return eligible
    return (
        eligible.sort_values(
            ["condition", "mean_cv_balanced_accuracy", "seed_sd_cv_balanced_accuracy", "mean_best_candidate_gap"],
            ascending=[True, False, True, True],
            na_position="last",
        )
        .groupby("condition", as_index=False, sort=True)
        .head(1)
    )


def write_markdown(seed_rows: pd.DataFrame, summary: pd.DataFrame, best: pd.DataFrame) -> None:
    status_counts = seed_rows.groupby(["condition", "job_status"], dropna=False).size().reset_index(name="n")
    display_cols = [
        "condition",
        "model",
        "channel_rule",
        "band_rule",
        "n_completed_seed_rows",
        "mean_cv_balanced_accuracy",
        "seed_sd_cv_balanced_accuracy",
        "range_cv_balanced_accuracy",
        "mean_best_candidate_gap",
        "has_timeout_or_quarantine",
    ]
    lines = [
        "# Near-Tie Seed-Stability Summary",
        "",
        "Generated from the approved near-tie target list and seed-stability progress file.",
        "Held-out final-test results were not used.",
        "",
        "## Status Counts",
        "",
        df_to_markdown(status_counts),
        "",
        "## Best Non-Quarantined Target Per Condition",
        "",
        df_to_markdown(best[display_cols]) if not best.empty else "No non-quarantined completed targets.",
        "",
        "## Top Stability Summaries",
        "",
        df_to_markdown(summary[display_cols].head(30)),
        "",
        "## Notes",
        "",
        "- Seed 42 is the original formal aggregate row; seeds 123 and 2026 are added stability checks.",
        "- The quarantined RF target is retained as an execution-feasibility risk, not as performance evidence.",
        "- Rows with timeout/quarantine should not be used as frozen primary candidates without a separate user-approved RF-specific plan.",
    ]
    MARKDOWN_OUTPUT.write_text("\n".join(lines) + "\n")


def main() -> None:
    seed_rows = build_seed_rows()
    summary = summarize(seed_rows)
    best = best_by_condition(summary)
    seed_rows.to_csv(ROW_OUTPUT, index=False)
    summary.to_csv(SUMMARY_OUTPUT, index=False)
    best.to_csv(BEST_OUTPUT, index=False)
    write_markdown(seed_rows, summary, best)
    print(f"Seed rows: {len(seed_rows)}")
    print(f"Target summaries: {len(summary)}")
    print(f"Best rows: {len(best)}")
    print(f"Wrote: {ROW_OUTPUT.relative_to(PROJECT_ROOT)}")
    print(f"Wrote: {SUMMARY_OUTPUT.relative_to(PROJECT_ROOT)}")
    print(f"Wrote: {BEST_OUTPUT.relative_to(PROJECT_ROOT)}")
    print(f"Wrote: {MARKDOWN_OUTPUT.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
