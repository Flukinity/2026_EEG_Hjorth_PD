# Expanded GB3 Primary No-Drop Bounded Mild Sensitivity

## Scope

- Dataset: expanded Iowa-train / Jim-test payload.
- Candidate fixed from stability check: `w40_s20/chcum60min10/bandk3`.
- Factor changed: GBDT hyperparameter profile only, from `current` to `bounded_mild`.
- Primary metric: subject-wise train-CV balanced accuracy.
- Held-out final test: skipped.

## Result

| comparison | param_profile | ensemble_cv_acc | ensemble_cv_std | best_candidate_model | best_candidate_val_acc | best_candidate_gap |
| --- | --- | --- | --- | --- | --- | --- |
| current_seed42 | current | 0.7956 | 0.0839 | XGB | 0.7944 | 0.0575 |
| bounded_mild_seed42 | bounded_mild | 0.7856 | 0.0797 | CatBoost | 0.8056 | 0.0872 |

## Interpretation

- `bounded_mild` did not improve the fixed expanded GB3 no-drop candidate under seed 42.
- The current profile remains the preferred GB3 profile for this candidate unless later pre-specified sensitivity checks contradict it.

## Files

- CSV: `reports/primary_nodrop_expanded_gb3_bounded_mild_sensitivity.csv`
