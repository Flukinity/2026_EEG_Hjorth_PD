# Scaling Diagnostic Decision Memo

Status: generated from saved artifacts. This memo does not freeze the final preprocessing protocol.

## Key Interpretation

- Current saved primary payloads appear to be post-filter site-wise robust-scaled artifacts.
- Therefore, they are best treated as transductive/retrospective harmonized sensitivity if held-out-site statistics were used.
- The diagnostic train-fitted rescaling views in this report are computed from already-saved payload values and are not a replacement for rebuilding a true unscaled-filtered train-fitted primary artifact.
- A formal primary train-fitted robust-scaling protocol should be implemented from unscaled filtered signals, with fit-provenance logging.

## Payload Diagnostics

### original_global

- Payload: `data/processed/paper_raw_trainfit_global_0p3_30.pkl`
- Dataset version: `paper_off_rest_trainfit_global_0p3_30`
- Notes: Rebuilt from paper raw mat files with 0.3-30.0 Hz MNE FIR filter, then train-fitted global robust scaling. Held-out test was excluded from scaler fit.
- Train site: UNM/Jim off_rest / subjects used: 54
- Test site: Iowa / subjects used: 28
- Label counts train/test: {'HC': 27, 'PD': 27} / {'HC': 14, 'PD': 14}

Site-classification diagnostics:

- `stored_payload`: site AUC=0.698, balanced accuracy=0.598
- `diagnostic_trainfit_global_rescale`: site AUC=0.698, balanced accuracy=0.598
- `diagnostic_trainfit_channel_rescale`: site AUC=0.642, balanced accuracy=0.644

### original_channel

- Payload: `data/processed/paper_raw_trainfit_channel_0p3_30.pkl`
- Dataset version: `paper_off_rest_trainfit_channel_0p3_30`
- Notes: Rebuilt from paper raw mat files with 0.3-30.0 Hz MNE FIR filter, then train-fitted channel robust scaling. Held-out test was excluded from scaler fit.
- Train site: UNM/Jim off_rest / subjects used: 54
- Test site: Iowa / subjects used: 28
- Label counts train/test: {'HC': 27, 'PD': 27} / {'HC': 14, 'PD': 14}

Site-classification diagnostics:

- `stored_payload`: site AUC=0.647, balanced accuracy=0.653
- `diagnostic_trainfit_global_rescale`: site AUC=0.647, balanced accuracy=0.653
- `diagnostic_trainfit_channel_rescale`: site AUC=0.642, balanced accuracy=0.644

### expanded_global

- Payload: `data/processed/expanded_iowa_train_jim_test_raw_trainfit_global_0p3_30_uv_aligned.pkl`
- Dataset version: `expanded_iowa_train_jim_test_trainfit_global_0p3_30`
- Notes: Rebuilt from master_df with MNE FIR 0.3-30.0 Hz filter, then train-fitted global robust scaling. Input unit alignment scales: Iowa=1e+06, Jim=1. Held-out test was excluded from scaler fit.
- Train site: Iowa expanded rebuilt / subjects used: 98
- Test site: Jim/UNM expanded rebuilt / subjects used: 56
- Label counts train/test: {'HC': 49, 'PD': 49} / {'HC': 28, 'PD': 28}

Site-classification diagnostics:

- `stored_payload`: site AUC=0.610, balanced accuracy=0.615
- `diagnostic_trainfit_global_rescale`: site AUC=0.610, balanced accuracy=0.615
- `diagnostic_trainfit_channel_rescale`: site AUC=0.723, balanced accuracy=0.653

### expanded_channel

- Payload: `data/processed/expanded_iowa_train_jim_test_raw_trainfit_channel_0p3_30_uv_aligned.pkl`
- Dataset version: `expanded_iowa_train_jim_test_trainfit_channel_0p3_30`
- Notes: Rebuilt from master_df with MNE FIR 0.3-30.0 Hz filter, then train-fitted channel robust scaling. Input unit alignment scales: Iowa=1e+06, Jim=1. Held-out test was excluded from scaler fit.
- Train site: Iowa expanded rebuilt / subjects used: 98
- Test site: Jim/UNM expanded rebuilt / subjects used: 56
- Label counts train/test: {'HC': 49, 'PD': 49} / {'HC': 28, 'PD': 28}

Site-classification diagnostics:

- `stored_payload`: site AUC=0.720, balanced accuracy=0.658
- `diagnostic_trainfit_global_rescale`: site AUC=0.720, balanced accuracy=0.658
- `diagnostic_trainfit_channel_rescale`: site AUC=0.723, balanced accuracy=0.653

## Feature Diagnostics

## Recommended Next Step

1. Add or rebuild an unscaled-filtered intermediate artifact if it is not already available.
2. Implement a true train-fitted robust-scaling payload builder that fits scaler statistics on train subjects/sites only and applies them unchanged to held-out test.
3. Save scaler fit provenance: fit split, fit site, fit subject count, held-out exclusion flag, median/IQR scope.
4. Keep existing site-wise scaled artifacts as transductive sensitivity.
5. Do not run formal model training until this preprocessing decision is recorded in the plan docs.
