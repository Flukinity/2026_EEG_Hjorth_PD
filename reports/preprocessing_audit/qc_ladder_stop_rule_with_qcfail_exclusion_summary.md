# QC ladder stop-rule summary

This report applies the pre-specified artifact-QC retention ladder before model training. The hard stop rule uses training retention only. Held-out/test retention columns are descriptive and must not be used to tune thresholds.

## Ladder-selected rows

| dataset | scaler | qc_mode | config | train_zero_subjects | train_min_windows | train_median_windows | test_zero_subjects_descriptive | train_label_rejection_gap | train_site_rejection_gap | hard_retention_pass | planned_min3_pass | label_balance_warning | site_balance_warning | selection_note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expanded | channel | robust_window_qc_retention_rescue | w20_s5 | 0 | 6 | 27.000 | 0 | 0.012 | 0.000 | True | True | False | False | first available QC ladder step passing hard train-retention rule |
| expanded | global | robust_window_qc_retention_rescue | w20_s5 | 0 | 6 | 27.000 | 0 | 0.012 | 0.000 | True | True | False | False | first available QC ladder step passing hard train-retention rule |
| paper | channel | robust_window_qc_mild | w20_s5 | 0 | 6 | 34.500 | 0 | 0.031 | 0.000 | True | True | False | False | first available QC ladder step passing hard train-retention rule |
| paper | global | robust_window_qc_mild | w20_s5 | 0 | 6 | 34.500 | 0 | 0.031 | 0.000 | True | True | False | False | first available QC ladder step passing hard train-retention rule |

## All hard-retention-passing rows

| dataset | scaler | qc_mode | config | train_zero_subjects | train_min_windows | train_median_windows | test_zero_subjects_descriptive | train_label_rejection_gap | train_site_rejection_gap | planned_min3_pass |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expanded | channel | robust_window_qc_retention_rescue | w20_s5 | 0 | 6 | 27.000 | 0 | 0.012 | 0.000 | True |
| expanded | channel | robust_window_qc_retention_rescue | w20_s10 | 0 | 4 | 14.000 | 0 | 0.011 | 0.000 | True |
| expanded | channel | robust_window_qc_retention_rescue | w20_s15 | 0 | 3 | 9.000 | 0 | 0.006 | 0.000 | True |
| expanded | channel | robust_window_qc_retention_rescue | w30_s7.5 | 0 | 3 | 17.000 | 0 | 0.010 | 0.000 | True |
| expanded | channel | robust_window_qc_retention_rescue | w20_s20 | 0 | 2 | 7.000 | 0 | 0.012 | 0.000 | False |
| expanded | channel | robust_window_qc_retention_rescue | w30_s15 | 0 | 2 | 9.000 | 0 | 0.009 | 0.000 | False |
| expanded | channel | robust_window_qc_retention_rescue | w30_s22.5 | 0 | 2 | 6.000 | 0 | 0.003 | 0.000 | False |
| expanded | channel | robust_window_qc_retention_rescue | w30_s30 | 0 | 1 | 5.000 | 0 | 0.010 | 0.000 | False |
| expanded | global | robust_window_qc_retention_rescue | w20_s5 | 0 | 6 | 27.000 | 0 | 0.012 | 0.000 | True |
| expanded | global | robust_window_qc_retention_rescue | w20_s10 | 0 | 4 | 14.000 | 0 | 0.011 | 0.000 | True |
| expanded | global | robust_window_qc_retention_rescue | w20_s15 | 0 | 3 | 9.000 | 0 | 0.006 | 0.000 | True |
| expanded | global | robust_window_qc_retention_rescue | w30_s7.5 | 0 | 3 | 17.000 | 0 | 0.010 | 0.000 | True |
| expanded | global | robust_window_qc_retention_rescue | w20_s20 | 0 | 2 | 7.000 | 0 | 0.012 | 0.000 | False |
| expanded | global | robust_window_qc_retention_rescue | w30_s15 | 0 | 2 | 9.000 | 0 | 0.009 | 0.000 | False |
| expanded | global | robust_window_qc_retention_rescue | w30_s22.5 | 0 | 2 | 6.000 | 0 | 0.003 | 0.000 | False |
| expanded | global | robust_window_qc_retention_rescue | w30_s30 | 0 | 1 | 5.000 | 0 | 0.010 | 0.000 | False |
| paper | channel | robust_window_qc_mild | w20_s5 | 0 | 6 | 34.500 | 0 | 0.031 | 0.000 | True |
| paper | channel | robust_window_qc_mild | w30_s7.5 | 0 | 5 | 22.000 | 1 | 0.037 | 0.000 | True |
| paper | channel | robust_window_qc_mild | w40_s10 | 0 | 4 | 16.000 | 1 | 0.044 | 0.000 | True |
| paper | channel | robust_window_qc_mild | w20_s10 | 0 | 3 | 18.000 | 0 | 0.032 | 0.000 | True |
| paper | channel | robust_window_qc_mild | w20_s15 | 0 | 3 | 12.000 | 0 | 0.019 | 0.000 | True |
| paper | channel | robust_window_qc_mild | w30_s15 | 0 | 3 | 11.000 | 1 | 0.041 | 0.000 | True |
| paper | channel | robust_window_qc_mild | w30_s22.5 | 0 | 2 | 7.500 | 1 | 0.039 | 0.000 | False |
| paper | channel | robust_window_qc_mild | w40_s20 | 0 | 2 | 8.000 | 1 | 0.053 | 0.000 | False |
| paper | channel | robust_window_qc_mild | w50_s12.5 | 0 | 2 | 12.000 | 1 | 0.059 | 0.000 | False |
| paper | channel | robust_window_qc_mild | w20_s20 | 0 | 1 | 9.000 | 1 | 0.008 | 0.000 | False |
| paper | channel | robust_window_qc_mild | w30_s30 | 0 | 1 | 6.000 | 1 | 0.041 | 0.000 | False |
| paper | channel | robust_window_qc_mild | w40_s30 | 0 | 1 | 6.000 | 1 | 0.037 | 0.000 | False |
| paper | channel | robust_window_qc_mild | w40_s40 | 0 | 1 | 4.000 | 1 | 0.057 | 0.000 | False |
| paper | channel | robust_window_qc_mild | w50_s25 | 0 | 1 | 6.000 | 1 | 0.044 | 0.000 | False |
| paper | channel | robust_window_qc_mild | w50_s37.5 | 0 | 1 | 4.000 | 1 | 0.035 | 0.000 | False |
| paper | channel | robust_window_qc_mild | w50_s50 | 0 | 1 | 3.000 | 1 | 0.054 | 0.000 | False |
| paper | channel | robust_window_qc_mild | w60_s15 | 0 | 1 | 9.000 | 1 | 0.058 | 0.000 | False |
| paper | channel | robust_window_qc_mild | w60_s30 | 0 | 1 | 5.000 | 1 | 0.049 | 0.000 | False |
| paper | channel | robust_window_qc_mild | w60_s45 | 0 | 1 | 3.000 | 1 | 0.045 | 0.000 | False |
| paper | channel | robust_window_qc_mild | w60_s60 | 0 | 1 | 3.000 | 1 | 0.046 | 0.000 | False |
| paper | global | robust_window_qc_mild | w20_s5 | 0 | 6 | 34.500 | 0 | 0.031 | 0.000 | True |
| paper | global | robust_window_qc_mild | w30_s7.5 | 0 | 5 | 22.000 | 1 | 0.037 | 0.000 | True |
| paper | global | robust_window_qc_mild | w40_s10 | 0 | 4 | 16.000 | 1 | 0.044 | 0.000 | True |
| paper | global | robust_window_qc_mild | w20_s10 | 0 | 3 | 18.000 | 0 | 0.032 | 0.000 | True |
| paper | global | robust_window_qc_mild | w20_s15 | 0 | 3 | 12.000 | 0 | 0.019 | 0.000 | True |
| paper | global | robust_window_qc_mild | w30_s15 | 0 | 3 | 11.000 | 1 | 0.041 | 0.000 | True |
| paper | global | robust_window_qc_mild | w30_s22.5 | 0 | 2 | 7.500 | 1 | 0.039 | 0.000 | False |
| paper | global | robust_window_qc_mild | w40_s20 | 0 | 2 | 8.000 | 1 | 0.053 | 0.000 | False |
| paper | global | robust_window_qc_mild | w50_s12.5 | 0 | 2 | 12.000 | 1 | 0.059 | 0.000 | False |
| paper | global | robust_window_qc_mild | w20_s20 | 0 | 1 | 9.000 | 1 | 0.008 | 0.000 | False |
| paper | global | robust_window_qc_mild | w30_s30 | 0 | 1 | 6.000 | 1 | 0.041 | 0.000 | False |
| paper | global | robust_window_qc_mild | w40_s30 | 0 | 1 | 6.000 | 1 | 0.037 | 0.000 | False |
| paper | global | robust_window_qc_mild | w40_s40 | 0 | 1 | 4.000 | 1 | 0.057 | 0.000 | False |
| paper | global | robust_window_qc_mild | w50_s25 | 0 | 1 | 6.000 | 1 | 0.044 | 0.000 | False |
| paper | global | robust_window_qc_mild | w50_s37.5 | 0 | 1 | 4.000 | 1 | 0.035 | 0.000 | False |
| paper | global | robust_window_qc_mild | w50_s50 | 0 | 1 | 3.000 | 1 | 0.054 | 0.000 | False |
| paper | global | robust_window_qc_mild | w60_s15 | 0 | 1 | 9.000 | 1 | 0.058 | 0.000 | False |
| paper | global | robust_window_qc_mild | w60_s30 | 0 | 1 | 5.000 | 1 | 0.049 | 0.000 | False |
| paper | global | robust_window_qc_mild | w60_s45 | 0 | 1 | 3.000 | 1 | 0.045 | 0.000 | False |
| paper | global | robust_window_qc_mild | w60_s60 | 0 | 1 | 3.000 | 1 | 0.046 | 0.000 | False |
