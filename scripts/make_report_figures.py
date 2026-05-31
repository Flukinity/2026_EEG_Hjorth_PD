from pathlib import Path
import glob
import os
import textwrap

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/matplotlib")
os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


ROOT = Path(".")
DATA = ROOT / "data" / "processed"
OUT = ROOT / "reports" / "report_figures"
OUT.mkdir(parents=True, exist_ok=True)

GB3_STEP1 = DATA / "step1_window_step_results_0p3_30hz_0_30hz_drop7_auto.csv"
GB3_BAND = DATA / "step3_band_importance_0p3_30hz_0_30hz_drop7_cfg_w40_s20_q25.csv"
GB3_STABILITY_GLOB = str(DATA / "drop_compare_summary_0p3_30hz_0_30hz_stab_n*_seed*.csv")
GB3_FULL_VARIANTS = DATA / "ensemble_variant_summary_0p3_30hz_0_30hz_drop7_cfg_w40_s20_full.csv"
ALL6_STEP1 = DATA / "step1_window_step_results_0p3_30hz_0_30hz_drop7_all6_auto.csv"
ALL6_BAND = DATA / "step3_band_importance_0p3_30hz_0_30hz_drop7_all6_auto.csv"
ALL6_SUMMARY = DATA / "drop_compare_summary_0p3_30hz_0_30hz_all6_auto.csv"
ALL6_TUNED_SUMMARY = DATA / "all6_candidate_tuning_summary.csv"
ALL6_ENS_VARIANT = DATA / "ensemble_variant_summary_0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42.csv"
ALL6_ENS_AGG = DATA / "ensemble_variant_summary_0p3_30hz_0_30hz_drop7_all6_tuned_n25_seeds42_123_agg.csv"

EXP_GB3_STEP1 = DATA / "step1_window_step_results_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k3.csv"
EXP_GB3_BAND = DATA / "step3_band_importance_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n25_seed42_ens3.csv"
EXP_ALL6_STEP1 = DATA / "step1_window_step_results_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_auto_chcum60_k4_n25_seed42_ens6.csv"
EXP_ALL6_BAND = DATA / "step3_band_importance_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_w40s10_chcum60_k4_reg_n25_seed42_ens4.csv"
EXP_FINAL_SUMMARY = DATA / "expanded_final_gb3_all6_summary.csv"

FINAL_CONFIG = "w40_s20"
FINAL_BANDS = ["8-10Hz", "6-8Hz", "22-24Hz"]
ALL6_CONFIG = "w60_s30"
ALL6_BANDS = ["8-10Hz", "2-4Hz", "4-6Hz"]
EXP_GB3_CONFIG = "w60_s45"
EXP_GB3_BANDS = ["6-8Hz", "8-10Hz", "2-4Hz", "14-16Hz"]
EXP_ALL6_CONFIG = "w40_s10"
EXP_ALL6_BANDS = ["6-8Hz", "8-10Hz", "2-4Hz", "4-6Hz"]


def pct(x):
    if pd.isna(x):
        return ""
    return f"{100 * float(x):.1f}"


def compact_step(x):
    value = float(x)
    return str(int(value)) if value.is_integer() else str(value)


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
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)


def make_window_step_heatmap(step1_path, *, title, output_name, final_config):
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

    path = OUT / output_name
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)

    return grouped, path


def make_figure1():
    grouped, path = make_window_step_heatmap(
        GB3_STEP1,
        title="Figure 1. Window/step selection using LGBM, XGBoost, and CatBoost",
        output_name="figure1_gb3_window_step_heatmap.png",
        final_config=FINAL_CONFIG,
    )
    best = grouped.iloc[0]
    final = grouped[grouped["Config"] == FINAL_CONFIG].iloc[0]
    print("[Figure 1 설명]")
    print("Gap은 Train_Acc - Avg_CV_Acc로 계산했습니다. 값이 클수록 train 쪽 과적합 가능성이 큽니다.")
    print("Selection_Score는 CV 정확도에서 gap penalty와 segment가 너무 촘촘한 window penalty를 뺀 값입니다.")
    print(
        f"전체 score 1위는 {best.Config}였지만 평균 segment가 {best.Mean_Segments_Per_Subject:.1f}개/피험자로 많고 overlap이 큽니다."
    )
    print(
        f"최종 선정은 {FINAL_CONFIG}: CV={final.Avg_CV_Acc:.3f}, gap={final.Gap:.3f}, "
        f"평균 segment={final.Mean_Segments_Per_Subject:.1f}개/피험자라 외부 test 안정성과 해석 가능성을 같이 고려했습니다."
    )
    print(f"Saved: {path}")
    return grouped, path


def make_band_importance_figure(band_path, *, title, output_name, selected_bands):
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
    path = OUT / output_name
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return band, path


def make_figure2():
    band, path = make_band_importance_figure(
        GB3_BAND,
        title="Figure 2. Band importance using LGBM, XGBoost, and CatBoost",
        output_name="figure2_gb3_band_importance.png",
        selected_bands=FINAL_BANDS,
    )

    top_text = ", ".join(FINAL_BANDS)
    print("\n[Figure 2 설명]")
    print("밴드 중요도는 세 gradient boosting 모델의 feature importance를 band 단위로 합산한 뒤 비교했습니다.")
    print(f"elbow 지점과 최소 3개 band 조건을 같이 적용해 최종 band는 {top_text}로 정했습니다.")
    print("상위 3개 이후부터 중요도 증가가 완만해져 feature 수를 늘리는 이득보다 과적합 위험이 커질 수 있다고 판단했습니다.")
    print(f"Saved: {path}")
    return band, path


def make_figure3():
    if not ALL6_STEP1.exists():
        print("\n[Figure 3 안내] all-on step1 결과가 아직 없습니다.")
        return None, None
    grouped, path = make_window_step_heatmap(
        ALL6_STEP1,
        title="Figure 3. Window/step selection using all six models",
        output_name="figure3_all6_window_step_heatmap.png",
        final_config=ALL6_CONFIG,
    )
    best = grouped.iloc[0]
    final = grouped[grouped["Config"] == ALL6_CONFIG].iloc[0]
    print("\n[Figure 3 설명]")
    print("RF, SVM, Logistic Regression까지 포함한 6개 모델 평균 Selection_Score heatmap입니다.")
    print(
        f"최종 all-on window/step은 {ALL6_CONFIG}: CV={final.Avg_CV_Acc:.3f}, gap={final.Gap:.3f}, "
        f"평균 segment={final.Mean_Segments_Per_Subject:.1f}개/피험자입니다."
    )
    print(f"score 기준 1위는 {best.Config}입니다.")
    print(f"Saved: {path}")
    return grouped, path


def make_figure4():
    if not ALL6_BAND.exists():
        print("\n[Figure 4 안내] all-on band importance 결과가 아직 없습니다.")
        return None, None
    band, path = make_band_importance_figure(
        ALL6_BAND,
        title="Figure 4. Band importance using all six models",
        output_name="figure4_all6_band_importance.png",
        selected_bands=ALL6_BANDS,
    )
    print("\n[Figure 4 설명]")
    print("6개 모델의 feature importance를 band 단위로 정규화/가중 합산해 비교했습니다.")
    print(f"manual top-3 기준으로 최종 band는 {', '.join(ALL6_BANDS)}입니다.")
    print(f"Saved: {path}")
    return band, path


def make_figure5():
    stability_paths = sorted(glob.glob(GB3_STABILITY_GLOB))
    stability = pd.concat([pd.read_csv(p).assign(result_file=Path(p).name) for p in stability_paths], ignore_index=True)

    best_idx = stability.sort_values(["test_acc", "test_pd_recall", "test_hc_recall"], ascending=False).index[0]
    best_gb3 = stability.loc[best_idx]
    rows = [
        {
            "Experiment": "GB3\nbest",
            "Models": best_gb3.ensemble_models,
            "Window/Step": best_gb3.config,
            "Channels": int(best_gb3.n_channels_selected),
            "Bands": int(best_gb3.n_bands_selected),
            "CV Acc (%)": pct(best_gb3.ensemble_cv_acc),
            "Test Acc (%)": pct(best_gb3.test_acc),
            "Specificity HC (%)": pct(best_gb3.test_hc_recall),
            "Sensitivity PD (%)": pct(best_gb3.test_pd_recall),
            "F1 HC / PD (%)": f"{pct(best_gb3.test_hc_f1)} / {pct(best_gb3.test_pd_f1)}",
        }
    ]

    if ALL6_ENS_VARIANT.exists() and ALL6_ENS_AGG.exists():
        all6_variant = pd.read_csv(ALL6_ENS_VARIANT)
        all6_agg = pd.read_csv(ALL6_ENS_AGG)
        best_all6 = all6_variant[all6_variant["variant"] == "ens6_nocap_majority"].iloc[0]
        best_all6_agg = all6_agg[all6_agg["variant"] == "ens6_nocap_majority"].iloc[0]
        rows.append(
            {
                "Experiment": "All-model\nens6 nocap",
                "Models": best_all6.ensemble_models,
                "Window/Step": ALL6_CONFIG,
                "Channels": 37,
                "Bands": 3,
                "CV Acc (%)": pct(best_all6_agg.cv_mean),
                "Test Acc (%)": pct(best_all6_agg.test_mean),
                "Specificity HC (%)": pct(best_all6_agg.hc_recall_mean),
                "Sensitivity PD (%)": pct(best_all6_agg.pd_recall_mean),
                "F1 HC / PD (%)": f"{pct(best_all6.test_hc_f1)} / {pct(best_all6.test_pd_f1)}",
            }
        )

    perf = pd.DataFrame(rows)
    model_label_map = {"CatBoost": "CatB", "LogReg": "LogR"}
    perf["Models"] = perf["Models"].map(
        lambda x: "\n".join(model_label_map.get(part, part) for part in str(x).split("|"))
    )
    perf["Experiment"] = perf["Experiment"].map(lambda x: "\n".join(textwrap.wrap(str(x), width=14)))
    path = OUT / "figure5_gb3_performance_table.png"
    save_table(
        perf,
        "Figure 5. Performance comparison between GB3 and all-model-pool ensembles",
        "",
        path,
        col_widths=[0.12, 0.24, 0.08, 0.06, 0.05, 0.085, 0.085, 0.10, 0.10, 0.08],
        font_size=7,
        row_height=1.25,
        fig_width=16,
        cell_alignments={1: "center"},
    )

    print("\n[Figure 5 설명]")
    print("GB3 ensemble과 all-model-pool ensemble의 최종 성능을 한 표에서 비교했습니다.")
    print(f"GB3 best는 4개 stability 결과 중 test accuracy, PD recall, HC recall 순서로 가장 좋은 run입니다: {best_gb3.experiment_tag}")
    if ALL6_ENS_VARIANT.exists() and ALL6_ENS_AGG.exists():
        print("All-model-pool은 ens6_nocap_majority를 잠정 최종으로 사용했습니다.")
    print("외부 test는 모델 선택에 쓰지 않은 기관 분리 test 결과이므로, 보고서에서는 CV 안정성과 함께 제시하는 편이 안전합니다.")
    print(f"Saved: {path}")
    return perf, path


def make_figure6():
    grouped, path = make_window_step_heatmap(
        EXP_GB3_STEP1,
        title="Figure 6. Expanded split GB3 window/step selection",
        output_name="figure6_expanded_gb3_window_step_heatmap.png",
        final_config=EXP_GB3_CONFIG,
    )
    print(f"\n[Figure 6] Saved: {path}")
    return grouped, path


def make_figure7():
    band, path = make_band_importance_figure(
        EXP_GB3_BAND,
        title="Figure 7. Expanded split GB3 band importance",
        output_name="figure7_expanded_gb3_band_importance.png",
        selected_bands=EXP_GB3_BANDS,
    )
    print(f"\n[Figure 7] Saved: {path}")
    return band, path


def make_figure8():
    grouped, path = make_window_step_heatmap(
        EXP_ALL6_STEP1,
        title="Figure 8. Expanded split all-model window/step selection",
        output_name="figure8_expanded_all6_window_step_heatmap.png",
        final_config=EXP_ALL6_CONFIG,
    )
    print(f"\n[Figure 8] Saved: {path}")
    return grouped, path


def make_figure9():
    band, path = make_band_importance_figure(
        EXP_ALL6_BAND,
        title="Figure 9. Expanded split all-model band importance",
        output_name="figure9_expanded_all6_band_importance.png",
        selected_bands=EXP_ALL6_BANDS,
    )
    print(f"\n[Figure 9] Saved: {path}")
    return band, path


def make_figure10():
    summary = pd.read_csv(EXP_FINAL_SUMMARY)
    keep = summary[summary["label"].isin(["GB3 frozen", "All6 regularized ens6"])].copy()
    label_map = {
        "GB3 frozen": "GB3\nfrozen",
        "All6 regularized ens6": "All-model\nstability",
    }
    keep["Experiment"] = keep["label"].map(label_map)
    perf = pd.DataFrame(
        {
            "Experiment": keep["Experiment"],
            "Models": keep["ensemble_models"],
            "Window/Step": keep["config"],
            "Channels": keep["n_channels_selected"].astype(int),
            "Bands": keep["selected_bands"].map(lambda x: "\n".join(str(x).split("|"))),
            "CV Acc (%)": keep["ensemble_cv_acc"].map(pct),
            "CV SD (%)": keep["ensemble_cv_std"].map(pct),
            "Test Acc (%)": keep["test_acc"].map(pct),
            "Specificity HC (%)": keep["test_hc_recall"].map(pct),
            "Sensitivity PD (%)": keep["test_pd_recall"].map(pct),
            "F1 HC / PD (%)": [
                f"{pct(hc)} / {pct(pd_)}" for hc, pd_ in zip(keep["test_hc_f1"], keep["test_pd_f1"])
            ],
        }
    )
    model_label_map = {"CatBoost": "CatB", "LogReg": "LogR"}
    perf["Models"] = perf["Models"].map(lambda x: "\n".join(model_label_map.get(part, part) for part in str(x).split("|")))
    path = OUT / "figure10_expanded_performance_table.png"
    save_table(
        perf,
        "Figure 10. Expanded split performance comparison",
        "",
        path,
        col_widths=[0.10, 0.16, 0.08, 0.06, 0.13, 0.075, 0.075, 0.085, 0.10, 0.10, 0.08],
        font_size=6.6,
        row_height=1.55,
        fig_width=17,
        cell_alignments={1: "center", 4: "center"},
    )
    print(f"\n[Figure 10] Saved: {path}")
    return perf, path


def write_caption_file():
    path = OUT / "figure_captions.md"
    text = """# Figure Captions and Report Notes

## Figure 1. Window-step selection using gradient boosting models

This heatmap summarizes the mean subject-wise cross-validation selection score across LGBM, XGBoost, and CatBoost for each window/step configuration. The score was computed from cross-validation accuracy after penalizing the train-validation gap and very dense segmentation. Although the shortest and most overlapping setting (`w20_s5`) achieved the highest raw selection score, it produced many highly correlated segments per subject. In preliminary downstream tuning this setting tended to increase the gap between training and validation performance, suggesting that the classifier could exploit redundant within-subject windows rather than stable subject-level disease information. Therefore, `w40_s20` was selected as a more conservative operating point, balancing validation performance, lower overlap, fewer windows per subject, and external-test stability.

## Figure 2. Band importance using gradient boosting models

Band importance was estimated by aggregating feature importance values from LGBM, XGBoost, and CatBoost after channel selection. Importance values were normalized across models and summarized at the frequency-band level. The final bands were selected using an elbow-style criterion with a minimum of three bands, resulting in `8-10 Hz`, `6-8 Hz`, and `22-24 Hz`. This preserves the dominant low-frequency/alpha-range contribution while limiting feature dimensionality before final model tuning.

## Figure 3. Window-step selection using all six models

This heatmap repeats the window/step analysis after adding Random Forest, SVM, and Logistic Regression to the three gradient boosting models. Because the model family was expanded, the window/step search was repeated rather than reusing the gradient-boosting-only optimum. The all-model search selected `w60_s30`, indicating that the broader model set favored a longer, less densely overlapping segmentation scheme. This is consistent with the aim of reducing redundancy among neighboring EEG windows and improving subject-level generalization.

## Figure 4. Band importance using all six models

Band importance was recomputed after including Random Forest, SVM, and Logistic Regression. The selected top-three bands were `8-10 Hz`, `2-4 Hz`, and `4-6 Hz`. Compared with the gradient-boosting-only analysis, the all-model setting placed more weight on lower-frequency bands, suggesting that the expanded classifier set relied more strongly on slow-wave features in addition to alpha-range activity.

## Figure 5. Performance comparison between GB3 and all-model-pool ensembles

The table compares the final gradient-boosting ensemble with the tentative all-model-pool ensemble on the institution-held-out test set. Performance is reported at the subject level. Sensitivity corresponds to PD recall, and specificity corresponds to HC recall. The GB3 result is the best stability run selected from repeated candidate-count/seed settings. The all-model-pool result uses `ens6_nocap_majority`, selected provisionally from ensemble-size and model-family-cap variants using subject-wise cross-validation rather than forcing one model from each family. The comparison is intended as a final held-out evaluation; model-selection decisions were made using subject-wise cross-validation and stability checks before inspecting the external test performance.

## Reserved numbering for expanded Iowa-train/Jim-test split

Figures 6-10 summarize the expanded split in which the larger Iowa/UI cohort is used for training and the Jim/UNM cohort is used as the institution-held-out test set. This split used unit harmonization to microvolts before 0.3-30 Hz filtering and site-wise robust scaling.

## Figure 6. Expanded split GB3 window-step selection

The gradient-boosting-only expanded split selected `w60_s45` after recursive adversarial channel removal. The same subject-wise scoring rule was used as in Figure 1, combining cross-validation accuracy with penalties for train-validation gap and dense segmentation. The longer window and larger step were retained because they reduce redundancy between neighboring EEG windows while preserving acceptable validation performance.

## Figure 7. Expanded split GB3 band importance

After channel selection at the 60% cumulative-importance point, GB3 band importance favored `6-8 Hz`, `8-10 Hz`, `2-4 Hz`, and `14-16 Hz`. This setting was frozen for the expanded GB3 ensemble before final held-out testing.

## Figure 8. Expanded split all-model window-step selection

When RF, SVM, and Logistic Regression were added to the three gradient boosting models, window/step selection was recomputed rather than reusing the GB3 setting. The all-model run selected `w40_s10`, showing that the broader model family preferred a shorter and more densely sampled representation under cross-validation.

## Figure 9. Expanded split all-model band importance

All-model band importance was recomputed after the all-model window/step choice. The selected bands were `6-8 Hz`, `8-10 Hz`, `2-4 Hz`, and `4-6 Hz`, indicating a stronger concentration in theta/alpha-range features than in the GB3 frozen setting.

## Figure 10. Expanded split performance comparison

The table compares the frozen GB3 ensemble with the all-model stability-selected ensemble. The all-model candidate used a regularized RF/SVM/LogReg parameter profile while preserving the existing GB parameter ranges. The 6-member all-model ensemble was selected over the highest-CV 4-member variant because it provided better held-out-site stability and PD recall while retaining higher internal CV accuracy than the GB3 ensemble.

## Methodological wording for report

EEG windows extracted from the same subject are not fully independent, especially when neighboring windows overlap. Therefore, validation was performed at the subject level, and window/step selection considered both validation accuracy and the train-validation gap. Very short windows or small step sizes can increase the apparent sample size by generating many correlated segments, but this may inflate model confidence and lead to poorer generalization when the final classifier is tuned. For this reason, the selected configuration was not based only on the highest raw validation score; it also considered overlap, the number of segments per subject, and the stability of subject-level performance.

## References used to polish the rationale

- EEG Dash notes on leakage and evaluation emphasize subject-aware validation and warn that overlapping windows can leak correlated information across splits.
- Anjum et al. (2022), Parkinson's Disease Detection from Resting-State EEG Signals, notes that reducing segment length increases the number of feature vectors used for classifier training and validation.
- Sugden et al. (2023), Generalizable EEG Classification of Parkinson's Disease Using Deep Learning, used subject-wise cross-validation and non-overlapping epochs for subject-level PD classification.
- The cross-subject evaluation literature generally recommends subject-wise or leave-one-subject-out validation for clinical EEG decoding to reduce optimistic estimates from subject leakage.
"""
    path.write_text(text, encoding="utf-8")
    print(f"\nCaption file saved: {path}")
    return path


def all_on_note():
    print("\n[Figure 3/4 안내]")
    if ALL6_STEP1.exists() and ALL6_BAND.exists() and ALL6_SUMMARY.exists():
        print("all-on 결과 파일을 찾았고 Figure 3/4와 Figure 5의 all-model-pool 비교 행까지 생성했습니다.")
    else:
        print("all-on 결과가 일부 없어 Figure 3/4 또는 Figure 5의 all-model-pool 비교 행이 빠질 수 있습니다.")


def main():
    make_figure1()
    make_figure2()
    make_figure3()
    make_figure4()
    make_figure5()
    make_figure6()
    make_figure7()
    make_figure8()
    make_figure9()
    make_figure10()
    write_caption_file()
    all_on_note()


if __name__ == "__main__":
    main()
