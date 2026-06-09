# Primary No-Drop Expanded GB3 Grid Summary

Generated from train-CV summaries only. Held-out final test was skipped for all rows.

| experiment_tag | result_status | config | n_channels_selected | n_bands_selected | selected_bands | best_candidate_model | best_candidate_val_acc | best_candidate_gap | ensemble_models | ensemble_cv_acc | ensemble_cv_std | final_test_skipped | test_acc | failure_reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_gb3_w30_s15_chcum60min10_bandk4_n25 | completed | w30_s15 | 20 | 4 | 6-8Hz/8-10Hz/2-4Hz/4-6Hz | XGB | 0.8056 | 0.0796 | LGBM/XGB/CatBoost | 0.7956 | 0.0839 | True |  |  |
| expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_gb3_w40_s20_chcum60min10_bandk3_n25 | completed | w40_s20 | 21 | 3 | 6-8Hz/8-10Hz/2-4Hz | XGB | 0.7944 | 0.0575 | LGBM/XGB/CatBoost | 0.7956 | 0.0839 | True |  |  |
| expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_gb3_w30_s15_chcum60min10_bandk3_n25 | completed | w30_s15 | 20 | 3 | 6-8Hz/8-10Hz/2-4Hz | LGBM | 0.8156 | 0.0695 | LGBM/XGB/CatBoost | 0.7956 | 0.0839 | True |  |  |
| expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_gb3_w40_s20_chcum60min10_bandk4_n25 | completed | w40_s20 | 21 | 4 | 6-8Hz/8-10Hz/2-4Hz/4-6Hz | LGBM | 0.7944 | 0.0625 | LGBM/XGB/CatBoost | 0.7944 | 0.0841 | True |  |  |
| expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_gb3_w40_s20_chcum80min10_bandk4_n25 | completed | w40_s20 | 33 | 4 | 6-8Hz/8-10Hz/2-4Hz/4-6Hz | LGBM | 0.7944 | 0.0729 | LGBM/XGB/CatBoost | 0.7944 | 0.0841 | True |  |  |
| expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_gb3_w30_s15_chcum80min10_bandk3_n25 | completed | w30_s15 | 33 | 3 | 6-8Hz/8-10Hz/2-4Hz | CatBoost | 0.7956 | 0.0641 | LGBM/XGB/CatBoost | 0.7856 | 0.0732 | True |  |  |
| expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_gb3_w40_s20_chcum80min10_bandk3_n25 | completed | w40_s20 | 33 | 3 | 6-8Hz/8-10Hz/2-4Hz | XGB | 0.7944 | 0.0652 | LGBM/XGB/CatBoost | 0.7856 | 0.0797 | True |  |  |
| expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_gb3_w60_s60_chcum80min10_bandk4_n25 | completed | w60_s60 | 34 | 4 | 6-8Hz/8-10Hz/2-4Hz/14-16Hz | LGBM | 0.7844 | 0.0625 | LGBM/CatBoost/LGBM | 0.7844 | 0.1121 | True |  |  |
| expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_gb3_w30_s15_chcum80min10_bandk4_n25 | completed | w30_s15 | 33 | 4 | 6-8Hz/8-10Hz/2-4Hz/4-6Hz | CatBoost | 0.8056 | 0.0616 | LGBM/XGB/CatBoost | 0.7756 | 0.0668 | True |  |  |
| expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_gb3_w60_s60_chcum60min10_bandk3_n25 | completed | w60_s60 | 21 | 3 | 6-8Hz/8-10Hz/4-6Hz | LGBM | 0.7644 | 0.0850 | LGBM | 0.7644 | 0.0924 | True |  |  |
| expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_gb3_w60_s60_chcum80min10_bandk3_n25 | completed | w60_s60 | 34 | 3 | 6-8Hz/8-10Hz/2-4Hz | LGBM | 0.7844 | 0.0624 | LGBM/LGBM | 0.7644 | 0.0977 | True |  |  |
| expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_gb3_w60_s60_chcum60min10_bandk4_n25 | ineligible |  |  |  |  | XGB | 0.7833 | 0.0253 |  |  |  | True |  | No candidates passed the configured gates; relax the gates or rerun the candidate search. |

## Best Completed Row

- Experiment: `expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_primary_nodrop_balacc_expanded_gb3_w30_s15_chcum60min10_bandk4_n25`
- Config: `w30_s15`
- Channels selected: 20
- Bands selected: 4 (6-8Hz|8-10Hz|2-4Hz|4-6Hz)
- Ensemble CV balanced accuracy: 0.7956
- CV std: 0.0839
- Final test skipped: True
