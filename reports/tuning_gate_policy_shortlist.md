# Gate Policy Candidate Shortlist

Generated from saved train-CV candidate tables only. No held-out test results are used.

Policy:

- primary: `gate_additive`
- sensitivity: `multiplicative`
- exact gate values are the per-track starting points in `reports/tuning_gate_starting_points.csv`

This is a starting shortlist, not a final freeze decision.

## expanded_all6

| track_id | source_file | model_type | rank | gate_score | gate_passed | multiplicative_score | val_acc | train_acc | gap | min_val_acc | max_gap | min_train_acc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_fixedgb3_k4_chcum60_n25_seed42_ens6.csv | LGBM | 18 | 0.8041 | True | 0.7980 | 0.8058 | 0.8087 | 0.0029 | 0.7983 | 0.0637 | 0.7889 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_w40s10_chcum60_k4_reg_n25_seed42_ens4.csv | RF | 6 | 0.7730 | True | 0.6540 | 0.8058 | 0.8623 | 0.0565 | 0.7983 | 0.0637 | 0.7889 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_w40s10_chcum60_k4_reg_n25_seed42_ens6.csv | RF | 6 | 0.7730 | True | 0.6540 | 0.8058 | 0.8623 | 0.0565 | 0.7983 | 0.0637 | 0.7889 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_k4_chcum60_n25_seed42_ens6.csv | LGBM | 15 | -998.2132 | False | 0.7547 | 0.7958 | 0.8113 | 0.0155 | 0.7983 | 0.0637 | 0.7889 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_fixedgb3_k4_chcum60_n25_seed42_ens6.csv | XGB | 8 | -998.2147 | False | 0.7479 | 0.7958 | 0.8138 | 0.0180 | 0.7983 | 0.0637 | 0.7889 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_k4_chcum60_n25_seed42_ens6.csv | XGB | 8 | -998.2147 | False | 0.7479 | 0.7958 | 0.8138 | 0.0180 | 0.7983 | 0.0637 | 0.7889 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_k4_chcum60_n25_seed42_ens6.csv | LGBM | 18 | -998.2162 | False | 0.7411 | 0.7958 | 0.8164 | 0.0206 | 0.7983 | 0.0637 | 0.7889 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_k4_chcum60_n25_seed42_ens6.csv | LGBM | 13 | -998.2176 | False | 0.7343 | 0.7958 | 0.8190 | 0.0232 | 0.7983 | 0.0637 | 0.7889 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_fixedgb3_k4_chcum60_n25_seed42_ens6.csv | LGBM | 23 | -998.2235 | False | 0.7074 | 0.7958 | 0.8291 | 0.0333 | 0.7983 | 0.0637 | 0.7889 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_k4_chcum60_n25_seed42_ens6.csv | XGB | 14 | -998.2265 | False | 0.6937 | 0.7958 | 0.8343 | 0.0385 | 0.7983 | 0.0637 | 0.7889 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_fixedgb3_k4_chcum60_n25_seed42_ens6.csv | LGBM | 9 | -998.2275 | False | 0.7258 | 0.7858 | 0.8087 | 0.0229 | 0.7983 | 0.0637 | 0.7889 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_k4_chcum60_n25_seed42_ens6.csv | LGBM | 4 | -998.2275 | False | 0.7258 | 0.7858 | 0.8087 | 0.0229 | 0.7983 | 0.0637 | 0.7889 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_fixedgb3_k4_chcum60_n25_seed42_ens6.csv | XGB | 2 | -998.2290 | False | 0.7191 | 0.7858 | 0.8113 | 0.0255 | 0.7983 | 0.0637 | 0.7889 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_fixedgb3_k4_chcum60_n25_seed42_ens6.csv | XGB | 5 | -998.2290 | False | 0.7191 | 0.7858 | 0.8113 | 0.0255 | 0.7983 | 0.0637 | 0.7889 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_fixedgb3_k4_chcum60_n25_seed42_ens6.csv | XGB | 15 | -998.2290 | False | 0.7191 | 0.7858 | 0.8113 | 0.0255 | 0.7983 | 0.0637 | 0.7889 |

## expanded_gb3

| track_id | source_file | model_type | rank | gate_score | gate_passed | multiplicative_score | val_acc | train_acc | gap | min_val_acc | max_gap | min_train_acc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_elbow_second_derivative.csv | LGBM | 18 | 0.8050 | True | 0.8000 | 0.8063 | 0.8087 | 0.0024 | 0.7854 | 0.0326 | 0.7787 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60.csv | LGBM | 18 | 0.8041 | True | 0.7980 | 0.8058 | 0.8087 | 0.0029 | 0.7854 | 0.0326 | 0.7787 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n25_seed42.csv | LGBM | 18 | 0.8041 | True | 0.7980 | 0.8058 | 0.8087 | 0.0029 | 0.7854 | 0.0326 | 0.7787 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n25_seed42_early65.csv | LGBM | 18 | 0.8041 | True | 0.7980 | 0.8058 | 0.8087 | 0.0029 | 0.7854 | 0.0326 | 0.7787 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n25_seed42_early85.csv | LGBM | 18 | 0.8041 | True | 0.7980 | 0.8058 | 0.8087 | 0.0029 | 0.7854 | 0.0326 | 0.7787 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n25_seed42_ens3.csv | LGBM | 18 | 0.8041 | True | 0.7980 | 0.8058 | 0.8087 | 0.0029 | 0.7854 | 0.0326 | 0.7787 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n25_seed42_ens7.csv | LGBM | 18 | 0.8041 | True | 0.7980 | 0.8058 | 0.8087 | 0.0029 | 0.7854 | 0.0326 | 0.7787 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n30_seed42.csv | LGBM | 18 | 0.8041 | True | 0.7980 | 0.8058 | 0.8087 | 0.0029 | 0.7854 | 0.0326 | 0.7787 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_elbow_logscore.csv | XGB | 14 | 0.8000 | True | 0.7399 | 0.8163 | 0.8444 | 0.0281 | 0.7854 | 0.0326 | 0.7787 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_elbow_min10.csv | XGB | 14 | 0.8000 | True | 0.7399 | 0.8163 | 0.8444 | 0.0281 | 0.7854 | 0.0326 | 0.7787 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_elbow_score.csv | XGB | 14 | 0.8000 | True | 0.7399 | 0.8163 | 0.8444 | 0.0281 | 0.7854 | 0.0326 | 0.7787 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_elbow_logscore.csv | XGB | 20 | 0.7996 | True | 0.7773 | 0.8058 | 0.8164 | 0.0106 | 0.7854 | 0.0326 | 0.7787 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_elbow_min10.csv | XGB | 20 | 0.7996 | True | 0.7773 | 0.8058 | 0.8164 | 0.0106 | 0.7854 | 0.0326 | 0.7787 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_elbow_score.csv | XGB | 20 | 0.7996 | True | 0.7773 | 0.8058 | 0.8164 | 0.0106 | 0.7854 | 0.0326 | 0.7787 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_elbow_second_derivative.csv | XGB | 1 | 0.7975 | True | 0.7656 | 0.8063 | 0.8215 | 0.0151 | 0.7854 | 0.0326 | 0.7787 |

## orig_all6

| track_id | source_file | model_type | rank | gate_score | gate_passed | multiplicative_score | val_acc | train_acc | gap | min_val_acc | max_gap | min_train_acc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_auto.csv | CatBoost | 1 | 0.7316 | True | 0.5071 | 0.7945 | 0.9031 | 0.1085 | 0.7945 | 0.1849 | 0.8731 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n20_seed42.csv | CatBoost | 1 | 0.7316 | True | 0.5071 | 0.7945 | 0.9031 | 0.1085 | 0.7945 | 0.1849 | 0.8731 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42.csv | CatBoost | 1 | 0.7316 | True | 0.5071 | 0.7945 | 0.9031 | 0.1085 | 0.7945 | 0.1849 | 0.8731 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n30_seed42.csv | CatBoost | 1 | 0.7316 | True | 0.5071 | 0.7945 | 0.9031 | 0.1085 | 0.7945 | 0.1849 | 0.8731 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n30_seed123.csv | SVM | 27 | 0.7068 | True | 0.3180 | 0.8127 | 0.9953 | 0.1826 | 0.7945 | 0.1849 | 0.8731 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_auto.csv | SVM | 18 | -998.2959 | False | 0.3054 | 0.8127 | 1.0000 | 0.1873 | 0.7945 | 0.1849 | 0.8731 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_auto.csv | SVM | 20 | -998.2959 | False | 0.3054 | 0.8127 | 1.0000 | 0.1873 | 0.7945 | 0.1849 | 0.8731 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n20_seed123.csv | SVM | 4 | -998.2959 | False | 0.3054 | 0.8127 | 1.0000 | 0.1873 | 0.7945 | 0.1849 | 0.8731 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n20_seed42.csv | SVM | 7 | -998.2959 | False | 0.3054 | 0.8127 | 1.0000 | 0.1873 | 0.7945 | 0.1849 | 0.8731 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed123.csv | SVM | 4 | -998.2959 | False | 0.3054 | 0.8127 | 1.0000 | 0.1873 | 0.7945 | 0.1849 | 0.8731 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42.csv | SVM | 7 | -998.2959 | False | 0.3054 | 0.8127 | 1.0000 | 0.1873 | 0.7945 | 0.1849 | 0.8731 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n30_seed123.csv | SVM | 4 | -998.2959 | False | 0.3054 | 0.8127 | 1.0000 | 0.1873 | 0.7945 | 0.1849 | 0.8731 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n30_seed42.csv | SVM | 7 | -998.2959 | False | 0.3054 | 0.8127 | 1.0000 | 0.1873 | 0.7945 | 0.1849 | 0.8731 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed123.csv | CatBoost | 23 | -998.2998 | False | 0.4367 | 0.7764 | 0.9076 | 0.1312 | 0.7945 | 0.1849 | 0.8731 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n30_seed123.csv | CatBoost | 23 | -998.2998 | False | 0.4367 | 0.7764 | 0.9076 | 0.1312 | 0.7945 | 0.1849 | 0.8731 |

## orig_gb3

| track_id | source_file | model_type | rank | gate_score | gate_passed | multiplicative_score | val_acc | train_acc | gap | min_val_acc | max_gap | min_train_acc |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_auto.csv | LGBM | 47 | 0.7730 | True | 0.5543 | 0.8309 | 0.9308 | 0.0999 | 0.7073 | 0.1367 | 0.8122 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_auto.csv | XGB | 38 | 0.7658 | True | 0.5935 | 0.8127 | 0.8937 | 0.0809 | 0.7073 | 0.1367 | 0.8122 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_manualk.csv | LGBM | 43 | 0.7601 | True | 0.4775 | 0.8345 | 0.9629 | 0.1284 | 0.7073 | 0.1367 | 0.8122 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_manualk_refactor_baseline.csv | LGBM | 43 | 0.7601 | True | 0.4775 | 0.8345 | 0.9629 | 0.1284 | 0.7073 | 0.1367 | 0.8122 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_manualk_refactor_check.csv | LGBM | 43 | 0.7601 | True | 0.4775 | 0.8345 | 0.9629 | 0.1284 | 0.7073 | 0.1367 | 0.8122 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_manualk.csv | XGB | 10 | 0.7511 | True | 0.6638 | 0.7764 | 0.8199 | 0.0435 | 0.7073 | 0.1367 | 0.8122 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_manualk_refactor_baseline.csv | XGB | 10 | 0.7511 | True | 0.6638 | 0.7764 | 0.8199 | 0.0435 | 0.7073 | 0.1367 | 0.8122 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_manualk_refactor_check.csv | XGB | 10 | 0.7511 | True | 0.6638 | 0.7764 | 0.8199 | 0.0435 | 0.7073 | 0.1367 | 0.8122 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_auto.csv | LGBM | 23 | 0.7470 | True | 0.5056 | 0.8127 | 0.9261 | 0.1134 | 0.7073 | 0.1367 | 0.8122 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_manualk.csv | XGB | 14 | 0.7419 | True | 0.4743 | 0.8145 | 0.9399 | 0.1253 | 0.7073 | 0.1367 | 0.8122 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_manualk_refactor_baseline.csv | XGB | 14 | 0.7419 | True | 0.4743 | 0.8145 | 0.9399 | 0.1253 | 0.7073 | 0.1367 | 0.8122 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_manualk_refactor_check.csv | XGB | 14 | 0.7419 | True | 0.4743 | 0.8145 | 0.9399 | 0.1253 | 0.7073 | 0.1367 | 0.8122 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_auto.csv | XGB | 9 | 0.7417 | True | 0.4737 | 0.8145 | 0.9401 | 0.1255 | 0.7073 | 0.1367 | 0.8122 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_manualk.csv | XGB | 11 | 0.7406 | True | 0.6103 | 0.7782 | 0.8429 | 0.0647 | 0.7073 | 0.1367 | 0.8122 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_manualk_refactor_baseline.csv | XGB | 11 | 0.7406 | True | 0.6103 | 0.7782 | 0.8429 | 0.0647 | 0.7073 | 0.1367 | 0.8122 |
