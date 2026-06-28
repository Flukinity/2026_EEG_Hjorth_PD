# mildqc_sos feature DB retention summary

Generated after feature DB rebuilds. This summarizes retained feature rows after train-fitted artifact QC; it is diagnostic only and does not use held-out labels or classifier performance for tuning.

## Overview by feature DB and split

| feature_db | split | configs | min_zero_subjects | median_zero_subjects | max_zero_subjects | best_min_windows | median_total_windows |
| --- | --- | --- | --- | --- | --- | --- | --- |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | test | 20 | 0 | 1.000 | 1 | 8 | 482.000 |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | train | 20 | 1 | 2.000 | 4 | 0 | 610.500 |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | test | 20 | 0 | 1.000 | 1 | 8 | 481.500 |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | train | 20 | 1 | 2.000 | 4 | 0 | 610.500 |
| unified_features_cut_bands_paper_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | test | 20 | 0 | 1.000 | 1 | 4 | 192.000 |
| unified_features_cut_bands_paper_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | train | 20 | 0 | 0.000 | 0 | 6 | 451.000 |
| unified_features_cut_bands_paper_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | test | 20 | 0 | 1.000 | 1 | 4 | 192.000 |
| unified_features_cut_bands_paper_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | train | 20 | 0 | 0.000 | 0 | 6 | 451.000 |

## Best configs by zero-retained-subject count

| feature_db | config | test | train | eligible_all_subjects_retained |
| --- | --- | --- | --- | --- |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w20_s10 | 0 | 1 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w20_s15 | 0 | 1 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w20_s20 | 0 | 1 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w20_s5 | 0 | 1 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w30_s15 | 0 | 1 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w30_s22.5 | 0 | 1 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w30_s7.5 | 0 | 1 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w30_s30 | 0 | 2 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w40_s10 | 1 | 2 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w40_s20 | 1 | 2 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w40_s40 | 1 | 2 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w50_s12.5 | 1 | 2 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w50_s25 | 1 | 2 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w50_s37.5 | 1 | 2 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w40_s30 | 1 | 3 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w50_s50 | 1 | 3 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w60_s15 | 1 | 3 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w60_s30 | 1 | 4 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w60_s45 | 1 | 4 | False |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl | w60_s60 | 1 | 4 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w20_s10 | 0 | 1 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w20_s15 | 0 | 1 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w20_s20 | 0 | 1 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w20_s5 | 0 | 1 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w30_s15 | 0 | 1 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w30_s22.5 | 0 | 1 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w30_s7.5 | 0 | 1 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w30_s30 | 0 | 2 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w40_s10 | 1 | 2 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w40_s20 | 1 | 2 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w40_s40 | 1 | 2 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w50_s12.5 | 1 | 2 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w50_s25 | 1 | 2 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w50_s37.5 | 1 | 2 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w40_s30 | 1 | 3 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w50_s50 | 1 | 3 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w60_s15 | 1 | 3 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w60_s30 | 1 | 4 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w60_s45 | 1 | 4 | False |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl | w60_s60 | 1 | 4 | False |
