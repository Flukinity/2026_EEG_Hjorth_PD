"""Consolidate approved held-out final-test summaries.

This script reads the pre-approved per-model target set and the final-test
runner progress file, ignores dry-run rows, and writes the frozen report table
without changing the target row set.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
TARGETS_PATH = ROOT / "reports" / "proposed_final_test_target_set_per_model.csv"
PROGRESS_PATH = ROOT / "reports" / "frozen_per_model_final_tests_progress.csv"
TEMPLATE_PATH = ROOT / "reports" / "final_test_results_table_template.csv"
OUTPUT_PATH = ROOT / "reports" / "final_test_results_table.csv"


def _read_one_summary(path: Path) -> pd.Series:
    if not path.exists():
        raise FileNotFoundError(f"Missing final-test summary: {path}")
    df = pd.read_csv(path)
    if len(df) != 1:
        raise ValueError(f"Expected one-row summary, got {len(df)} rows: {path}")
    row = df.iloc[0].copy()
    if bool(row.get("final_test_skipped", True)):
        raise ValueError(f"Summary still marked final_test_skipped=True: {path}")
    if row.get("result_status") != "completed":
        raise ValueError(f"Summary is not completed: {path}")
    return row


def main() -> None:
    targets = pd.read_csv(TARGETS_PATH)
    progress = pd.read_csv(PROGRESS_PATH)
    template_cols = pd.read_csv(TEMPLATE_PATH, nrows=0).columns.tolist()

    approved = targets[targets["final_test_target_status"].eq("proposed_pending_user_approval")].copy()
    complete = progress[progress["status"].eq("complete")].copy()

    if len(approved) != 16:
        raise ValueError(f"Expected 16 approved targets, got {len(approved)}")
    if len(complete) != 16:
        raise ValueError(f"Expected 16 complete final-test runs, got {len(complete)}")

    key_cols = ["dataset", "scaler_scope", "model", "config", "channel_rule", "band_rule"]
    merged = approved.merge(
        complete[key_cols + ["summary_path", "elapsed_minutes"]],
        on=key_cols,
        how="left",
        validate="one_to_one",
        suffixes=("", "_actual"),
    )
    if merged["summary_path"].isna().any():
        missing = merged.loc[merged["summary_path"].isna(), key_cols]
        raise ValueError(f"Missing completed summaries for targets:\n{missing}")

    rows = []
    for _, target in merged.iterrows():
        summary = _read_one_summary(ROOT / str(target["summary_path"]))
        test_balanced_accuracy = (
            float(summary["test_hc_recall"]) + float(summary["test_pd_recall"])
        ) / 2.0
        rows.append(
            {
                "dataset": target["dataset"],
                "scaler_scope": target["scaler_scope"],
                "model_group": target["model_group"],
                "model": target["model"],
                "config": target["config"],
                "channel_rule": target["channel_rule"],
                "band_rule": target["band_rule"],
                "n_channels_selected": int(summary["n_channels_selected"]),
                "n_bands_selected": int(summary["n_bands_selected"]),
                "selected_bands": summary["selected_bands"],
                "cv_balanced_accuracy": float(summary["ensemble_cv_acc"]),
                "cv_std": float(summary["ensemble_cv_std"]),
                "best_candidate_gap": float(summary["best_candidate_gap"]),
                "final_threshold": int(summary["final_threshold"]),
                "test_acc": float(summary["test_acc"]),
                "test_balanced_accuracy": test_balanced_accuracy,
                "test_hc_recall": float(summary["test_hc_recall"]),
                "test_pd_recall": float(summary["test_pd_recall"]),
                "test_hc_f1": float(summary["test_hc_f1"]),
                "test_pd_f1": float(summary["test_pd_f1"]),
                "result_status": summary["result_status"],
                "notes": f"elapsed_minutes={float(target['elapsed_minutes']):.2f}",
            }
        )

    out = pd.DataFrame(rows, columns=template_cols)
    out = out.sort_values(
        ["dataset", "scaler_scope", "test_balanced_accuracy", "test_acc", "test_pd_recall"],
        ascending=[True, True, False, False, False],
    )
    out.to_csv(OUTPUT_PATH, index=False)

    print(f"Saved {len(out)} rows: {OUTPUT_PATH}")
    print(out[["dataset", "scaler_scope", "model", "test_balanced_accuracy", "test_acc", "test_pd_recall"]])


if __name__ == "__main__":
    main()
