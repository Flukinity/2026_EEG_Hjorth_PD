from __future__ import annotations

from pathlib import Path

from pipeline_runtime import configure_runtime

configure_runtime(matplotlib_backend=True)

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

MODEL_LABEL_MAP = {"CatBoost": "CatB", "LogReg": "LogR"}


def save_figure(fig, path: Path, **kwargs) -> tuple[Path, Path]:
    """Save report figures as PNG and EPS siblings."""

    fig.savefig(path, **kwargs)
    eps_path = path.with_suffix(".eps")
    eps_kwargs = dict(kwargs)
    eps_kwargs.pop("dpi", None)
    fig.savefig(eps_path, format="eps", **eps_kwargs)
    return path, eps_path


def pct(x):
    if pd.isna(x):
        return ""
    return f"{100 * float(x):.1f}"


def format_model_list(value):
    return "\n".join(MODEL_LABEL_MAP.get(part, part) for part in str(value).split("|"))


def save_table(
    df,
    title,
    footnote,
    path,
    highlight_config=None,
    col_widths=None,
    font_size=9,
    row_height=0.42,
    fig_width=14,
    cell_alignments=None,
):
    fig_h = max(3.2, 1.25 + row_height * len(df))
    fig, ax = plt.subplots(figsize=(fig_width, fig_h))
    ax.axis("off")
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold", pad=12)

    table = ax.table(
        cellText=df.values,
        colLabels=df.columns,
        cellLoc="center",
        colLoc="center",
        loc="center",
        bbox=[0, 0.13, 1, 0.78],
        colWidths=col_widths,
    )
    table.auto_set_font_size(False)
    table.set_fontsize(font_size)
    table.scale(1, 1.2)
    cell_alignments = cell_alignments or {}

    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor("#d0d7de")
        if row > 0 and col in cell_alignments:
            cell.set_text_props(ha=cell_alignments[col])
        if row == 0:
            cell.set_facecolor("#243447")
            cell.set_text_props(color="white", weight="bold")
        elif row % 2 == 0:
            cell.set_facecolor("#f6f8fa")
        else:
            cell.set_facecolor("white")

    if highlight_config and "Config" in df.columns:
        config_col = list(df.columns).index("Config")
        for i, value in enumerate(df["Config"], start=1):
            if value == highlight_config:
                for col in range(len(df.columns)):
                    table[(i, col)].set_facecolor("#fff3bf")
                    table[(i, col)].set_text_props(weight="bold")
                table[(i, config_col)].set_facecolor("#ffd43b")

    if footnote:
        ax.text(0, 0.02, footnote, transform=ax.transAxes, fontsize=9, va="bottom", color="#374151")
    fig.tight_layout()
    save_figure(fig, path, dpi=220, bbox_inches="tight")
    plt.close(fig)


def make_window_step_heatmap(step1_path, *, title, output_name, final_config, out_dir: Path):
    raw = pd.read_csv(step1_path)
    score_col = "Selection_Score" if "Selection_Score" in raw.columns else "Avg_CV_Acc"
    grouped = (
        raw.groupby(["Config", "Window", "Step", "Overlap_Ratio", "Mean_Segments_Per_Subject"], as_index=False)
        .agg(
            Train_Acc=("Train_Acc", "mean"),
            Avg_CV_Acc=("Avg_CV_Acc", "mean"),
            Gap=("Gap", "mean"),
            Selection_Score=("Selection_Score", "mean"),
        )
        .sort_values(score_col, ascending=False)
        .reset_index(drop=True)
    )
    grouped["Rank"] = np.arange(1, len(grouped) + 1)

    heatmap_data = grouped.pivot_table(index="Window", columns="Step", values=score_col)
    heatmap_data = heatmap_data.sort_index().sort_index(axis=1)

    fig, ax = plt.subplots(figsize=(12, 8))
    sns.heatmap(
        heatmap_data,
        annot=True,
        cmap="viridis",
        fmt=".3f",
        linewidths=0.5,
        linecolor="white",
        cbar_kws={"label": score_col},
        ax=ax,
    )
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Step size (s)")
    ax.set_ylabel("Window size (s)")

    fig.tight_layout()

    path = out_dir / output_name
    save_figure(fig, path, dpi=220, bbox_inches="tight")
    plt.close(fig)

    return grouped, path


def make_band_importance_figure(band_path, *, title, output_name, selected_bands, out_dir: Path):
    band = pd.read_csv(band_path).rename(columns={"Unnamed: 0": "Band"})
    band = band.sort_values("Weighted_Avg", ascending=False).reset_index(drop=True)
    band["Rank"] = np.arange(1, len(band) + 1)
    band["Cumulative"] = band["Weighted_Avg"].cumsum() / band["Weighted_Avg"].sum()

    colors = ["#d9480f" if b in selected_bands else "#4c78a8" for b in band["Band"]]
    fig, ax1 = plt.subplots(figsize=(12, 5.8))
    ax1.bar(band["Band"], band["Weighted_Avg"], color=colors, alpha=0.9)
    ax1.set_title(title, loc="left", fontsize=14, fontweight="bold")
    ax1.set_ylabel("Weighted average importance")
    ax1.tick_params(axis="x", rotation=45)
    ax1.grid(axis="y", alpha=0.25)

    ax2 = ax1.twinx()
    ax2.plot(band["Band"], band["Cumulative"], color="#2b8a3e", marker="o", linewidth=2)
    ax2.set_ylabel("Cumulative importance")
    ax2.set_ylim(0, 1.05)

    for idx, row in band[band["Band"].isin(selected_bands)].iterrows():
        ax1.text(idx, row["Weighted_Avg"] + band["Weighted_Avg"].max() * 0.03, row["Band"], ha="center", fontsize=8, fontweight="bold")

    fig.tight_layout()
    path = out_dir / output_name
    save_figure(fig, path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return band, path
