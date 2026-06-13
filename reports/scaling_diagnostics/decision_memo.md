# Scaling Diagnostic Decision Memo

Status: generated from saved artifacts. This memo does not freeze the final preprocessing protocol.

## Key Interpretation

- Current saved primary payloads appear to be post-filter site-wise robust-scaled artifacts.
- Therefore, they are best treated as transductive/retrospective harmonized sensitivity if held-out-site statistics were used.
- The diagnostic train-fitted rescaling views in this report are computed from already-saved payload values and are not a replacement for rebuilding a true unscaled-filtered train-fitted primary artifact.
- A formal primary train-fitted robust-scaling protocol should be implemented from unscaled filtered signals, with fit-provenance logging.

## Payload Diagnostics

### original_paper_sitewise

- Payload: `/Users/flukinity/Desktop/KMU/Lab/Project/Projects/2026_eeg_pd_hjorth/data/processed/paper_raw_standardized_data_0p3_30.pkl`
- Dataset version: `paper_off_rest_rebuilt`
- Notes: Rebuilt from paper raw mat files with 0.3-30.0 Hz MNE FIR filter, then site-wise global robust scaling.
- Train site: UNM/Jim off_rest / subjects used: 54
- Test site: Iowa / subjects used: 28
- Label counts train/test: {'HC': 27, 'PD': 27} / {'HC': 14, 'PD': 14}

Site-classification diagnostics:

- `stored_payload`: site AUC=0.870, balanced accuracy=0.782
- `diagnostic_trainfit_global_rescale`: site AUC=0.870, balanced accuracy=0.782
- `diagnostic_trainfit_channel_rescale`: site AUC=0.892, balanced accuracy=0.809

### expanded_iowa_train_sitewise

- Payload: `/Users/flukinity/Desktop/KMU/Lab/Project/Projects/2026_eeg_pd_hjorth/data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl`
- Dataset version: `expanded_iowa_train_jim_test_rebuilt_0p3_30`
- Notes: Rebuilt from master_df with MNE FIR 0.3-30.0 Hz filter, then site-wise channel-wise robust scaling. Iowa is train and Jim/UNM is held-out test. Input unit alignment scales: Iowa=1e+06, Jim=1.
- Train site: Iowa expanded rebuilt / subjects used: 98
- Test site: Jim/UNM expanded rebuilt / subjects used: 56
- Label counts train/test: {'HC': 49, 'PD': 49} / {'HC': 28, 'PD': 28}

Site-classification diagnostics:

- `stored_payload`: site AUC=0.583, balanced accuracy=0.556
- `diagnostic_trainfit_global_rescale`: site AUC=0.583, balanced accuracy=0.556
- `diagnostic_trainfit_channel_rescale`: site AUC=0.586, balanced accuracy=0.561

## Feature Diagnostics

### original_paper_2hz

- Feature DB: `/Users/flukinity/Desktop/KMU/Lab/Project/Projects/2026_eeg_pd_hjorth/data/processed/unified_features_cut_bands_0p3_30hz_0_30hz.pkl`
- Configs summarized: w20_s10, w20_s15, w20_s20

- `w20_s10`: site AUC=0.539, balanced accuracy=0.536
- `w20_s15`: site AUC=0.532, balanced accuracy=0.582
- `w20_s20`: site AUC=0.576, balanced accuracy=0.563

### expanded_iowa_train_2hz

- Feature DB: `/Users/flukinity/Desktop/KMU/Lab/Project/Projects/2026_eeg_pd_hjorth/data/processed/unified_features_cut_bands_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz.pkl`
- Configs summarized: w20_s10, w20_s15, w20_s20

- `w20_s10`: site AUC=0.591, balanced accuracy=0.574
- `w20_s15`: site AUC=0.592, balanced accuracy=0.565
- `w20_s20`: site AUC=0.611, balanced accuracy=0.565

## Recommended Next Step

1. Add or rebuild an unscaled-filtered intermediate artifact if it is not already available.
2. Implement a true train-fitted robust-scaling payload builder that fits scaler statistics on train subjects/sites only and applies them unchanged to held-out test.
3. Save scaler fit provenance: fit split, fit site, fit subject count, held-out exclusion flag, median/IQR scope.
4. Keep existing site-wise scaled artifacts as transductive sensitivity.
5. Do not run formal model training until this preprocessing decision is recorded in the plan docs.
