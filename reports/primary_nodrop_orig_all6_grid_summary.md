# Original All6 Primary No-Drop Grid Summary

## Scope

- Dataset: original/paper-like payload.
- Model set: LGBM, XGB, CatBoost, RF, SVM, Logistic Regression.
- Hyperparameter profile: `all6_regularized`.
- Primary metric: subject-wise train-CV balanced accuracy.
- Domain-shift handling: no channel drop.
- Held-out final test: skipped for every row.
- Completed rows: 12.

## Top Completed Rows

| config | n_channels_selected | n_bands_selected | selected_bands | ensemble_cv_acc | ensemble_cv_std | best_candidate_model | best_candidate_val_acc | best_candidate_gap | ensemble_models | rf_count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w60_s60 | 24 | 4 | 8-10Hz|2-4Hz|4-6Hz|6-8Hz | 0.8600 | 0.0663 | RF | 0.8433 | 0.1058 | RF|RF|LGBM|RF|RF|CatBoost | 4 |
| w60_s60 | 38 | 3 | 8-10Hz|2-4Hz|4-6Hz | 0.8467 | 0.0951 | CatBoost | 0.8667 | 0.1197 | CatBoost|XGB | 0 |
| w60_s60 | 38 | 4 | 8-10Hz|2-4Hz|4-6Hz|6-8Hz | 0.8400 | 0.0403 | RF | 0.8400 | 0.1184 | RF|RF|RF | 3 |
| w60_s60 | 24 | 3 | 8-10Hz|2-4Hz|4-6Hz | 0.8233 | 0.0544 | RF | 0.8433 | 0.1060 | RF|LGBM|RF|RF|RF|RF | 5 |
| w40_s20 | 37 | 4 | 8-10Hz|2-4Hz|4-6Hz|6-8Hz | 0.8200 | 0.0591 | RF | 0.8067 | 0.0730 | RF|XGB|XGB|XGB|RF|XGB | 2 |
| w40_s20 | 23 | 4 | 8-10Hz|2-4Hz|4-6Hz|6-8Hz | 0.8200 | 0.0591 | XGB | 0.8400 | 0.0951 | XGB|RF|RF|RF|XGB|XGB | 3 |
| w40_s20 | 23 | 3 | 8-10Hz|2-4Hz|4-6Hz | 0.8100 | 0.0807 | RF | 0.8400 | 0.0403 | RF|RF|LGBM|RF | 3 |
| w30_s15 | 24 | 4 | 8-10Hz|4-6Hz|6-8Hz|2-4Hz | 0.8067 | 0.0834 | RF | 0.8233 | 0.0929 | RF|RF | 2 |
| w30_s15 | 24 | 3 | 8-10Hz|4-6Hz|6-8Hz | 0.8067 | 0.0834 | XGB | 0.8067 | 0.0771 | XGB|LGBM | 0 |
| w30_s15 | 38 | 3 | 8-10Hz|4-6Hz|2-4Hz | 0.8067 | 0.0309 | RF | 0.8067 | 0.0823 | RF | 1 |
| w30_s15 | 38 | 4 | 8-10Hz|4-6Hz|2-4Hz|6-8Hz | 0.7933 | 0.0638 | CatBoost | 0.7933 | 0.1000 | CatBoost | 0 |
| w40_s20 | 37 | 3 | 8-10Hz|2-4Hz|4-6Hz | 0.7900 | 0.0886 | RF | 0.8067 | 0.0550 | RF|XGB|RF | 2 |

## Interpretation

- Best train-CV row: `w60_s60` with 24 channels, 4 bands, CV BA 0.8600, CV std 0.0663.
- Top all6 rows include RF-heavy ensembles; this should be reported as a model-pool outcome under the no-cap policy.
- This is train-CV-only evidence; no held-out final test was used.

## Files

- Row-level CSV: `reports/primary_nodrop_orig_all6_grid_results.csv`
- Sorted summary CSV: `reports/primary_nodrop_orig_all6_grid_summary.csv`
