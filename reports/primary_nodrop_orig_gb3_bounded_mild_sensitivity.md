# Original GB3 Primary No-Drop Bounded Mild Sensitivity

## Scope

- Dataset: original/paper-like payload.
- Candidate fixed from seed stability: `w40_s20/chcum60min10/bandk3`.
- Factor changed: GBDT hyperparameter profile only, from `current` to `bounded_mild`.
- Primary metric: subject-wise train-CV balanced accuracy.
- Held-out final test: skipped.

## Result

| comparison | param_profile | ensemble_cv_acc | ensemble_cv_std | best_candidate_model | best_candidate_val_acc | best_candidate_gap |
| --- | --- | --- | --- | --- | --- | --- |
| current_seed42 | current | 0.8567 | 0.0429 | XGB | 0.8567 | 0.0505 |
| bounded_mild_seed42 | bounded_mild | 0.8733 | 0.0467 | XGB | 0.8733 | 0.0710 |

## Interpretation

- `bounded_mild` did not improve the stable original GB3 no-drop candidate under seed 42.
- The current profile remains preferred for original GB3 unless a later pre-specified sensitivity contradicts it.
- No held-out final test was used.

## Files

- CSV: `reports/primary_nodrop_orig_gb3_bounded_mild_sensitivity.csv`
