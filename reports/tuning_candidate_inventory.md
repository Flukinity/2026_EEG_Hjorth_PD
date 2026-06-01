# Tuning Candidate Inventory

Generated from saved `step4_candidate_scores*.csv` files only. This report does not use held-out test results.

Exploratory gate defaults used for inventory only:

- validation accuracy >= 0.70
- train-validation gap <= 0.15
- train accuracy >= 0.65

These gates are not final model-selection decisions.

## expanded_all6

| track_id | file_name | n_candidates | model_types | top_candidate_stable_across_rules | additive_current_model | additive_current_rank | additive_current_val_acc | additive_current_gap | gate_additive_model | gate_additive_rank | gate_additive_val_acc | gate_additive_gap | gate_additive_passed_gates | multiplicative_model | multiplicative_rank | multiplicative_val_acc | multiplicative_gap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_auto_chcum60_k4_n25_seed42_ens6.csv | 150 | CatBoost,LGBM,LogReg,RF,SVM,XGB | True | CatBoost | 1 | 0.8063 | 0.0662 | CatBoost | 1 | 0.8063 | 0.0662 | True | CatBoost | 1 | 0.8063 | 0.0662 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_fixedgb3_k4_chcum60_n25_seed42_ens6.csv | 150 | CatBoost,LGBM,LogReg,RF,SVM,XGB | True | LGBM | 18 | 0.8058 | 0.0029 | LGBM | 18 | 0.8058 | 0.0029 | True | LGBM | 18 | 0.8058 | 0.0029 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_k4_chcum60_n25_seed42_ens6.csv | 150 | CatBoost,LGBM,LogReg,RF,SVM,XGB | True | LGBM | 15 | 0.7958 | 0.0155 | LGBM | 15 | 0.7958 | 0.0155 | True | LGBM | 15 | 0.7958 | 0.0155 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_rebuilt_0p3_30_0_30hz_drop7_drop14_all6_auto.csv | 120 | CatBoost,LGBM,LogReg,RF,SVM,XGB | True | CatBoost | 1 | 0.7758 | 0.0661 | CatBoost | 1 | 0.7758 | 0.0661 | True | CatBoost | 1 | 0.7758 | 0.0661 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_w40s10_chcum60_k4_reg_n25_seed42_ens4.csv | 150 | CatBoost,LGBM,LogReg,RF,SVM,XGB | False | RF | 6 | 0.8058 | 0.0565 | RF | 6 | 0.8058 | 0.0565 | True | RF | 2 | 0.7963 | 0.0506 |
| expanded_all6 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_all6_w40s10_chcum60_k4_reg_n25_seed42_ens6.csv | 150 | CatBoost,LGBM,LogReg,RF,SVM,XGB | False | RF | 6 | 0.8058 | 0.0565 | RF | 6 | 0.8058 | 0.0565 | True | RF | 2 | 0.7963 | 0.0506 |

## expanded_gb3

| track_id | file_name | n_candidates | model_types | top_candidate_stable_across_rules | additive_current_model | additive_current_rank | additive_current_val_acc | additive_current_gap | gate_additive_model | gate_additive_rank | gate_additive_val_acc | gate_additive_gap | gate_additive_passed_gates | multiplicative_model | multiplicative_rank | multiplicative_val_acc | multiplicative_gap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_elbow_second_derivative.csv | 60 | CatBoost,LGBM,XGB | True | LGBM | 18 | 0.8063 | 0.0024 | LGBM | 18 | 0.8063 | 0.0024 | True | LGBM | 18 | 0.8063 | 0.0024 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60.csv | 60 | CatBoost,LGBM,XGB | True | LGBM | 18 | 0.8058 | 0.0029 | LGBM | 18 | 0.8058 | 0.0029 | True | LGBM | 18 | 0.8058 | 0.0029 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n25_seed42.csv | 75 | CatBoost,LGBM,XGB | True | LGBM | 18 | 0.8058 | 0.0029 | LGBM | 18 | 0.8058 | 0.0029 | True | LGBM | 18 | 0.8058 | 0.0029 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n25_seed42_early65.csv | 75 | CatBoost,LGBM,XGB | True | LGBM | 18 | 0.8058 | 0.0029 | LGBM | 18 | 0.8058 | 0.0029 | True | LGBM | 18 | 0.8058 | 0.0029 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n25_seed42_early85.csv | 75 | CatBoost,LGBM,XGB | True | LGBM | 18 | 0.8058 | 0.0029 | LGBM | 18 | 0.8058 | 0.0029 | True | LGBM | 18 | 0.8058 | 0.0029 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n25_seed42_ens3.csv | 75 | CatBoost,LGBM,XGB | True | LGBM | 18 | 0.8058 | 0.0029 | LGBM | 18 | 0.8058 | 0.0029 | True | LGBM | 18 | 0.8058 | 0.0029 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n25_seed42_ens7.csv | 75 | CatBoost,LGBM,XGB | True | LGBM | 18 | 0.8058 | 0.0029 | LGBM | 18 | 0.8058 | 0.0029 | True | LGBM | 18 | 0.8058 | 0.0029 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n30_seed42.csv | 90 | CatBoost,LGBM,XGB | True | LGBM | 18 | 0.8058 | 0.0029 | LGBM | 18 | 0.8058 | 0.0029 | True | LGBM | 18 | 0.8058 | 0.0029 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop4_recdrop5_gb3_k3.csv | 60 | CatBoost,LGBM,XGB | True | LGBM | 18 | 0.7963 | 0.0226 | LGBM | 18 | 0.7963 | 0.0226 | True | LGBM | 18 | 0.7963 | 0.0226 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop4_recdrop5_gb3_k5.csv | 60 | CatBoost,LGBM,XGB | True | XGB | 8 | 0.7963 | 0.0226 | XGB | 8 | 0.7963 | 0.0226 | True | XGB | 8 | 0.7963 | 0.0226 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum50.csv | 60 | CatBoost,LGBM,XGB | True | LGBM | 9 | 0.7958 | 0.0155 | LGBM | 9 | 0.7958 | 0.0155 | True | LGBM | 9 | 0.7958 | 0.0155 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n25_seed123.csv | 75 | CatBoost,LGBM,XGB | True | LGBM | 22 | 0.7958 | 0.0155 | LGBM | 22 | 0.7958 | 0.0155 | True | LGBM | 22 | 0.7958 | 0.0155 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_n30_seed123.csv | 90 | CatBoost,LGBM,XGB | True | LGBM | 22 | 0.7958 | 0.0155 | LGBM | 22 | 0.7958 | 0.0155 | True | LGBM | 22 | 0.7958 | 0.0155 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum70.csv | 60 | CatBoost,LGBM,XGB | True | LGBM | 13 | 0.7958 | 0.0180 | LGBM | 13 | 0.7958 | 0.0180 | True | LGBM | 13 | 0.7958 | 0.0180 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop4_recdrop5_gb3_k4.csv | 60 | CatBoost,LGBM,XGB | True | XGB | 2 | 0.7858 | 0.0331 | XGB | 2 | 0.7858 | 0.0331 | True | XGB | 2 | 0.7858 | 0.0331 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_mild_n25_seed42.csv | 75 | CatBoost,LGBM,XGB | True | LGBM | 24 | 0.7858 | 0.0229 | LGBM | 24 | 0.7858 | 0.0229 | True | LGBM | 24 | 0.7858 | 0.0229 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_chcum60_relax_n25_seed42.csv | 75 | CatBoost,LGBM,XGB | True | XGB | 6 | 0.7858 | 0.0255 | XGB | 6 | 0.7858 | 0.0255 | True | XGB | 6 | 0.7858 | 0.0255 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k4_elbow_cumulative.csv | 60 | CatBoost,LGBM,XGB | True | LGBM | 14 | 0.7858 | 0.0229 | LGBM | 14 | 0.7858 | 0.0229 | True | LGBM | 14 | 0.7858 | 0.0229 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_gb3_k3.csv | 60 | CatBoost,LGBM,XGB | True | LGBM | 15 | 0.7853 | 0.0311 | LGBM | 15 | 0.7853 | 0.0311 | True | LGBM | 15 | 0.7853 | 0.0311 |
| expanded_gb3 | step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop7_recdrop7_gb3_k3.csv | 60 | CatBoost,LGBM,XGB | True | LGBM | 15 | 0.7853 | 0.0311 | LGBM | 15 | 0.7853 | 0.0311 | True | LGBM | 15 | 0.7853 | 0.0311 |

## orig_all6

| track_id | file_name | n_candidates | model_types | top_candidate_stable_across_rules | additive_current_model | additive_current_rank | additive_current_val_acc | additive_current_gap | gate_additive_model | gate_additive_rank | gate_additive_val_acc | gate_additive_gap | gate_additive_passed_gates | multiplicative_model | multiplicative_rank | multiplicative_val_acc | multiplicative_gap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n20_seed123.csv | 120 | CatBoost,LGBM,LogReg,RF,SVM,XGB | False | SVM | 4 | 0.8127 | 0.1873 | LGBM | 11 | 0.7236 | 0.0445 | True | LGBM | 11 | 0.7236 | 0.0445 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed123.csv | 150 | CatBoost,LGBM,LogReg,RF,SVM,XGB | False | SVM | 4 | 0.8127 | 0.1873 | CatBoost | 23 | 0.7764 | 0.1312 | True | LGBM | 11 | 0.7236 | 0.0445 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n30_seed123.csv | 180 | CatBoost,LGBM,LogReg,RF,SVM,XGB | False | SVM | 27 | 0.8127 | 0.1826 | CatBoost | 23 | 0.7764 | 0.1312 | True | LGBM | 11 | 0.7236 | 0.0445 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_auto.csv | 120 | CatBoost,LGBM,LogReg,RF,SVM,XGB | False | CatBoost | 1 | 0.7945 | 0.1085 | CatBoost | 1 | 0.7945 | 0.1085 | True | XGB | 16 | 0.7036 | 0.0692 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n20_seed42.csv | 120 | CatBoost,LGBM,LogReg,RF,SVM,XGB | False | CatBoost | 1 | 0.7945 | 0.1085 | CatBoost | 1 | 0.7945 | 0.1085 | True | XGB | 16 | 0.7036 | 0.0692 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42.csv | 150 | CatBoost,LGBM,LogReg,RF,SVM,XGB | False | CatBoost | 1 | 0.7945 | 0.1085 | CatBoost | 1 | 0.7945 | 0.1085 | True | LGBM | 25 | 0.7236 | 0.0632 |
| orig_all6 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_all6_tuned_n30_seed42.csv | 180 | CatBoost,LGBM,LogReg,RF,SVM,XGB | False | CatBoost | 1 | 0.7945 | 0.1085 | CatBoost | 1 | 0.7945 | 0.1085 | True | LGBM | 25 | 0.7236 | 0.0632 |

## orig_gb3

| track_id | file_name | n_candidates | model_types | top_candidate_stable_across_rules | additive_current_model | additive_current_rank | additive_current_val_acc | additive_current_gap | gate_additive_model | gate_additive_rank | gate_additive_val_acc | gate_additive_gap | gate_additive_passed_gates | multiplicative_model | multiplicative_rank | multiplicative_val_acc | multiplicative_gap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_cfg_w40_s20_full.csv | 150 | CatBoost,LGBM,XGB | True | XGB | 46 | 0.7618 | 0.0903 | XGB | 46 | 0.7618 | 0.0903 | True | XGB | 46 | 0.7618 | 0.0903 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_cfg_w40_s20_q25.csv | 75 | CatBoost,LGBM,XGB | True | LGBM | 15 | 0.7600 | 0.1012 | LGBM | 15 | 0.7600 | 0.1012 | True | LGBM | 15 | 0.7600 | 0.1012 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_stab_n20_seed42.csv | 60 | CatBoost,LGBM,XGB | True | LGBM | 15 | 0.7600 | 0.1012 | LGBM | 15 | 0.7600 | 0.1012 | True | LGBM | 15 | 0.7600 | 0.1012 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_stab_n25_seed42.csv | 75 | CatBoost,LGBM,XGB | True | LGBM | 15 | 0.7600 | 0.1012 | LGBM | 15 | 0.7600 | 0.1012 | True | LGBM | 15 | 0.7600 | 0.1012 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_manualk.csv | 150 | CatBoost,LGBM,XGB | False | LGBM | 43 | 0.8345 | 0.1284 | LGBM | 43 | 0.8345 | 0.1284 | True | XGB | 10 | 0.7764 | 0.0435 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_manualk_refactor_baseline.csv | 150 | CatBoost,LGBM,XGB | False | LGBM | 43 | 0.8345 | 0.1284 | LGBM | 43 | 0.8345 | 0.1284 | True | XGB | 10 | 0.7764 | 0.0435 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_manualk_refactor_check.csv | 150 | CatBoost,LGBM,XGB | False | LGBM | 43 | 0.8345 | 0.1284 | LGBM | 43 | 0.8345 | 0.1284 | True | XGB | 10 | 0.7764 | 0.0435 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_nextstep.csv | 150 | CatBoost,LGBM,XGB | False | CatBoost | 2 | 0.8345 | 0.1655 | CatBoost | 1 | 0.7945 | 0.1176 | True | CatBoost | 1 | 0.7945 | 0.1176 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop4_auto.csv | 150 | CatBoost,LGBM,XGB | False | LGBM | 47 | 0.8309 | 0.0999 | LGBM | 47 | 0.8309 | 0.0999 | True | XGB | 38 | 0.8127 | 0.0809 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_manualk.csv | 150 | CatBoost,LGBM,XGB | False | LGBM | 1 | 0.7618 | 0.2382 | LGBM | 1 | 0.7618 | 0.2382 | False | CatBoost | 1 | 0.6691 | 0.1506 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_manualk_refactor_baseline.csv | 150 | CatBoost,LGBM,XGB | False | LGBM | 1 | 0.7618 | 0.2382 | LGBM | 1 | 0.7618 | 0.2382 | False | CatBoost | 1 | 0.6691 | 0.1506 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_manualk_refactor_check.csv | 150 | CatBoost,LGBM,XGB | False | LGBM | 1 | 0.7618 | 0.2382 | LGBM | 1 | 0.7618 | 0.2382 | False | CatBoost | 1 | 0.6691 | 0.1506 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_auto.csv | 150 | CatBoost,LGBM,XGB | False | CatBoost | 13 | 0.7600 | 0.2308 | CatBoost | 13 | 0.7600 | 0.2308 | False | CatBoost | 11 | 0.7582 | 0.2280 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_stab_n20_seed123.csv | 60 | CatBoost,LGBM,XGB | False | LGBM | 10 | 0.7600 | 0.1104 | LGBM | 10 | 0.7600 | 0.1104 | True | XGB | 13 | 0.7418 | 0.0870 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_stab_n25_seed123.csv | 75 | CatBoost,LGBM,XGB | False | LGBM | 10 | 0.7600 | 0.1104 | LGBM | 10 | 0.7600 | 0.1104 | True | XGB | 13 | 0.7418 | 0.0870 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop7_cfg_w40_s40_q25.csv | 75 | CatBoost,LGBM,XGB | False | LGBM | 21 | 0.7073 | 0.1163 | LGBM | 21 | 0.7073 | 0.1163 | True | LGBM | 14 | 0.6273 | 0.0355 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop6.csv | 150 | CatBoost,LGBM,XGB | False | LGBM | 23 | 0.7055 | 0.1367 | LGBM | 23 | 0.7055 | 0.1367 | True | XGB | 45 | 0.5727 | 0.0203 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop6_auto.csv | 150 | CatBoost,LGBM,XGB | False | LGBM | 14 | 0.6673 | 0.0228 | LGBM | 11 | 0.7255 | 0.1492 | True | LGBM | 14 | 0.6673 | 0.0228 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop6_manualk.csv | 150 | CatBoost,LGBM,XGB | False | LGBM | 14 | 0.6673 | 0.0228 | LGBM | 11 | 0.7255 | 0.1492 | True | LGBM | 14 | 0.6673 | 0.0228 |
| orig_gb3 | step4_candidate_scores_0p3_30hz_0_30hz_drop6_manualk_refactor_baseline.csv | 150 | CatBoost,LGBM,XGB | False | LGBM | 14 | 0.6673 | 0.0228 | LGBM | 11 | 0.7255 | 0.1492 | True | LGBM | 14 | 0.6673 | 0.0228 |
