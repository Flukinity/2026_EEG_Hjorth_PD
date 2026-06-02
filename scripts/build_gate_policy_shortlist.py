from __future__ import annotations

import argparse
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/matplotlib")

import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from pipeline_candidate_eval import candidate_selection_score
from summarize_tuning_inventory import infer_track_id, markdown_table


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Apply approved gate-additive policy to saved candidate tables without retraining."
    )
    parser.add_argument("--processed-dir", type=Path, default=PROJECT_ROOT / "data" / "processed")
    parser.add_argument("--report-dir", type=Path, default=PROJECT_ROOT / "reports")
    parser.add_argument(
        "--gate-starting-points",
        type=Path,
        default=PROJECT_ROOT / "reports" / "tuning_gate_starting_points.csv",
    )
    parser.add_argument("--overfit-penalty-weight", type=float, default=0.58)
    parser.add_argument("--gap-scale", type=float, default=0.30)
    parser.add_argument("--val-std-scale", type=float, default=0.20)
    return parser.parse_args()


def load_gates(path: Path) -> dict[str, dict[str, float]]:
    df = pd.read_csv(path)
    gates = {}
    for _, row in df.iterrows():
        gates[str(row["track_id"])] = {
            "min_val_acc": float(row["suggested_min_val_acc"]),
            "max_gap": float(row["suggested_max_gap_conservative"]),
            "min_train_acc": float(row["suggested_min_train_acc"]),
        }
    return gates


def score_candidate(row: pd.Series, *, gates: dict[str, float], args: argparse.Namespace) -> dict:
    val_std = float(row["Val_Std"]) if "Val_Std" in row.index and pd.notna(row.get("Val_Std")) else 0.0
    gate_score, gate_passed = candidate_selection_score(
        train_acc=float(row["Train_Acc"]),
        val_acc=float(row["Val_Acc"]),
        val_std=val_std,
        gap=float(row["Gap"]),
        overfit_penalty_weight=args.overfit_penalty_weight,
        selection_rule="gate_additive",
        min_val_acc=gates["min_val_acc"],
        max_gap=gates["max_gap"],
        min_train_acc=gates["min_train_acc"],
        gap_scale=args.gap_scale,
        val_std_scale=args.val_std_scale,
    )
    mult_score, _ = candidate_selection_score(
        train_acc=float(row["Train_Acc"]),
        val_acc=float(row["Val_Acc"]),
        val_std=val_std,
        gap=float(row["Gap"]),
        overfit_penalty_weight=args.overfit_penalty_weight,
        selection_rule="multiplicative",
        min_val_acc=0.0,
        max_gap=1.0,
        min_train_acc=0.0,
        gap_scale=args.gap_scale,
        val_std_scale=args.val_std_scale,
    )
    return {
        "gate_score": gate_score,
        "gate_passed": bool(gate_passed),
        "multiplicative_score": mult_score,
        "val_std": val_std,
    }


def build_rows(args: argparse.Namespace) -> pd.DataFrame:
    gates_by_track = load_gates(args.gate_starting_points)
    rows = []
    required = {"Model_Type", "Rank", "Train_Acc", "Val_Acc", "Gap", "Params"}

    for path in sorted(args.processed_dir.glob("step4_candidate_scores*.csv")):
        track_id = infer_track_id(path)
        gates = gates_by_track.get(track_id)
        if not gates:
            continue

        df = pd.read_csv(path)
        if required.difference(df.columns):
            continue

        for _, row in df.iterrows():
            scores = score_candidate(row, gates=gates, args=args)
            rows.append(
                {
                    "track_id": track_id,
                    "source_file": path.name,
                    "model_type": row["Model_Type"],
                    "rank": row["Rank"],
                    "gate_score": scores["gate_score"],
                    "gate_passed": scores["gate_passed"],
                    "multiplicative_score": scores["multiplicative_score"],
                    "val_acc": float(row["Val_Acc"]),
                    "train_acc": float(row["Train_Acc"]),
                    "gap": float(row["Gap"]),
                    "val_std": scores["val_std"],
                    "min_val_acc": gates["min_val_acc"],
                    "max_gap": gates["max_gap"],
                    "min_train_acc": gates["min_train_acc"],
                    "params": row["Params"],
                }
            )

    out = pd.DataFrame(rows)
    if out.empty:
        return out
    return out.sort_values(
        ["track_id", "gate_passed", "gate_score", "val_acc", "gap"],
        ascending=[True, False, False, False, True],
    )


def write_markdown(shortlist: pd.DataFrame, output: Path) -> None:
    lines = [
        "# Gate Policy Candidate Shortlist",
        "",
        "Generated from saved train-CV candidate tables only. No held-out test results are used.",
        "",
        "Policy:",
        "",
        "- primary: `gate_additive`",
        "- sensitivity: `multiplicative`",
        "- exact gate values are the per-track starting points in `reports/tuning_gate_starting_points.csv`",
        "",
        "This is a starting shortlist, not a final freeze decision.",
        "",
    ]
    if shortlist.empty:
        lines.append("No candidates found.")
    else:
        cols = [
            "track_id",
            "source_file",
            "model_type",
            "rank",
            "gate_score",
            "gate_passed",
            "multiplicative_score",
            "val_acc",
            "train_acc",
            "gap",
            "min_val_acc",
            "max_gap",
            "min_train_acc",
        ]
        for track_id, track_df in shortlist.groupby("track_id", dropna=False):
            lines.extend([f"## {track_id}", ""])
            lines.append(markdown_table(track_df[cols].head(15)))
            lines.append("")

    output.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    args = parse_args()
    args.report_dir.mkdir(parents=True, exist_ok=True)
    shortlist = build_rows(args)
    csv_path = args.report_dir / "tuning_gate_policy_shortlist.csv"
    md_path = args.report_dir / "tuning_gate_policy_shortlist.md"
    shortlist.to_csv(csv_path, index=False)
    write_markdown(shortlist, md_path)
    print(f"Saved: {csv_path}")
    print(f"Saved: {md_path}")
    if not shortlist.empty:
        print(shortlist.groupby("track_id")["gate_passed"].agg(["sum", "count"]).to_string())


if __name__ == "__main__":
    main()
