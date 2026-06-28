from __future__ import annotations

import argparse
import pickle
from pathlib import Path
from typing import Any

import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)


QC_LADDER = [
    "robust_window_qc_standard",
    "robust_window_qc_mild",
    "robust_window_qc_retention_rescue",
    "minimal_no_extra_rejection",
]

QC_TAGS = {
    "primaryqc_sos": "robust_window_qc_standard",
    "mildqc_sos": "robust_window_qc_mild",
    "rescueqc_sos": "robust_window_qc_retention_rescue",
    "minimalqc_sos": "minimal_no_extra_rejection",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Summarize artifact-QC retention stop-rule diagnostics from feature DBs and QC reports."
    )
    parser.add_argument("--feature-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--qc-report-dir", type=Path, default=Path("reports/qc"))
    parser.add_argument("--output-dir", type=Path, default=Path("reports/preprocessing_audit"))
    parser.add_argument(
        "--glob",
        default="unified_features_cut_bands_*trainfit_*_0p3_30_0_30hz_*qc_sos.pkl",
        help="Feature DB glob relative to --feature-dir.",
    )
    parser.add_argument("--min-train-windows-hard", type=int, default=1)
    parser.add_argument("--min-train-windows-planned", type=int, default=3)
    parser.add_argument("--label-rejection-gap-warn", type=float, default=0.20)
    parser.add_argument("--site-rejection-gap-warn", type=float, default=0.20)
    parser.add_argument("--prefix", default="qc_ladder_stop_rule")
    return parser.parse_args()


def infer_dataset_scaler_qc(path: Path) -> dict[str, str]:
    name = path.name
    dataset = "expanded" if "expanded" in name else "paper" if "paper" in name else "unknown"
    scaler = "channel" if "channel" in name else "global" if "global" in name else "unknown"
    qc_mode = "unknown"
    qc_tag = "unknown"
    for tag, mode in QC_TAGS.items():
        if tag in name:
            qc_tag = tag
            qc_mode = mode
            break
    report_tag = name.removeprefix("unified_features_cut_bands_").removesuffix(".pkl")
    report_tag = report_tag.removesuffix("_qcfail_excluded")
    return {
        "dataset": dataset,
        "scaler": scaler,
        "qc_mode": qc_mode,
        "qc_tag": qc_tag,
        "report_tag": report_tag,
    }


def config_sort_key(config: str) -> tuple[float, float]:
    try:
        window, step = config.split("_")
        return float(window.removeprefix("w")), float(step.removeprefix("s"))
    except Exception:
        return (float("inf"), float("inf"))


def summarize_counts(arrays: list[Any]) -> dict[str, float | int]:
    counts = [int(getattr(arr, "shape", [0])[0]) for arr in arrays]
    s = pd.Series(counts, dtype="float64")
    return {
        "n_subjects": int(len(counts)),
        "zero_subjects": int((s == 0).sum()),
        "min_windows": int(s.min()) if len(s) else 0,
        "median_windows": float(s.median()) if len(s) else 0.0,
        "max_windows": int(s.max()) if len(s) else 0,
        "total_windows": int(s.sum()) if len(s) else 0,
    }


def read_gap(report_dir: Path, config: str, split: str, suffix: str, value_col: str) -> float | None:
    path = report_dir / config / f"{split}_{suffix}.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path)
    if df.empty or value_col not in df:
        return None
    return float(df[value_col].max() - df[value_col].min())


def make_rows(feature_paths: list[Path], qc_report_dir: Path, args: argparse.Namespace) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for path in feature_paths:
        meta = infer_dataset_scaler_qc(path)
        report_dir = qc_report_dir / meta["report_tag"]
        with path.open("rb") as f:
            db = pickle.load(f)
        configs = sorted(
            [key for key, val in db.items() if isinstance(val, dict) and "jim" in val and "iowa" in val],
            key=config_sort_key,
        )
        for config in configs:
            train = summarize_counts(db[config]["jim"])
            test = summarize_counts(db[config]["iowa"])
            label_gap = read_gap(report_dir, config, "train", "by_label", "rejection_rate")
            site_gap = read_gap(report_dir, config, "train", "by_site_id", "rejection_rate")
            hard_pass = (
                train["zero_subjects"] == 0
                and train["min_windows"] >= args.min_train_windows_hard
            )
            planned_pass = (
                train["zero_subjects"] == 0
                and train["min_windows"] >= args.min_train_windows_planned
            )
            rows.append(
                {
                    **meta,
                    "feature_db": path.name,
                    "config": config,
                    "train_zero_subjects": train["zero_subjects"],
                    "train_min_windows": train["min_windows"],
                    "train_median_windows": train["median_windows"],
                    "train_total_windows": train["total_windows"],
                    "test_zero_subjects_descriptive": test["zero_subjects"],
                    "test_min_windows_descriptive": test["min_windows"],
                    "test_median_windows_descriptive": test["median_windows"],
                    "test_total_windows_descriptive": test["total_windows"],
                    "train_label_rejection_gap": label_gap,
                    "train_site_rejection_gap": site_gap,
                    "hard_retention_pass": hard_pass,
                    "planned_min3_pass": planned_pass,
                    "label_balance_warning": (
                        label_gap is not None and label_gap > args.label_rejection_gap_warn
                    ),
                    "site_balance_warning": (
                        site_gap is not None and site_gap > args.site_rejection_gap_warn
                    ),
                }
            )
    return pd.DataFrame(rows)


def select_ladder(rows: pd.DataFrame) -> pd.DataFrame:
    selected: list[dict[str, Any]] = []
    if rows.empty:
        return pd.DataFrame()
    for (dataset, scaler), group in rows.groupby(["dataset", "scaler"], dropna=False):
        for qc_mode in QC_LADDER:
            qc_rows = group[group["qc_mode"] == qc_mode]
            feasible = qc_rows[qc_rows["hard_retention_pass"]].copy()
            if feasible.empty:
                continue
            feasible = feasible.sort_values(
                [
                    "planned_min3_pass",
                    "label_balance_warning",
                    "site_balance_warning",
                    "train_min_windows",
                    "train_median_windows",
                    "config",
                ],
                ascending=[False, True, True, False, False, True],
            )
            top = feasible.iloc[0].to_dict()
            top["ladder_selected"] = True
            top["selection_note"] = "first available QC ladder step passing hard train-retention rule"
            selected.append(top)
            break
        else:
            selected.append(
                {
                    "dataset": dataset,
                    "scaler": scaler,
                    "qc_mode": "none_available",
                    "config": "none",
                    "ladder_selected": False,
                    "selection_note": "no available QC ladder step passed hard train-retention rule",
                }
            )
    return pd.DataFrame(selected)


def md_table(df: pd.DataFrame, max_rows: int | None = None) -> str:
    if max_rows is not None:
        df = df.head(max_rows)
    if df.empty:
        return "_No rows._\n"
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"]
    for _, row in df.iterrows():
        vals = []
        for col in cols:
            val = row[col]
            if isinstance(val, float):
                vals.append(f"{val:.3f}")
            else:
                vals.append(str(val))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines) + "\n"


def write_outputs(rows: pd.DataFrame, selected: pd.DataFrame, output_dir: Path, prefix: str) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    rows_path = output_dir / f"{prefix}_all_configs.csv"
    selected_path = output_dir / f"{prefix}_selected.csv"
    md_path = output_dir / f"{prefix}_summary.md"
    rows.to_csv(rows_path, index=False)
    selected.to_csv(selected_path, index=False)

    overview_cols = [
        "dataset",
        "scaler",
        "qc_mode",
        "config",
        "train_zero_subjects",
        "train_min_windows",
        "train_median_windows",
        "test_zero_subjects_descriptive",
        "train_label_rejection_gap",
        "train_site_rejection_gap",
        "hard_retention_pass",
        "planned_min3_pass",
        "label_balance_warning",
        "site_balance_warning",
        "selection_note",
    ]
    selected_display = selected[[c for c in overview_cols if c in selected.columns]].copy()
    passing = rows[rows["hard_retention_pass"]].sort_values(
        ["dataset", "scaler", "qc_mode", "planned_min3_pass", "train_min_windows", "config"],
        ascending=[True, True, True, False, False, True],
    )
    passing_cols = [
        "dataset",
        "scaler",
        "qc_mode",
        "config",
        "train_zero_subjects",
        "train_min_windows",
        "train_median_windows",
        "test_zero_subjects_descriptive",
        "train_label_rejection_gap",
        "train_site_rejection_gap",
        "planned_min3_pass",
    ]
    md_path.write_text(
        "# QC ladder stop-rule summary\n\n"
        "This report applies the pre-specified artifact-QC retention ladder before model training. "
        "The hard stop rule uses training retention only. Held-out/test retention columns are descriptive and must not be used to tune thresholds.\n\n"
        "## Ladder-selected rows\n\n"
        + md_table(selected_display)
        + "\n## All hard-retention-passing rows\n\n"
        + md_table(passing[[c for c in passing_cols if c in passing.columns]], max_rows=80),
        encoding="utf-8",
    )


def main() -> None:
    args = parse_args()
    feature_paths = sorted(args.feature_dir.glob(args.glob))
    rows = make_rows(feature_paths, args.qc_report_dir, args)
    selected = select_ladder(rows)
    write_outputs(rows, selected, args.output_dir, args.prefix)
    print(f"Wrote {len(rows)} config rows from {len(feature_paths)} feature DBs.")
    print(f"Selected rows: {len(selected)}")


if __name__ == "__main__":
    main()
