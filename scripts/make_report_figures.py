from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from script_bootstrap import add_project_paths

add_project_paths(__file__)

from pipeline_report_plotting import pct, save_figure, save_table


ROOT = Path(".")
REPORTS = ROOT / "reports"
OUT = REPORTS / "report_figures"
OUT.mkdir(parents=True, exist_ok=True)

FREEZE_PATH = REPORTS / "formal_modelwise_best_per_model_freeze_candidates.csv"
ENSEMBLE_PATH = REPORTS / "formal_traincv_ensemble_freeze_candidates.csv"
FINAL_TEST_PATH = REPORTS / "final_test_results_table.csv"

MODEL_ORDER = [
    "GNB",
    "KNN",
    "LogReg",
    "LDA",
    "SVM",
    "RF",
    "ExtraTrees",
    "LGBM",
    "XGB",
    "CatBoost",
]
MODEL_FAMILY_COLORS = {
    "all_feature_baseline": "#8c8c8c",
    "classical": "#4c78a8",
    "boosted": "#d9480f",
}


def _load_inputs() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    freeze = pd.read_csv(FREEZE_PATH)
    ensemble = pd.read_csv(ENSEMBLE_PATH)
    final = pd.read_csv(FINAL_TEST_PATH)
    return freeze, ensemble, final


def _condition(df: pd.DataFrame, dataset: str) -> pd.DataFrame:
    out = df[df["dataset"].eq(dataset)].copy()
    if "model" in out.columns:
        out["model"] = pd.Categorical(out["model"], MODEL_ORDER, ordered=True)
        out = out.sort_values(["scaler_scope", "model"])
    return out


def _fmt_bands(value: object, width: int = 22) -> str:
    if pd.isna(value) or str(value).strip() == "":
        return ""
    parts = str(value).split("|")
    lines = []
    line = ""
    for part in parts:
        add = part if not line else f", {part}"
        if len(line) + len(add) > width and line:
            lines.append(line)
            line = part
        else:
            line += add
    if line:
        lines.append(line)
    return "\n".join(lines)


def _display_name(dataset: str) -> str:
    return "Original / paper-like" if dataset == "paper" else "Expanded"


def make_config_heatmap(freeze: pd.DataFrame, dataset: str, number: int) -> Path:
    sub = _condition(freeze, dataset)
    eligible = sub[sub["freeze_status"].eq("candidate_selected")].copy()
    matrix = eligible.pivot_table(
        index="model",
        columns="scaler_scope",
        values="cv_balanced_accuracy",
        aggfunc="first",
    ).reindex(MODEL_ORDER)
    annot = eligible.assign(
        label=lambda x: x["config"].fillna("")
        + "\n"
        + x["channel_rule"].fillna("")
        + "\n"
        + x["band_rule"].fillna("")
    ).pivot_table(index="model", columns="scaler_scope", values="label", aggfunc="first").reindex(MODEL_ORDER)

    fig, ax = plt.subplots(figsize=(8.5, 7.5))
    sns.heatmap(
        matrix,
        annot=annot,
        fmt="",
        cmap="YlGnBu",
        vmin=0.75,
        vmax=0.91,
        linewidths=0.5,
        linecolor="white",
        cbar_kws={"label": "Train-CV balanced accuracy"},
        ax=ax,
    )
    ax.set_title(
        f"Figure {number}. {_display_name(dataset)} model-wise pipeline selection",
        loc="left",
        fontsize=14,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Train-fitted scaler scope")
    ax.set_ylabel("Model")
    fig.tight_layout()
    path = OUT / f"figure{number}_{dataset}_modelwise_config_heatmap.png"
    save_figure(fig, path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return path


def make_feature_selection_summary(freeze: pd.DataFrame, dataset: str, number: int) -> Path:
    sub = _condition(freeze, dataset)
    eligible = sub[sub["freeze_status"].eq("candidate_selected")].copy()
    band_counts: dict[str, int] = {}
    for bands in eligible["selected_bands"].dropna():
        for band in str(bands).split("|"):
            band_counts[band] = band_counts.get(band, 0) + 1
    band_df = pd.DataFrame(
        {"band": list(band_counts.keys()), "count": list(band_counts.values())}
    ).sort_values(["count", "band"], ascending=[False, True])

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.8), gridspec_kw={"width_ratios": [1.25, 1]})
    colors = [MODEL_FAMILY_COLORS.get(v, "#4c78a8") for v in eligible["model_group"]]
    sns.barplot(
        data=eligible,
        y="model",
        x="n_channels_selected",
        hue="scaler_scope",
        order=[m for m in MODEL_ORDER if m in eligible["model"].astype(str).tolist()],
        ax=axes[0],
    )
    axes[0].set_title("Selected channel count")
    axes[0].set_xlabel("Number of channels")
    axes[0].set_ylabel("Model")
    axes[0].grid(axis="x", alpha=0.25)
    axes[0].legend(title="Scaler", loc="lower right")

    axes[1].bar(band_df["band"], band_df["count"], color="#4c78a8")
    axes[1].set_title("Selected band occurrence")
    axes[1].set_xlabel("2-Hz band")
    axes[1].set_ylabel("Count across eligible rows")
    axes[1].tick_params(axis="x", rotation=45)
    axes[1].grid(axis="y", alpha=0.25)

    fig.suptitle(
        f"Figure {number}. {_display_name(dataset)} channel and band selection summary",
        x=0.01,
        ha="left",
        fontsize=14,
        fontweight="bold",
    )
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    path = OUT / f"figure{number}_{dataset}_channel_band_summary.png"
    save_figure(fig, path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return path


def make_train_cv_table(freeze: pd.DataFrame, dataset: str, number: int) -> Path:
    sub = _condition(freeze, dataset).copy()
    table = pd.DataFrame(
        {
            "Scaler": sub["scaler_scope"],
            "Family": sub["model_group"].fillna(""),
            "Model": sub["model"].astype(str),
            "Status": sub["freeze_status"].replace(
                {"candidate_selected": "selected", "no_eligible_candidate": "ineligible"}
            ),
            "Config": sub["config"].fillna(""),
            "Ch rule": sub["channel_rule"].fillna(""),
            "Band rule": sub["band_rule"].fillna(""),
            "CV BA (%)": sub["cv_balanced_accuracy"].map(pct),
            "Gap": sub["best_candidate_gap"].map(lambda x: "" if pd.isna(x) else f"{float(x):.3f}"),
        }
    )
    path = OUT / f"figure{number}_{dataset}_train_cv_ranking_table.png"
    save_table(
        table,
        f"Figure {number}. {_display_name(dataset)} train-CV freeze table",
        "Ineligible rows are retained as audit evidence under the pre-specified gates.",
        path,
        col_widths=[0.08, 0.11, 0.10, 0.12, 0.09, 0.13, 0.13, 0.08, 0.07],
        font_size=6.5,
        row_height=0.33,
        fig_width=15,
    )
    return path


def make_ensemble_table(ensemble: pd.DataFrame, dataset: str, number: int) -> Path:
    sub = _condition(ensemble, dataset).copy()
    table = pd.DataFrame(
        {
            "Scaler": sub["scaler_scope"],
            "Model": sub["model"].astype(str),
            "Config": sub["config"],
            "Gate-pass N": sub["n_gate_passing_candidates"].astype(int),
            "Selected k": sub["k"].astype(int),
            "Best k": sub["best_k"].astype(int),
            "Selected CV BA (%)": sub["cv_selected_balanced_accuracy"].map(pct),
            "Best CV BA (%)": sub["best_cv_selected_balanced_accuracy"].map(pct),
            "Rule": "smallest within 1-SE",
        }
    )
    path = OUT / f"figure{number}_{dataset}_ensemble_size_curve_table.png"
    save_table(
        table,
        f"Figure {number}. {_display_name(dataset)} within-model ensemble size-curve",
        "The train-CV-only parsimony rule selected k=1 for every eligible per-model pool.",
        path,
        col_widths=[0.09, 0.11, 0.09, 0.09, 0.08, 0.07, 0.12, 0.11, 0.18],
        font_size=7,
        row_height=0.42,
        fig_width=14,
    )
    return path


def make_final_test_table(final: pd.DataFrame, dataset: str, number: int) -> Path:
    sub = _condition(final, dataset).copy()
    sub = sub.sort_values(
        ["scaler_scope", "test_balanced_accuracy", "test_acc", "test_pd_recall"],
        ascending=[True, False, False, False],
    )
    table = pd.DataFrame(
        {
            "Scaler": sub["scaler_scope"],
            "Family": sub["model_group"],
            "Model": sub["model"].astype(str),
            "Config": sub["config"],
            "Channels": sub["n_channels_selected"].astype(int),
            "Bands": sub["n_bands_selected"].astype(int),
            "Selected bands": sub["selected_bands"].map(_fmt_bands),
            "CV BA (%)": sub["cv_balanced_accuracy"].map(pct),
            "Test BA (%)": sub["test_balanced_accuracy"].map(pct),
            "Acc (%)": sub["test_acc"].map(pct),
            "HC recall (%)": sub["test_hc_recall"].map(pct),
            "PD recall (%)": sub["test_pd_recall"].map(pct),
        }
    )
    path = OUT / f"figure{number}_{dataset}_heldout_final_test_table.png"
    save_table(
        table,
        f"Figure {number}. {_display_name(dataset)} held-out final-test performance",
        "Rows are exactly the pre-approved per-model best-single final-test targets.",
        path,
        col_widths=[0.07, 0.08, 0.09, 0.08, 0.06, 0.05, 0.17, 0.07, 0.08, 0.07, 0.08, 0.08],
        font_size=6.3,
        row_height=0.62,
        fig_width=17,
    )
    return path


def main() -> None:
    freeze, ensemble, final = _load_inputs()
    generated = [
        make_config_heatmap(freeze, "paper", 1),
        make_feature_selection_summary(freeze, "paper", 2),
        make_train_cv_table(freeze, "paper", 3),
        make_ensemble_table(ensemble, "paper", 4),
        make_final_test_table(final, "paper", 5),
        make_config_heatmap(freeze, "expanded", 6),
        make_feature_selection_summary(freeze, "expanded", 7),
        make_train_cv_table(freeze, "expanded", 8),
        make_ensemble_table(ensemble, "expanded", 9),
        make_final_test_table(final, "expanded", 10),
    ]
    print("Generated report figures:")
    for path in generated:
        print(f"- {path}")


if __name__ == "__main__":
    main()
