# Payload Outlier Audit

Status: diagnostic only. No exclusion, filtering, or model behavior was changed.

## Payloads

### original_global

- Payload: `/Users/flukinity/Desktop/KMU/Lab/Project/Projects/2026_eeg_pd_hjorth/data/processed/paper_raw_trainfit_global_0p3_30.pkl`
- Version: `paper_off_rest_trainfit_global_0p3_30`
- Scaling: `train_fitted_robust` / `global`
- Train/test subjects: 54 / 28

### original_channel

- Payload: `/Users/flukinity/Desktop/KMU/Lab/Project/Projects/2026_eeg_pd_hjorth/data/processed/paper_raw_trainfit_channel_0p3_30.pkl`
- Version: `paper_off_rest_trainfit_channel_0p3_30`
- Scaling: `train_fitted_robust` / `channel`
- Train/test subjects: 54 / 28

### expanded_global

- Payload: `/Users/flukinity/Desktop/KMU/Lab/Project/Projects/2026_eeg_pd_hjorth/data/processed/expanded_iowa_train_jim_test_raw_trainfit_global_0p3_30_uv_aligned.pkl`
- Version: `expanded_iowa_train_jim_test_trainfit_global_0p3_30`
- Scaling: `train_fitted_robust` / `global`
- Train/test subjects: 98 / 56

### expanded_channel

- Payload: `/Users/flukinity/Desktop/KMU/Lab/Project/Projects/2026_eeg_pd_hjorth/data/processed/expanded_iowa_train_jim_test_raw_trainfit_channel_0p3_30_uv_aligned.pkl`
- Version: `expanded_iowa_train_jim_test_trainfit_channel_0p3_30`
- Scaling: `train_fitted_robust` / `channel`
- Train/test subjects: 98 / 56

## Top Subject Outliers by Standard Deviation

| dataset | split | subject_index | subject_id | label | std | abs_q95 | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| original_global | train | 39 | train_039 | HC | 247.9 | 3.153 | -4.357e+04 | 1.65e+04 |
| expanded_global | train | 5 | PD1391 | PD | 211 | 8.656 | -1.451e+04 | 1.109e+04 |
| expanded_channel | train | 5 | PD1391 | PD | 158.3 | 8.138 | -1.255e+04 | 9587 |
| original_channel | train | 39 | train_039 | HC | 154.5 | 2.464 | -2.715e+04 | 1.028e+04 |
| original_global | train | 18 | train_018 | PD | 74.19 | 2.769 | -1263 | 2.17e+04 |
| original_channel | train | 18 | train_018 | PD | 48.22 | 2.209 | -820.6 | 1.41e+04 |
| expanded_global | test | 45 | 907_1_PD_REST | HC | 14.03 | 3.056 | -599.4 | 1520 |
| original_global | train | 44 | train_044 | HC | 13.66 | 3.066 | -590.9 | 1498 |
| expanded_channel | test | 45 | 907_1_PD_REST | HC | 11 | 3.175 | -456.8 | 1232 |
| original_channel | train | 44 | train_044 | HC | 10.78 | 2.572 | -473.7 | 1217 |
| expanded_global | train | 31 | PD1471 | PD | 9.616 | 9.151 | -445.7 | 453.6 |
| expanded_channel | test | 17 | 803_1_PD_REST | PD | 8.506 | 5.069 | -1586 | 78.66 |
| original_global | train | 1 | train_001 | PD | 8.126 | 3.96 | -453.6 | 467.2 |
| expanded_global | test | 17 | 803_1_PD_REST | PD | 7.708 | 6.109 | -210.4 | 165.3 |
| expanded_channel | train | 0 | PD1831 | PD | 5.818 | 9.359 | -138.3 | 217.1 |
| expanded_global | train | 4 | PD1441 | PD | 5.597 | 4.733 | -172.4 | 426.2 |
| expanded_channel | train | 31 | PD1471 | PD | 5.453 | 7.177 | -196.4 | 200.1 |
| expanded_global | train | 92 | Control1051 | HC | 5.233 | 5.224 | -170 | 199.8 |
| expanded_global | train | 23 | PD1421 | PD | 4.695 | 1.542 | -291.4 | 383.1 |
| expanded_global | train | 0 | PD1831 | PD | 4.479 | 9.873 | -46.25 | 62.05 |
| expanded_global | train | 35 | PD1051 | PD | 4.433 | 2.26 | -318.6 | 419.5 |
| original_global | train | 38 | train_038 | HC | 4.426 | 2.765 | -212.6 | 127 |
| expanded_global | test | 55 | 893_1_PD_REST | HC | 4.399 | 2.703 | -401.5 | 348.3 |
| expanded_channel | train | 4 | PD1441 | PD | 4.289 | 3.15 | -134.8 | 333.5 |
| expanded_global | test | 43 | 909_1_PD_REST | HC | 4.266 | 6.34 | -112.3 | 163.6 |

## Top Subject-Channel Outliers by Standard Deviation

| dataset | split | subject_index | subject_id | label | channel_index_1based | channel | std | abs_q95 | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| original_global | train | 39 | train_039 | HC | 39 | ft9 | 1952 | 387.2 | -4.357e+04 | 1.65e+04 |
| original_channel | train | 39 | train_039 | HC | 39 | ft9 | 1216 | 241.3 | -2.715e+04 | 1.028e+04 |
| expanded_global | train | 5 | PD1391 | PD | 29 | FC3 | 1077 | 300.7 | -1.451e+04 | 1.109e+04 |
| expanded_channel | train | 5 | PD1391 | PD | 29 | FC3 | 930.9 | 260.1 | -1.255e+04 | 9587 |
| expanded_global | train | 5 | PD1391 | PD | 31 | FC5 | 837.3 | 205.7 | -1.24e+04 | 7927 |
| expanded_channel | train | 5 | PD1391 | PD | 31 | FC5 | 598.5 | 147 | -8867 | 5666 |
| original_global | train | 18 | train_018 | PD | 36 | ft10 | 584 | 229.5 | -1263 | 2.17e+04 |
| expanded_global | train | 5 | PD1391 | PD | 37 | Fp1 | 383.2 | 109.3 | -3860 | 4380 |
| original_channel | train | 18 | train_018 | PD | 36 | ft10 | 379.6 | 149.2 | -820.6 | 1.41e+04 |
| expanded_global | train | 5 | PD1391 | PD | 3 | AF7 | 356.3 | 101.7 | -3577 | 4074 |
| expanded_global | train | 5 | PD1391 | PD | 25 | F7 | 340.5 | 97.28 | -3410 | 3881 |
| expanded_global | train | 5 | PD1391 | PD | 35 | FT7 | 339.1 | 96.88 | -3395 | 3865 |
| expanded_global | train | 5 | PD1391 | PD | 23 | F5 | 325.9 | 93.11 | -3263 | 3713 |
| expanded_global | train | 5 | PD1391 | PD | 21 | F3 | 282.9 | 80.7 | -2823 | 3219 |
| expanded_global | train | 5 | PD1391 | PD | 19 | F1 | 273.9 | 78.06 | -2729 | 3112 |
| expanded_channel | train | 5 | PD1391 | PD | 35 | FT7 | 217 | 62 | -2173 | 2473 |
| expanded_channel | train | 5 | PD1391 | PD | 19 | F1 | 213.5 | 60.83 | -2127 | 2426 |
| expanded_channel | train | 5 | PD1391 | PD | 21 | F3 | 196 | 55.87 | -1956 | 2231 |
| expanded_channel | train | 5 | PD1391 | PD | 23 | F5 | 189.8 | 54.26 | -1900 | 2163 |
| expanded_channel | train | 5 | PD1391 | PD | 25 | F7 | 184.6 | 52.77 | -1849 | 2104 |
| expanded_channel | train | 5 | PD1391 | PD | 37 | Fp1 | 165 | 47.17 | -1662 | 1886 |
| expanded_channel | train | 5 | PD1391 | PD | 3 | AF7 | 157.1 | 44.92 | -1577 | 1796 |
| expanded_global | test | 45 | 907_1_PD_REST | HC | 54 | T7 | 81.91 | 3.875 | -262.1 | 1520 |
| original_global | train | 44 | train_044 | HC | 57 | t7 | 80.74 | 3.815 | -258.4 | 1498 |
| expanded_channel | test | 45 | 907_1_PD_REST | HC | 54 | T7 | 66.43 | 3.155 | -212.6 | 1232 |

## Interpretation Guardrails

- Large outliers should be reviewed as artifact/data-quality candidates, not automatically removed.
- Any exclusion, clipping, or artifact-rejection rule would change preprocessing logic and needs user approval before training.
- These diagnostics do not use disease classification performance or held-out test labels for model selection.
