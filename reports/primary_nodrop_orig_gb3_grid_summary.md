# Original GB3 Primary No-Drop Grid Summary

## Scope

- Dataset: original/paper-like payload.
- Model set: LGBM, XGB, CatBoost.
- Hyperparameter profile: `current`.
- Primary metric: subject-wise train-CV balanced accuracy.
- Domain-shift handling: no channel drop.
- Held-out final test: skipped for every row.
- Completed rows: 12.

## Top Completed Rows

| config | n_channels_selected | n_bands_selected | selected_bands | ensemble_cv_acc | ensemble_cv_std | best_candidate_model | best_candidate_val_acc | best_candidate_gap | ensemble_models |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w60_s60 | 16 | 4 | 8-10Hz|2-4Hz|4-6Hz|6-8Hz | 0.8600 | 0.0403 | LGBM | 0.8600 | 0.0844 | LGBM|XGB|CatBoost |
| w40_s20 | 19 | 3 | 8-10Hz|6-8Hz|2-4Hz | 0.8567 | 0.0429 | XGB | 0.8567 | 0.0505 | LGBM|XGB|XGB |
| w60_s60 | 16 | 3 | 8-10Hz|2-4Hz|4-6Hz | 0.8467 | 0.0826 | CatBoost | 0.8633 | 0.1094 | LGBM|XGB|CatBoost |
| w40_s20 | 19 | 4 | 8-10Hz|6-8Hz|2-4Hz|4-6Hz | 0.8400 | 0.0655 | XGB | 0.8400 | 0.0526 | LGBM|XGB|XGB |
| w40_s20 | 34 | 3 | 8-10Hz|2-4Hz|6-8Hz | 0.8400 | 0.0655 | XGB | 0.8400 | 0.0626 | LGBM|XGB|XGB |
| w40_s20 | 34 | 4 | 8-10Hz|2-4Hz|6-8Hz|4-6Hz | 0.8200 | 0.0591 | XGB | 0.8200 | 0.0874 | LGBM|XGB|XGB |
| w60_s60 | 32 | 3 | 8-10Hz|2-4Hz|4-6Hz | 0.8100 | 0.0620 | CatBoost | 0.8667 | 0.1056 | XGB|CatBoost|CatBoost |
| w30_s15 | 31 | 3 | 8-10Hz|6-8Hz|2-4Hz | 0.8033 | 0.0371 | LGBM | 0.8233 | 0.1115 | LGBM|XGB|CatBoost |
| w30_s15 | 31 | 4 | 8-10Hz|6-8Hz|2-4Hz|4-6Hz | 0.7933 | 0.0638 | CatBoost | 0.7933 | 0.1000 | CatBoost |
| w60_s60 | 32 | 4 | 8-10Hz|2-4Hz|4-6Hz|6-8Hz | 0.7933 | 0.0981 | XGB | 0.7933 | 0.1136 | XGB |
| w30_s15 | 17 | 3 | 8-10Hz|6-8Hz|4-6Hz | 0.7867 | 0.0686 | XGB | 0.8067 | 0.0635 | LGBM|XGB|XGB |
| w30_s15 | 17 | 4 | 8-10Hz|6-8Hz|4-6Hz|2-4Hz | 0.7733 | 0.0638 | CatBoost | 0.7733 | 0.1197 | CatBoost |

## Interpretation

- Best train-CV row: `w60_s60` with 16 channels, 4 bands, CV BA 0.8600, CV std 0.0403.
- The top family is `w60_s60/chcum60min10/bandk4`; near-tie stability should include the next close row `w40_s20/chcum60min10/bandk3` because its CV BA is 0.8567.
- This is train-CV-only evidence; no held-out final test was used.

## Files

- Row-level CSV: `reports/primary_nodrop_orig_gb3_grid_results.csv`
- Sorted summary CSV: `reports/primary_nodrop_orig_gb3_grid_summary.csv`
