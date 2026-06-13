# Primary QC SOS Feature DB Retention Summary

Generated after formal feature DB rebuilds. This summarizes retained feature rows after train-fitted `robust_window_qc_standard`; it is diagnostic only and does not use held-out labels for tuning.

## Highest zero-subject counts

| feature_db | config | split | n_subjects | zero_subjects | min_windows | median_windows | max_windows | total_windows | n_features |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_primaryqc_sos.pkl | w60_s60 | train | 98 | 12 | 0 | 2.0 | 5 | 185 | 2655 |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_primaryqc_sos.pkl | w60_s60 | train | 98 | 12 | 0 | 2.0 | 5 | 186 | 2655 |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_primaryqc_sos.pkl | w50_s37.5 | train | 98 | 11 | 0 | 3.0 | 8 | 273 | 2655 |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_primaryqc_sos.pkl | w50_s37.5 | train | 98 | 11 | 0 | 3.0 | 8 | 273 | 2655 |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_primaryqc_sos.pkl | w60_s30 | train | 98 | 11 | 0 | 3.0 | 10 | 323 | 2655 |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_primaryqc_sos.pkl | w60_s30 | train | 98 | 11 | 0 | 3.0 | 10 | 323 | 2655 |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_primaryqc_sos.pkl | w50_s50 | train | 98 | 10 | 0 | 2.0 | 6 | 216 | 2655 |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_primaryqc_sos.pkl | w50_s50 | train | 98 | 10 | 0 | 2.0 | 6 | 217 | 2655 |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_primaryqc_sos.pkl | w60_s45 | train | 98 | 10 | 0 | 2.0 | 7 | 219 | 2655 |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_primaryqc_sos.pkl | w60_s45 | train | 98 | 10 | 0 | 2.0 | 7 | 219 | 2655 |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_primaryqc_sos.pkl | w50_s25 | train | 98 | 10 | 0 | 4.0 | 12 | 397 | 2655 |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_primaryqc_sos.pkl | w50_s25 | train | 98 | 10 | 0 | 4.0 | 12 | 397 | 2655 |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_primaryqc_sos.pkl | w60_s15 | train | 98 | 10 | 0 | 6.0 | 19 | 590 | 2655 |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_primaryqc_sos.pkl | w60_s15 | train | 98 | 10 | 0 | 6.0 | 19 | 590 | 2655 |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_primaryqc_sos.pkl | w40_s40 | train | 98 | 9 | 0 | 3.0 | 8 | 292 | 2655 |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_primaryqc_sos.pkl | w40_s40 | train | 98 | 9 | 0 | 3.0 | 8 | 292 | 2655 |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_primaryqc_sos.pkl | w40_s30 | train | 98 | 9 | 0 | 4.0 | 11 | 358 | 2655 |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_primaryqc_sos.pkl | w40_s30 | train | 98 | 9 | 0 | 4.0 | 11 | 358 | 2655 |
| unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_primaryqc_sos.pkl | w40_s20 | train | 98 | 9 | 0 | 5.0 | 16 | 534 | 2655 |
| unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_primaryqc_sos.pkl | w40_s20 | train | 98 | 9 | 0 | 5.0 | 16 | 535 | 2655 |

## Output files

- `data/processed/unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_primaryqc_sos.pkl`
- `data/processed/unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_primaryqc_sos.pkl`
- `data/processed/unified_features_cut_bands_paper_trainfit_channel_0p3_30_0_30hz_primaryqc_sos.pkl`
- `data/processed/unified_features_cut_bands_paper_trainfit_global_0p3_30_0_30hz_primaryqc_sos.pkl`
