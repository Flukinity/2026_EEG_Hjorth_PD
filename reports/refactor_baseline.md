# Refactor Baseline

## Date

2026-06-01

## Git State

- Starting branch: `main`.
- Refactor branch created: `refactor/project-cleanup`.
- Pre-refactor checkpoint commit available: `82c0ad6 Add EEG PD report handoff and tuning scripts`.
- Uncommitted before this pass: copied/refactor instruction file and previously untracked non-final report artifacts (`reports/eeg_pd_figures.docx`, `reports/figures/`).

## Dataset Distinction

- Original/paper-like dataset: reported in Figures 1-5.
- Expanded Iowa/UI-train and Jim/UNM-test split: reported in Figures 6-10.
- These result groups must remain separate in filenames, captions, tables, and claims.

## Current Runnable Commands

These commands are lightweight or reporting-focused; broad training is intentionally excluded.

```bash
.venv/bin/python -m py_compile scripts/*.py
.venv/bin/python scripts/check_pipeline_sanity.py
.venv/bin/python scripts/make_report_figures.py
/Users/flukinity/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 scripts/build_report_docx.py
pytest
```

Potentially expensive commands:

```bash
.venv/bin/python scripts/run_drop_mode_comparison.py ...
.venv/bin/python scripts/build_unified_features_from_payload.py ...
.venv/bin/python scripts/run_adversarial_channel_ranking.py ...
```

Do not run these during documentation-only refactors unless explicitly requested.

## Existing Outputs

- Report figures: `reports/report_figures/figure1_...png` through `figure10_...png`.
- Captions: `reports/report_figures/figure_captions.md`.
- Word draft: `reports/eeg_pd_figures_methods.docx`.
- Document handoff: `reports/document_editing_handoff.md`.
- Saved metrics and candidate summaries live under `data/processed/` and are ignored by git.

## Metrics Table

Saved-output baseline only; experiments were not rerun during this refactor.

| Experiment | Dataset | Model | Train score | Test score | Gap | Sensitivity | Specificity | F1 | AUC | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| GB3 stability-selected | Original/paper-like | LGBM/XGB/CatBoost ensemble | Unknown from summary | ~82.1% | Unknown from summary | ~78.6% PD recall | ~85.7% HC recall | ~82.8 / 81.5 HC/PD | Unknown | Figure 5 row; selected from saved stability results |
| All-model-pool tentative | Original/paper-like | `ens6_nocap_majority` | Unknown from summary | ~75.0% mean | Unknown from summary | ~78.6% PD recall mean | ~71.4% HC recall mean | ~74.1 / 75.9 HC/PD for seed42 row | Unknown | Tentative; checked over seeds 42 and 123 |
| Frozen GB3 | Expanded Iowa/UI-train Jim/UNM-test | LGBM/XGB/CatBoost ensemble | Unknown from summary | 80.36% | Unknown from summary | 67.86% PD recall | 92.86% HC recall | Unknown | Unknown | Frozen expanded GB3 candidate |
| All-model stability-selected | Expanded Iowa/UI-train Jim/UNM-test | `all6_regularized ens6` | Unknown from summary | 76.79% | Unknown from summary | 64.29% PD recall | 89.29% HC recall | Unknown | Unknown | Comparator; higher internal CV, lower held-out test than GB3 |

## Figure Mapping

| Figure | Dataset | Method | Source file | Notes |
|---|---|---|---|---|
| 1 | Original/paper-like | GB3 window/step heatmap | `reports/report_figures/figure1_gb3_window_step_heatmap.png` | Final setting `w40_s20` |
| 2 | Original/paper-like | GB3 band importance | `reports/report_figures/figure2_gb3_band_importance.png` | Selected bands `8-10`, `6-8`, `22-24` Hz |
| 3 | Original/paper-like | All-model window/step heatmap | `reports/report_figures/figure3_all6_window_step_heatmap.png` | Final setting `w60_s30` |
| 4 | Original/paper-like | All-model band importance | `reports/report_figures/figure4_all6_band_importance.png` | Selected bands `8-10`, `2-4`, `4-6` Hz |
| 5 | Original/paper-like | Performance table | `reports/report_figures/figure5_gb3_performance_table.png` | GB3 vs all-model-pool tentative |
| 6 | Expanded | GB3 window/step heatmap | `reports/report_figures/figure6_expanded_gb3_window_step_heatmap.png` | Final setting `w60_s45` |
| 7 | Expanded | GB3 band importance | `reports/report_figures/figure7_expanded_gb3_band_importance.png` | Selected bands `6-8`, `8-10`, `2-4`, `14-16` Hz |
| 8 | Expanded | All-model window/step heatmap | `reports/report_figures/figure8_expanded_all6_window_step_heatmap.png` | Final setting `w40_s10` |
| 9 | Expanded | All-model band importance | `reports/report_figures/figure9_expanded_all6_band_importance.png` | Selected bands `6-8`, `8-10`, `2-4`, `4-6` Hz |
| 10 | Expanded | Performance table | `reports/report_figures/figure10_expanded_performance_table.png` | GB3 vs all-model stability-selected |

## Reproducibility Notes

- Baseline values above are based on saved outputs and report artifacts.
- Full recomputation would be expensive and was intentionally not performed.
- Exact source CSV tags should be used when writing final methods or result tables.
- `reports/eeg_pd_figures_methods.docx` could not be rendered with LibreOffice in a prior session because `soffice` was unavailable.

## Risks

- Some metrics are summarized from figure/report artifacts rather than a single locked results table.
- Original all-model `ens6_nocap_majority` is tentative and should not be overclaimed.
- Figure/table values and saved CSV values should be reconciled before final submission if exact percentages are required.

