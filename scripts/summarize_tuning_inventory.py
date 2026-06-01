from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/matplotlib")

import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from pipeline_candidate_eval import candidate_selection_score


@dataclass(frozen=True)
class RuleConfig:
    name: str
    min_val_acc: float
    max_gap: float
    min_train_acc: float
    gap_scale: float
    val_std_scale: float


RULES = [
    RuleConfig("additive_current", 0.0, 1.0, 0.0, 0.30, 0.20),
    RuleConfig("gate_additive", 0.70, 0.15, 0.65, 0.30, 0.20),
    RuleConfig("multiplicative", 0.0, 1.0, 0.0, 0.30, 0.20),
]


def infer_track_id(path: Path) -> str:
    name = path.name.lower()
    dataset = "expanded" if "expanded_iowa_train_jim_test" in name else "orig"
    model_set = "all6" if "all6" in name else "gb3"
    return f"{dataset}_{model_set}"


def summarize_top_for_rule(df: pd.DataFrame, rule: RuleConfig, overfit_penalty_weight: float) -> dict:
    rows = []
    for _, row in df.iterrows():
        val_std = float(row["Val_Std"]) if "Val_Std" in df.columns and pd.notna(row.get("Val_Std")) else 0.0
        score, passed = candidate_selection_score(
            train_acc=float(row["Train_Acc"]),
            val_acc=float(row["Val_Acc"]),
            val_std=val_std,
            gap=float(row["Gap"]),
            overfit_penalty_weight=overfit_penalty_weight,
            selection_rule=rule.name,
            min_val_acc=rule.min_val_acc,
            max_gap=rule.max_gap,
            min_train_acc=rule.min_train_acc,
            gap_scale=rule.gap_scale,
            val_std_scale=rule.val_std_scale,
        )
        rows.append((score, passed, row))

    rows.sort(key=lambda item: (item[0], float(item[2]["Val_Acc"]), -float(item[2]["Gap"])), reverse=True)
    score, passed, row = rows[0]
    return {
        f"{rule.name}_model": row.get("Model_Type", ""),
        f"{rule.name}_rank": row.get("Rank", ""),
        f"{rule.name}_score": score,
        f"{rule.name}_passed_gates": bool(passed),
        f"{rule.name}_val_acc": float(row["Val_Acc"]),
        f"{rule.name}_train_acc": float(row["Train_Acc"]),
        f"{rule.name}_gap": float(row["Gap"]),
    }


def summarize_file(path: Path, overfit_penalty_weight: float) -> dict:
    df = pd.read_csv(path)
    required = {"Model_Type", "Rank", "Train_Acc", "Val_Acc", "Gap"}
    missing = sorted(required.difference(df.columns))
    if missing:
        return {
            "file": str(path),
            "file_name": path.name,
            "track_id": infer_track_id(path),
            "status": f"missing columns: {', '.join(missing)}",
        }

    out = {
        "file": str(path),
        "file_name": path.name,
        "track_id": infer_track_id(path),
        "status": "ok",
        "n_candidates": len(df),
        "model_types": ",".join(sorted(map(str, df["Model_Type"].dropna().unique()))),
        "mtime": path.stat().st_mtime,
    }
    for rule in RULES:
        out.update(summarize_top_for_rule(df, rule, overfit_penalty_weight))

    top_keys = [
        (out["additive_current_model"], out["additive_current_rank"]),
        (out["gate_additive_model"], out["gate_additive_rank"]),
        (out["multiplicative_model"], out["multiplicative_rank"]),
    ]
    out["top_candidate_stable_across_rules"] = len(set(top_keys)) == 1
    return out


def markdown_table(df: pd.DataFrame) -> str:
    if df.empty:
        return "_No rows._"
    columns = list(df.columns)
    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join(["---"] * len(columns)) + " |",
    ]
    for _, row in df.iterrows():
        values = []
        for col in columns:
            value = row[col]
            if isinstance(value, float):
                value = f"{value:.4f}"
            values.append(str(value).replace("\n", " "))
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines)


def write_markdown(summary: pd.DataFrame, output: Path) -> None:
    lines = [
        "# Tuning Candidate Inventory",
        "",
        "Generated from saved `step4_candidate_scores*.csv` files only. This report does not use held-out test results.",
        "",
        "Exploratory gate defaults used for inventory only:",
        "",
        "- validation accuracy >= 0.70",
        "- train-validation gap <= 0.15",
        "- train accuracy >= 0.65",
        "",
        "These gates are not final model-selection decisions.",
        "",
    ]
    if summary.empty:
        lines.append("No candidate files found.")
    else:
        cols = [
            "track_id",
            "file_name",
            "n_candidates",
            "model_types",
            "top_candidate_stable_across_rules",
            "additive_current_model",
            "additive_current_rank",
            "additive_current_val_acc",
            "additive_current_gap",
            "gate_additive_model",
            "gate_additive_rank",
            "gate_additive_val_acc",
            "gate_additive_gap",
            "gate_additive_passed_gates",
            "multiplicative_model",
            "multiplicative_rank",
            "multiplicative_val_acc",
            "multiplicative_gap",
        ]
        existing = [col for col in cols if col in summary.columns]
        for track_id, track_df in summary.groupby("track_id", dropna=False):
            lines.extend([f"## {track_id}", ""])
            top = track_df.sort_values(
                ["top_candidate_stable_across_rules", "additive_current_val_acc"],
                ascending=[False, False],
            )
            lines.append(markdown_table(top[existing].head(20)))
            lines.append("")

    output.write_text("\n".join(lines), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Summarize saved candidate score tables by experiment track without retraining."
    )
    parser.add_argument("--processed-dir", type=Path, default=PROJECT_ROOT / "data" / "processed")
    parser.add_argument("--report-dir", type=Path, default=PROJECT_ROOT / "reports")
    parser.add_argument("--overfit-penalty-weight", type=float, default=0.58)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    processed_dir = args.processed_dir
    report_dir = args.report_dir
    report_dir.mkdir(parents=True, exist_ok=True)

    rows = [
        summarize_file(path, overfit_penalty_weight=args.overfit_penalty_weight)
        for path in sorted(processed_dir.glob("step4_candidate_scores*.csv"))
    ]
    summary = pd.DataFrame(rows)
    csv_path = report_dir / "tuning_candidate_inventory.csv"
    md_path = report_dir / "tuning_candidate_inventory.md"
    summary.to_csv(csv_path, index=False)
    write_markdown(summary, md_path)

    print(f"Saved: {csv_path}")
    print(f"Saved: {md_path}")
    if not summary.empty:
        print(summary["track_id"].value_counts().to_string())


if __name__ == "__main__":
    main()
