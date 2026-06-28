# Formal Train-CV Ensemble Size-Curve Freeze

This is train-CV only. Held-out final test remains unused. For each eligible per-model candidate pool, k=1..Kmax was evaluated from gate-passing candidates. The frozen ensemble size is the smallest k within one-SE-style margin of the best train-CV ensemble size.

| dataset | scaler_scope | model | config | channel_rule | band_rule | k | n_gate_passing_candidates | cv_selected_balanced_accuracy | cv_selected_std | cv_selected_threshold | best_k | best_cv_selected_balanced_accuracy | near_tie_margin | selection_rule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expanded | channel | CatBoost | w20_s5 | chcum60min10 | bandelbowmin3 | 1 | 1 | 0.8167 | 0.0705 | 1 | 1 | 0.8167 | 0.0315 | smallest_k_within_one_se_of_best_size |
| expanded | channel | ExtraTrees | w20_s5 | chcum60min10 | bandk3 | 1 | 29 | 0.8156 | 0.0747 | 1 | 3 | 0.8256 | 0.0306 | smallest_k_within_one_se_of_best_size |
| expanded | channel | RF | w20_s5 | chcum60min10 | bandelbowmin3 | 1 | 4 | 0.8256 | 0.0830 | 1 | 1 | 0.8256 | 0.0371 | smallest_k_within_one_se_of_best_size |
| expanded | channel | SVM | w20_s5 | chcum60min10 | bandk3 | 1 | 6 | 0.8067 | 0.1077 | 1 | 1 | 0.8067 | 0.0482 | smallest_k_within_one_se_of_best_size |
| expanded | global | CatBoost | w20_s5 | chcum60min10 | bandk4 | 1 | 1 | 0.8267 | 0.0427 | 1 | 1 | 0.8267 | 0.0191 | smallest_k_within_one_se_of_best_size |
| expanded | global | ExtraTrees | w20_s5 | chcum60min10 | bandk3 | 1 | 26 | 0.8156 | 0.0747 | 1 | 3 | 0.8256 | 0.0306 | smallest_k_within_one_se_of_best_size |
| expanded | global | RF | w20_s5 | chelbowmin10 | bandelbowmin3 | 1 | 3 | 0.8156 | 0.0889 | 1 | 3 | 0.8256 | 0.0343 | smallest_k_within_one_se_of_best_size |
| expanded | global | SVM | w20_s5 | chcum60min10 | bandk3 | 1 | 6 | 0.8067 | 0.1077 | 1 | 1 | 0.8067 | 0.0482 | smallest_k_within_one_se_of_best_size |
| paper | channel | ExtraTrees | w20_s5 | chelbowmin10 | bandk3 | 1 | 27 | 0.8633 | 0.1040 | 1 | 7 | 0.8800 | 0.0311 | smallest_k_within_one_se_of_best_size |
| paper | channel | LDA | w20_s5 | chelbowmin10 | bandk4 | 1 | 6 | 0.8867 | 0.0770 | 1 | 4 | 0.9067 | 0.0285 | smallest_k_within_one_se_of_best_size |
| paper | channel | LogReg | w20_s5 | chcum60min10 | bandelbowmin3 | 1 | 3 | 0.8900 | 0.1348 | 1 | 3 | 0.9067 | 0.0635 | smallest_k_within_one_se_of_best_size |
| paper | channel | RF | w20_s5 | chelbowmin10 | bandk4 | 1 | 1 | 0.8067 | 0.1041 | 1 | 1 | 0.8067 | 0.0466 | smallest_k_within_one_se_of_best_size |
| paper | global | ExtraTrees | w20_s5 | chelbowmin10 | bandk3 | 1 | 27 | 0.8633 | 0.1040 | 1 | 7 | 0.8800 | 0.0311 | smallest_k_within_one_se_of_best_size |
| paper | global | LDA | w20_s5 | chelbowmin10 | bandk4 | 1 | 6 | 0.8867 | 0.0770 | 1 | 4 | 0.9067 | 0.0285 | smallest_k_within_one_se_of_best_size |
| paper | global | LogReg | w20_s5 | chcum60min10 | bandelbowmin3 | 1 | 3 | 0.8900 | 0.1348 | 1 | 3 | 0.9067 | 0.0635 | smallest_k_within_one_se_of_best_size |
| paper | global | RF | w20_s5 | chelbowmin10 | bandk4 | 1 | 1 | 0.8067 | 0.1041 | 1 | 1 | 0.8067 | 0.0466 | smallest_k_within_one_se_of_best_size |
