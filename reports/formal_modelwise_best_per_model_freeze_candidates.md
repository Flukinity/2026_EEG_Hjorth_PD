# Formal Model-Wise Best Candidate Per Model

Selection uses train-CV only: highest subject-level CV balanced accuracy within each dataset/scaler/model, then lower CV std, lower gap, fewer channels, and fewer bands as deterministic tie-breakers. Held-out final test remains skipped.

| dataset | scaler_scope | model | model_group | freeze_status | config | channel_rule | band_rule | cv_balanced_accuracy | cv_std | best_candidate_gap | n_channels_selected | n_bands_selected | final_test_skipped | failure_reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expanded | channel | CatBoost | boosted | candidate_selected | w20_s5 | chcum60min10 | bandelbowmin3 | 0.8167 | 0.0705 | 0.1109 | 16 | 3 | True |  |
| expanded | channel | ExtraTrees | classical | candidate_selected | w20_s5 | chcum60min10 | bandk3 | 0.8256 | 0.0684 | 0.0263 | 26 | 3 | True |  |
| expanded | channel | GNB | all_feature_baseline | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| expanded | channel | KNN | all_feature_baseline | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| expanded | channel | LDA | classical | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| expanded | channel | LGBM | boosted | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| expanded | channel | LogReg | classical | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| expanded | channel | RF | classical | candidate_selected | w20_s5 | chcum60min10 | bandelbowmin3 | 0.8156 | 0.0889 | 0.0993 | 22 | 3 | True |  |
| expanded | channel | SVM | classical | candidate_selected | w20_s5 | chcum60min10 | bandk3 | 0.8067 | 0.1077 | 0.0481 | 24 | 3 | True |  |
| expanded | channel | XGB | boosted | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| expanded | global | CatBoost | boosted | candidate_selected | w20_s5 | chcum60min10 | bandk4 | 0.8267 | 0.0427 | 0.1112 | 16 | 4 | True |  |
| expanded | global | ExtraTrees | classical | candidate_selected | w20_s5 | chcum60min10 | bandk3 | 0.8256 | 0.0684 | 0.0263 | 26 | 3 | True |  |
| expanded | global | GNB | all_feature_baseline | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| expanded | global | KNN | all_feature_baseline | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| expanded | global | LDA | classical | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| expanded | global | LGBM | boosted | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| expanded | global | LogReg | classical | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| expanded | global | RF | classical | candidate_selected | w20_s5 | chelbowmin10 | bandelbowmin3 | 0.8156 | 0.0889 | 0.0760 | 15 | 3 | True |  |
| expanded | global | SVM | classical | candidate_selected | w20_s5 | chcum60min10 | bandk3 | 0.8067 | 0.1077 | 0.0481 | 24 | 3 | True |  |
| expanded | global | XGB | boosted | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| paper | channel | CatBoost | boosted | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| paper | channel | ExtraTrees | classical | candidate_selected | w20_s5 | chelbowmin10 | bandk3 | 0.8600 | 0.0910 | 0.0906 | 10 | 3 | True |  |
| paper | channel | GNB | all_feature_baseline | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| paper | channel | KNN | all_feature_baseline | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| paper | channel | LDA | classical | candidate_selected | w20_s5 | chelbowmin10 | bandk4 | 0.8900 | 0.0455 | 0.1040 | 10 | 4 | True |  |
| paper | channel | LGBM | boosted | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| paper | channel | LogReg | classical | candidate_selected | w20_s5 | chcum60min10 | bandelbowmin3 | 0.8900 | 0.1348 | 0.1100 | 28 | 3 | True |  |
| paper | channel | RF | classical | candidate_selected | w20_s5 | chelbowmin10 | bandk4 | 0.8067 | 0.1041 | 0.1052 | 10 | 4 | True |  |
| paper | channel | SVM | classical | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| paper | channel | XGB | boosted | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| paper | global | CatBoost | boosted | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| paper | global | ExtraTrees | classical | candidate_selected | w20_s5 | chelbowmin10 | bandk3 | 0.8600 | 0.0910 | 0.0906 | 10 | 3 | True |  |
| paper | global | GNB | all_feature_baseline | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| paper | global | KNN | all_feature_baseline | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| paper | global | LDA | classical | candidate_selected | w20_s5 | chelbowmin10 | bandk4 | 0.8900 | 0.0455 | 0.1040 | 10 | 4 | True |  |
| paper | global | LGBM | boosted | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| paper | global | LogReg | classical | candidate_selected | w20_s5 | chcum60min10 | bandelbowmin3 | 0.8900 | 0.1348 | 0.1100 | 28 | 3 | True |  |
| paper | global | RF | classical | candidate_selected | w20_s5 | chelbowmin10 | bandk4 | 0.8067 | 0.1041 | 0.1098 | 10 | 4 | True |  |
| paper | global | SVM | classical | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
| paper | global | XGB | boosted | no_eligible_candidate |  |  |  |  |  |  |  |  | True | No completed row passed pre-specified gates |
