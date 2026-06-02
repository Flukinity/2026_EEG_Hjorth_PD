# Four-Track Train-CV Freeze Summary

Last updated: 2026-06-02

This summary records the current train-CV-only freeze candidates for the four
main experiment tracks. Held-out institution test results were intentionally
skipped for these reruns and must not be used to revise these settings.

## Shared Selection Policy

- Candidate selection rule: `gate_additive`
- Sensitivity policy: `multiplicative` remains available as a secondary check
- Validation unit: subject-level CV
- Held-out test use: skipped during freeze/tuning
- Threshold source: CV-suggested threshold, then fixed before held-out testing
- Guardrail: upstream choices may differ by track, but the selection policy is
  shared across tracks

## Track Summary

| Track | Dataset | Model set | Drop | Config | Channels | Bands | Threshold | Seed 42 CV | Seed 123 CV | Status |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `expanded_gb3` | Expanded Iowa/UI train, Jim/UNM held-out | LGBM, XGB, CatBoost | recursive `drop6` | `w60_s45` | 10 | 3 | 1 | 0.7958 | 0.7958 | Stable provisional freeze |
| `expanded_all6` | Expanded Iowa/UI train, Jim/UNM held-out | GB3 + RF, SVM, LogReg | recursive `drop6` | `w40_s10` | 23 | 4 | 3 | 0.8163 | 0.8063 | Stable provisional freeze |
| `orig_gb3` | Original/paper-like split | LGBM, XGB, CatBoost | `drop7` | `w60_s15` | 31 | 3 | 1 | 0.7600 | 0.7764 | Provisional, but seed 123 collapsed to one model |
| `orig_all6` | Original/paper-like split | GB3 + RF, SVM, LogReg | `drop7` | `w60_s30` | 34 | 3 | 1 | 0.7764 | 0.7782 | Provisional, but strict gates collapsed ensemble to RF |

## Detailed Records

### `expanded_gb3`

- Seed 42 summary:
  `data/processed/drop_compare_summary_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_recdrop6_top10_k3_threshold1_trainonly.csv`
- Seed 123 summary:
  `data/processed/drop_compare_summary_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_recdrop6_top10_k3_seed123_threshold1_trainonly.csv`
- Selected bands: `6-8Hz`, `8-10Hz`, `2-4Hz`
- Seed 42 ensemble: `LGBM|XGB|CatBoost`
- Seed 123 ensemble: `LGBM|XGB|CatBoost`
- Interpretation: stable across checked seeds; compact GB3 ensemble remains
  appropriate for reportable comparison after final held-out testing.

### `expanded_all6`

- Seed 42 summary:
  `data/processed/drop_compare_summary_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_recdrop6_all6_policy_threshold3_trainonly.csv`
- Seed 123 summary:
  `data/processed/drop_compare_summary_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_recdrop6_all6_policy_seed123_trainonly.csv`
- Selected bands: `6-8Hz`, `8-10Hz`, `2-4Hz`, `4-6Hz`
- Seed 42 ensemble: `RF|RF|XGB|CatBoost|RF|XGB`
- Seed 123 ensemble: `RF|CatBoost|RF|XGB|LGBM|CatBoost`
- Interpretation: all6 improves train-CV over expanded GB3 and remains stable
  across the two checked seeds, but the unconstrained pool is RF/XGB/CatBoost
  dominant rather than evenly distributed across all six model families.

### `orig_gb3`

- Seed 42 summary:
  `data/processed/drop_compare_summary_0p3_30hz_0_30hz_orig_gb3_policy_seed42_threshold1_trainonly.csv`
- Seed 123 summary:
  `data/processed/drop_compare_summary_0p3_30hz_0_30hz_orig_gb3_policy_seed123_threshold1_trainonly.csv`
- Selected bands: `8-10Hz`, `6-8Hz`, `2-4Hz`
- Seed 42 ensemble: `XGB|CatBoost|XGB`
- Seed 123 ensemble: `CatBoost`
- Interpretation: train-CV accuracy is similar across seeds, but strict gates
  leave only one seed-123 candidate in the ensemble pool. This is conservative,
  but the report should avoid overstating this as a stable multi-model ensemble.

### `orig_all6`

- Seed 42 summary:
  `data/processed/drop_compare_summary_0p3_30hz_0_30hz_orig_all6_policy_seed42_trainonly.csv`
- Seed 123 summary:
  `data/processed/drop_compare_summary_0p3_30hz_0_30hz_orig_all6_policy_seed123_threshold1_trainonly.csv`
- Selected bands: `8-10Hz`, `2-4Hz`, `6-8Hz`
- Seed 42 ensemble: `RF`
- Seed 123 ensemble: `RF`
- Interpretation: the all6 original track collapses to RF under the current
  strict gates. This may be a valid conservative model-selection outcome, but
  it weakens the usefulness of an "all6 ensemble" comparison unless gates are
  relaxed or a minimum ensemble-pool rule is explicitly approved.

## Immediate Recommendations

1. Treat `expanded_gb3` and `expanded_all6` as the strongest provisional freezes.
2. Decide whether original-track ensemble collapse is acceptable as a
   conservative outcome or whether to run a pre-approved gate-relaxation pass.
3. Only after this decision, regenerate Figures 1-10 and the Word report from
   the frozen train-CV candidates, then run held-out final tests once if needed.

## Risks

- Original-track strict gates can collapse the ensemble pool to a single model.
- Only two seeds were checked for the current freeze summaries.
- CV thresholds are fixed from train-CV but still need clear report wording.
- Held-out final tests remain skipped in these freeze reruns, by design.
