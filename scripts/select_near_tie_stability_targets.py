from __future__ import annotations

import argparse
import math
import shlex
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

MODEL_MINUTES = {
    "LogReg": 3.0,
    "LDA": 3.0,
    "SVM": 10.0,
    "RF": 24.0,
    "ExtraTrees": 6.0,
    "LGBM": 6.0,
    "XGB": 8.0,
    "CatBoost": 18.0,
}


def complexity_key(row: pd.Series) -> tuple[float, float, int, int, str]:
    cv_std = row.get("cv_std")
    gap = row.get("best_candidate_gap")
    n_bands = row.get("n_bands_selected")
    n_channels = row.get("n_channels_selected")
    return (
        float(cv_std) if pd.notna(cv_std) else float("inf"),
        float(gap) if pd.notna(gap) else float("inf"),
        int(n_bands) if pd.notna(n_bands) else 999,
        int(n_channels) if pd.notna(n_channels) else 999,
        str(row.get("model", "")),
    )


def add_near_tie_columns(df: pd.DataFrame, *, n_folds: int) -> pd.DataFrame:
    frames = []
    for (dataset, scaler_scope), group in df.groupby(["dataset", "scaler_scope"], sort=True):
        group = group.copy()
        group = group.sort_values(
            ["cv_balanced_accuracy", "cv_std", "best_candidate_gap"],
            ascending=[False, True, True],
            na_position="last",
        )
        best = group.iloc[0]
        best_cv = float(best["cv_balanced_accuracy"])
        best_std = float(best["cv_std"]) if pd.notna(best["cv_std"]) else 0.0
        margin = best_std / math.sqrt(n_folds) if n_folds > 0 else 0.0
        group["condition_best_cv_balanced_accuracy"] = best_cv
        group["condition_best_cv_std"] = best_std
        group["near_tie_margin_one_se"] = margin
        group["delta_from_condition_best"] = best_cv - group["cv_balanced_accuracy"].astype(float)
        group["primary_near_tie"] = group["delta_from_condition_best"] <= margin + 1e-12
        group["delta_0p01_sensitivity"] = group["delta_from_condition_best"] <= 0.01 + 1e-12
        group["condition"] = f"{dataset}_{scaler_scope}"
        frames.append(group)
    return pd.concat(frames, ignore_index=True)


def select_targets(df: pd.DataFrame) -> pd.DataFrame:
    targets = df[df["primary_near_tie"]].copy()
    if targets.empty:
        return targets
    targets["_complexity_key"] = targets.apply(complexity_key, axis=1)
    targets = targets.sort_values(
        ["condition", "cv_balanced_accuracy", "cv_std", "best_candidate_gap"],
        ascending=[True, False, True, True],
        na_position="last",
    )
    ranks = []
    for _, group in targets.groupby("condition", sort=True):
        group = group.sort_values(
            ["cv_balanced_accuracy", "cv_std", "best_candidate_gap", "n_bands_selected", "n_channels_selected"],
            ascending=[False, True, True, True, True],
            na_position="last",
        )
        rank = 1
        for idx in group.index:
            ranks.append((idx, rank))
            rank += 1
    rank_map = dict(ranks)
    targets["near_tie_rank"] = targets.index.map(rank_map)
    targets["estimated_minutes_per_seed"] = targets["model"].map(MODEL_MINUTES).fillna(10.0)
    return targets.drop(columns=["_complexity_key"])


def command_for_row(row: pd.Series, *, seed: int, tag_suffix: str) -> str:
    dataset_key = DATASET_KEYS[(row["dataset"], row["scaler_scope"])]
    dataset = DATASETS[dataset_key]
    cmd, _summary_path = build_command(
        dataset,
        row["model"],
        row["config"],
        row["channel_rule"],
        row["band_rule"],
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
    return " ".join(shlex.quote(part) for part in cmd)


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

    separator = "| " + " | ".join("-" * width for width in widths) + " |"
    return "\n".join([render_row(headers), separator, *(render_row(row) for row in rows)])


def write_outputs(targets: pd.DataFrame, *, seeds: list[int], output_prefix: Path, n_folds: int) -> None:
    output_prefix.parent.mkdir(parents=True, exist_ok=True)
    targets_csv = output_prefix.with_name(output_prefix.name + "_targets.csv")
    commands_csv = output_prefix.with_name(output_prefix.name + "_commands.csv")
    md_path = output_prefix.with_name(output_prefix.name + ".md")

    display_cols = [
        "dataset",
        "scaler_scope",
        "condition",
        "model",
        "config",
        "channel_rule",
        "band_rule",
        "cv_balanced_accuracy",
        "cv_std",
        "near_tie_margin_one_se",
        "delta_from_condition_best",
        "delta_0p01_sensitivity",
        "best_candidate_gap",
        "n_channels_selected",
        "n_bands_selected",
        "near_tie_rank",
        "estimated_minutes_per_seed",
        "summary_file",
    ]
    targets[display_cols].to_csv(targets_csv, index=False)

    command_rows = []
    for _, row in targets.iterrows():
        for seed in seeds:
            command_rows.append(
                {
                    "condition": row["condition"],
                    "model": row["model"],
                    "config": row["config"],
                    "channel_rule": row["channel_rule"],
                    "band_rule": row["band_rule"],
                    "seed": seed,
                    "estimated_minutes": row["estimated_minutes_per_seed"],
                    "command": command_for_row(row, seed=seed, tag_suffix="seed_stability"),
                }
            )
    commands = pd.DataFrame(command_rows)
    commands.to_csv(commands_csv, index=False)

    total_minutes = float(commands["estimated_minutes"].sum()) if not commands.empty else 0.0
    by_model = (
        commands.groupby("model", dropna=False)["estimated_minutes"]
        .agg(jobs="count", estimated_minutes="sum")
        .reset_index()
        .sort_values("estimated_minutes", ascending=False)
    )
    by_condition = (
        commands.groupby("condition", dropna=False)["estimated_minutes"]
        .agg(jobs="count", estimated_minutes="sum")
        .reset_index()
        .sort_values("condition")
    )

    lines = [
        "# Near-Tie Seed-Stability Targets",
        "",
        "Generated from `reports/formal_modelwise_train_cv_aggregate.csv`.",
        "Held-out final-test results are not used.",
        "",
        "## Rule",
        "",
        f"- Primary near-tie screen: one-SE-style margin using `cv_std / sqrt({n_folds})` from the condition winner.",
        "- Targets are selected separately by dataset and scaler scope.",
        "- Additional seeds are pre-specified before execution.",
        f"- Additional seeds: {', '.join(map(str, seeds))}.",
        "",
        "## Summary",
        "",
        f"- Target rows: {len(targets)}",
        f"- Seed-stability jobs: {len(commands)}",
        f"- Rough total runtime estimate: {total_minutes / 60:.1f} hours ({total_minutes:.0f} minutes)",
        "",
        "Runtime estimates are intentionally rough and based on prior local run behavior by model family.",
        "",
        "## Estimated Time By Condition",
        "",
        df_to_markdown(by_condition) if not by_condition.empty else "No targets.",
        "",
        "## Estimated Time By Model",
        "",
        df_to_markdown(by_model) if not by_model.empty else "No targets.",
        "",
        "## Targets",
        "",
        df_to_markdown(targets[display_cols]) if not targets.empty else "No targets.",
        "",
        "## Output Files",
        "",
        f"- Targets CSV: `{targets_csv}`",
        f"- Commands CSV: `{commands_csv}`",
    ]
    md_path.write_text("\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Select formal near-tie seed-stability targets.")
    parser.add_argument("--aggregate", default="reports/formal_modelwise_train_cv_aggregate.csv")
    parser.add_argument("--output-prefix", default="reports/near_tie_seed_stability")
    parser.add_argument("--n-folds", type=int, default=5)
    parser.add_argument("--seeds", default="123,2026")
    args = parser.parse_args()

    aggregate_path = PROJECT_ROOT / args.aggregate
    df = pd.read_csv(aggregate_path)
    df = df[df["result_status"].eq("completed")].copy()
    df = df[df["final_test_skipped"].astype(str).str.lower().eq("true")].copy()
    df["cv_balanced_accuracy"] = pd.to_numeric(df["cv_balanced_accuracy"], errors="coerce")
    df["cv_std"] = pd.to_numeric(df["cv_std"], errors="coerce")
    df["best_candidate_gap"] = pd.to_numeric(df["best_candidate_gap"], errors="coerce")
    df = df.dropna(subset=["cv_balanced_accuracy", "cv_std"])
    df = add_near_tie_columns(df, n_folds=args.n_folds)
    targets = select_targets(df)
    seeds = [int(item.strip()) for item in args.seeds.split(",") if item.strip()]
    write_outputs(targets, seeds=seeds, output_prefix=PROJECT_ROOT / args.output_prefix, n_folds=args.n_folds)

    total_minutes = float((targets["estimated_minutes_per_seed"].sum() * len(seeds))) if not targets.empty else 0.0
    print(f"Selected target rows: {len(targets)}")
    print(f"Seed-stability jobs: {len(targets) * len(seeds)}")
    print(f"Rough total runtime estimate: {total_minutes / 60:.1f} hours ({total_minutes:.0f} minutes)")
    print(f"Wrote: {args.output_prefix}_targets.csv")
    print(f"Wrote: {args.output_prefix}_commands.csv")
    print(f"Wrote: {args.output_prefix}.md")


if __name__ == "__main__":
    main()
