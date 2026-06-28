# Expanded All6 Primary No-Drop Grid Summary

## Scope

- Dataset: expanded Iowa-train / Jim-test payload.
- Model set: LGBM, XGB, CatBoost, RF, SVM, Logistic Regression.
- Hyperparameter profile: `all6_regularized`.
- Primary metric: subject-wise train-CV balanced accuracy.
- Domain-shift handling: no channel drop.
- Held-out final test: skipped for every row.
- Grid: 3 window/step configs x 2 channel cumulative rules x 2 band counts = 12 rows.
- Completed rows: 9; ineligible rows: 3.

## Top Completed Rows

| config | n_channels_selected | n_bands_selected | selected_bands | ensemble_cv_acc | ensemble_cv_std | best_candidate_model | best_candidate_val_acc | best_candidate_gap | ensemble_models | rf_count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w40_s20 | 39.0000 | 4.0000 | 6-8Hz|8-10Hz|4-6Hz|2-4Hz | 0.8167 | 0.0905 | RF | 0.8167 | 0.0582 | RF|RF|RF | 3 |
| w40_s20 | 39.0000 | 3.0000 | 6-8Hz|8-10Hz|4-6Hz | 0.8156 | 0.0933 | RF | 0.8256 | 0.0391 | RF|RF|RF|RF|XGB|RF | 5 |
| w40_s20 | 27.0000 | 3.0000 | 6-8Hz|8-10Hz|2-4Hz | 0.8056 | 0.0842 | RF | 0.8156 | 0.0364 | RF|RF|RF|XGB|RF|RF | 5 |
| w30_s15 | 27.0000 | 4.0000 | 6-8Hz|8-10Hz|4-6Hz|2-4Hz | 0.8056 | 0.0861 | RF | 0.7956 | 0.0461 | RF|LGBM|LGBM | 1 |
| w40_s20 | 27.0000 | 4.0000 | 6-8Hz|8-10Hz|2-4Hz|4-6Hz | 0.8056 | 0.0861 | RF | 0.8156 | 0.0415 | RF|RF|RF|RF|LGBM|RF | 5 |
| w30_s15 | 27.0000 | 3.0000 | 6-8Hz|8-10Hz|4-6Hz | 0.8056 | 0.0924 | RF | 0.8256 | 0.0315 | RF|RF|LGBM|RF|LGBM|LGBM | 3 |
| w30_s15 | 39.0000 | 4.0000 | 6-8Hz|8-10Hz|4-6Hz|2-4Hz | 0.7956 | 0.0770 | RF | 0.8056 | 0.0668 | RF|RF|RF|LGBM|LGBM | 3 |
| w30_s15 | 39.0000 | 3.0000 | 6-8Hz|8-10Hz|4-6Hz | 0.7956 | 0.0839 | RF | 0.8056 | 0.0489 | RF|RF|XGB|LGBM|RF|RF | 4 |
| w60_s60 | 28.0000 | 4.0000 | 6-8Hz|4-6Hz|8-10Hz|14-16Hz | 0.7944 | 0.1013 | RF | 0.7944 | 0.0779 | RF | 1 |

## Ineligible Rows

| experiment_tag | failure_reason |
| --- | --- |
| `expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_all6_w60_s60_chcum60min10_bandk3_all6_regularized_n25_seed42_grid` | No candidates passed the configured gates; relax the gates or rerun the candidate search. |
| `expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_all6_w60_s60_chcum80min10_bandk3_all6_regularized_n25_seed42_grid` | No candidates passed the configured gates; relax the gates or rerun the candidate search. |
| `expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_all6_w60_s60_chcum80min10_bandk4_all6_regularized_n25_seed42_grid` | No candidates passed the configured gates; relax the gates or rerun the candidate search. |

## Interpretation

- Best train-CV row: `w40_s20` with 39 channels, 4 bands, CV BA 0.8167, CV std 0.0905.
- The best row is `w40_s20/chcum80min10/bandk4`; the next row is the same window/channel rule with `bandk3` at CV BA 0.8156.
- Top all6 ensembles are RF-heavy. This should be reported as an empirical model-pool outcome under the no-cap all6 policy, not manually corrected after selection.
- Compared with expanded GB3 no-drop, all6 improves the top train-CV balanced accuracy from the GB3 stability mean 0.8022 / fixed seed42 0.7956 to 0.8167 on the best all6 row.
- This is still train-CV-only evidence; no held-out final test was used.

## Files

- Row-level CSV: `reports/primary_nodrop_expanded_all6_grid_results.csv`
- Sorted summary CSV: `reports/primary_nodrop_expanded_all6_grid_summary.csv`
