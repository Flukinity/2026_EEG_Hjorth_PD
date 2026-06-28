from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from script_bootstrap import add_project_paths


PROJECT_ROOT = add_project_paths(__file__)
DATA_DIR = PROJECT_ROOT / "data" / "processed"
REPORT_DIR = PROJECT_ROOT / "reports"


NATIVE_PATTERN = "*drop_compare_summary_*modelwise_nodrop_balacc_*w20_s5*literature_bounded_gate_ba_parsimony_n60_seed42*_*w20s5_lit_gateba_n60.csv"
FEATURE_PATTERN = "modelwise_feature_grid_summary_*.csv"

MODEL_LABELS = {
    "logreg": "LogReg",
    "lda": "LDA",
    "svm": "SVM",
    "rf": "RF",
    "extratrees": "ExtraTrees",
    "lgbm": "LGBM",
    "xgb": "XGB",
    "catboost": "CatBoost",
    "gnb": "GNB",
    "knn": "KNN",
}
MODEL_GROUPS = {
    "LogReg": "classical",
    "LDA": "classical",
    "SVM": "classical",
    "RF": "classical",
    "ExtraTrees": "classical",
    "LGBM": "boosted",
    "XGB": "boosted",
    "CatBoost": "boosted",
    "GNB": "all_feature_baseline",
    "KNN": "all_feature_baseline",
}


def condition_from_text(text: str) -> tuple[str, str, str]:
    if "paper_trainfit_global" in text or "paper_global" in text or "paperglob" in text:
        return "paper", "global", "mild_qc"
    if "paper_trainfit_channel" in text or "paper_channel" in text or "paperchan" in text:
        return "paper", "channel", "mild_qc"
    if "expglob" in text or "expanded_global" in text or "expanded_trainfit_global" in text:
        return "expanded", "global", "rescue_qc_qcfail_excluded"
    if "expchan" in text or "expanded_channel" in text or "expanded_trainfit_channel" in text:
        return "expanded", "channel", "rescue_qc_qcfail_excluded"
    return "unknown", "unknown", "unknown"


def model_from_text(text: str) -> str:
    for key, label in MODEL_LABELS.items():
        if re.search(rf"(^|_){key}(_|$)", text.lower()):
            return label
    return "unknown"


def native_rules_from_text(text: str) -> tuple[str, str, str]:
    match = re.search(r"_(w\d+_s\d+)_(ch[^_]+)_(band[^_]+)_", text)
    if not match:
        return "w20_s5", "unknown", "unknown"
    return match.group(1), match.group(2), match.group(3)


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


def collect_native_rows() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for path in sorted(DATA_DIR.glob(NATIVE_PATTERN)):
        df = pd.read_csv(path)
        if df.empty:
            continue
        record = df.iloc[0].to_dict()
        text = f"{path.name}_{record.get('experiment_tag', '')}"
        dataset, scaler_scope, qc_branch = condition_from_text(text)
        model = model_from_text(text)
        config, channel_rule, band_rule = native_rules_from_text(text)
        rows.append(
            {
                "source": "native_importance",
                "dataset": dataset,
                "scaler_scope": scaler_scope,
                "qc_branch": qc_branch,
                "model": model,
                "model_group": MODEL_GROUPS.get(model, "unknown"),
                "config": record.get("config", config) if pd.notna(record.get("config", pd.NA)) else config,
                "channel_rule": channel_rule,
                "band_rule": band_rule,
                "result_status": record.get("result_status"),
                "cv_balanced_accuracy": record.get("ensemble_cv_acc"),
                "cv_std": record.get("ensemble_cv_std"),
                "best_candidate_val_acc": record.get("best_candidate_val_acc"),
                "best_candidate_gap": record.get("best_candidate_gap"),
                "n_channels_selected": record.get("n_channels_selected"),
                "n_bands_selected": record.get("n_bands_selected"),
                "selected_bands": record.get("selected_bands"),
                "best_candidate_model": record.get("best_candidate_model"),
                "ensemble_models": record.get("ensemble_models"),
                "final_test_skipped": safe_bool(record.get("final_test_skipped")),
                "failure_reason": record.get("failure_reason"),
                "summary_file": str(path.relative_to(PROJECT_ROOT)),
            }
        )
    return rows


def collect_feature_rows() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for path in sorted(DATA_DIR.glob(FEATURE_PATTERN)):
        is_current_short_name = "lit_gateba_n60" in path.name and ("w20_s5" in path.name or "w20s5" in path.name)
        is_current_long_name = (
            "literature_bounded_gate_ba_parsimony_n60_seed42" in path.name
            and ("w20_s5" in path.name or "w20s5" in path.name)
        )
        if not (is_current_short_name or is_current_long_name):
            continue
        df = pd.read_csv(path)
        if df.empty:
            continue
        record = df.iloc[0].to_dict()
        text = f"{path.name}_{record.get('setting_id', '')}_{record.get('model_set', '')}"
        dataset, scaler_scope, qc_branch = condition_from_text(text)
        model = model_from_text(text)
        rows.append(
            {
                "source": "all_feature_grid",
                "dataset": dataset,
                "scaler_scope": scaler_scope,
                "qc_branch": qc_branch,
                "model": model,
                "model_group": MODEL_GROUPS.get(model, "unknown"),
                "config": record.get("config", "w20_s5"),
                "channel_rule": "all",
                "band_rule": "all",
                "result_status": record.get("result_status"),
                "cv_balanced_accuracy": record.get("ensemble_cv_acc"),
                "cv_std": record.get("ensemble_cv_std"),
                "best_candidate_val_acc": pd.NA,
                "best_candidate_gap": pd.NA,
                "n_channels_selected": pd.NA,
                "n_bands_selected": pd.NA,
                "selected_bands": pd.NA,
                "best_candidate_model": model,
                "ensemble_models": model,
                "final_test_skipped": safe_bool(record.get("final_test_skipped")),
                "failure_reason": record.get("failure_reason"),
                "summary_file": str(path.relative_to(PROJECT_ROOT)),
            }
        )
    return rows


def sort_completed(df: pd.DataFrame) -> pd.DataFrame:
    return df.sort_values(
        ["cv_balanced_accuracy", "cv_std", "best_candidate_gap", "dataset", "scaler_scope", "model"],
        ascending=[False, True, True, True, True, True],
        na_position="last",
    )


def df_to_markdown(df: pd.DataFrame) -> str:
    if df.empty:
        return ""
    text_df = df.copy()
    for col in text_df.columns:
        text_df[col] = text_df[col].map(lambda value: "" if pd.isna(value) else str(value))
    headers = list(text_df.columns)
    rows = text_df.values.tolist()
    widths = [
        max(len(header), *(len(row[idx]) for row in rows))
        for idx, header in enumerate(headers)
    ]

    def render_row(values: list[str]) -> str:
        cells = [value.ljust(widths[idx]) for idx, value in enumerate(values)]
        return "| " + " | ".join(cells) + " |"

    separator = "| " + " | ".join("-" * width for width in widths) + " |"
    return "\n".join([render_row(headers), separator, *(render_row(row) for row in rows)])


def write_markdown(
    aggregate: pd.DataFrame,
    status_counts: pd.DataFrame,
    best_by_condition: pd.DataFrame,
    top_completed: pd.DataFrame,
) -> None:
    md_path = REPORT_DIR / "formal_modelwise_train_cv_aggregate.md"
    lines: list[str] = []
    lines.append("# Formal Model-Wise Train-CV Aggregation")
    lines.append("")
    lines.append("Generated from current formal `w20_s5`, no-channel-drop, train-CV summary CSVs.")
    lines.append("Held-out final test outputs were not used for aggregation.")
    lines.append("")
    lines.append("## Scope")
    lines.append("")
    lines.append(f"- Total rows aggregated: {len(aggregate)}")
    lines.append("- Sources: native-importance summaries for LogReg/LDA/SVM/RF/ExtraTrees/LGBM/XGB/CatBoost; all-feature summaries for GNB/KNN.")
    lines.append("- Metric: subject-level CV balanced accuracy when a row is `completed`.")
    lines.append("")
    lines.append("## Status Counts")
    lines.append("")
    lines.append(df_to_markdown(status_counts))
    lines.append("")
    lines.append("## Best Completed Row Per Dataset/Scaling Scope")
    lines.append("")
    display_cols = [
        "dataset",
        "scaler_scope",
        "model",
        "model_group",
        "channel_rule",
        "band_rule",
        "cv_balanced_accuracy",
        "cv_std",
        "best_candidate_gap",
        "final_test_skipped",
    ]
    if best_by_condition.empty:
        lines.append("No completed rows found.")
    else:
        lines.append(df_to_markdown(best_by_condition[display_cols]))
    lines.append("")
    lines.append("## Top Completed Rows Overall")
    lines.append("")
    if top_completed.empty:
        lines.append("No completed rows found.")
    else:
        lines.append(df_to_markdown(top_completed[display_cols + ["summary_file"]].head(25)))
    lines.append("")
    lines.append("## Notes")
    lines.append("")
    lines.append("- Rows marked `ineligible` failed the pre-specified gates and are retained for audit, not model freeze.")
    lines.append("- `final_test_skipped` should remain `True` for every row before final model selection is frozen.")
    lines.append("- Near-tie and seed-stability review should be planned from this aggregate before any held-out final-test run.")
    md_path.write_text("\n".join(lines) + "\n")


def main() -> None:
    rows = collect_native_rows() + collect_feature_rows()
    if not rows:
        raise SystemExit("No formal model-wise rows found.")
    aggregate = pd.DataFrame(rows)
    aggregate["cv_balanced_accuracy"] = pd.to_numeric(aggregate["cv_balanced_accuracy"], errors="coerce")
    aggregate["cv_std"] = pd.to_numeric(aggregate["cv_std"], errors="coerce")
    aggregate["best_candidate_gap"] = pd.to_numeric(aggregate["best_candidate_gap"], errors="coerce")
    aggregate = aggregate.sort_values(
        ["dataset", "scaler_scope", "model_group", "model", "channel_rule", "band_rule"],
        na_position="last",
    )

    completed = aggregate[aggregate["result_status"].eq("completed")].copy()
    top_completed = sort_completed(completed)
    best_by_condition = (
        top_completed.groupby(["dataset", "scaler_scope"], as_index=False, sort=True)
        .head(1)
        .sort_values(["dataset", "scaler_scope"])
    )
    status_counts = (
        aggregate.groupby(["dataset", "scaler_scope", "model_group", "model", "result_status"], dropna=False)
        .size()
        .reset_index(name="n")
        .sort_values(["dataset", "scaler_scope", "model_group", "model", "result_status"])
    )

    REPORT_DIR.mkdir(exist_ok=True)
    aggregate.to_csv(REPORT_DIR / "formal_modelwise_train_cv_aggregate.csv", index=False)
    status_counts.to_csv(REPORT_DIR / "formal_modelwise_train_cv_status_counts.csv", index=False)
    best_by_condition.to_csv(REPORT_DIR / "formal_modelwise_train_cv_best_by_condition.csv", index=False)
    top_completed.to_csv(REPORT_DIR / "formal_modelwise_train_cv_top_completed.csv", index=False)
    write_markdown(aggregate, status_counts, best_by_condition, top_completed)

    print(f"Aggregated rows: {len(aggregate)}")
    print(f"Completed rows: {len(completed)}")
    print("Status counts:")
    print(status_counts.to_string(index=False))
    print("\nBest by condition:")
    if best_by_condition.empty:
        print("No completed rows.")
    else:
        print(
            best_by_condition[
                [
                    "dataset",
                    "scaler_scope",
                    "model",
                    "channel_rule",
                    "band_rule",
                    "cv_balanced_accuracy",
                    "cv_std",
                    "best_candidate_gap",
                ]
            ].to_string(index=False)
        )


if __name__ == "__main__":
    main()
