# Original GB3 Current vs Bounded-Mild Stability

## Scope

- Dataset: original/paper-like payload.
- Candidate fixed: `w40_s20/chcum60min10/bandk3`.
- Compared factor: GBDT hyperparameter profile, `current` vs `bounded_mild`.
- Primary metric: subject-wise train-CV balanced accuracy.
- Held-out final test: skipped for every row.

## Summary

| param_profile | config | n_bands_selected | selected_bands | n_seeds | mean_cv | seed_std | min_cv | max_cv | mean_fold_std |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bounded_mild | w40_s20 | 3 | 8-10Hz|6-8Hz|2-4Hz | 3 | 0.8678 | 0.0096 | 0.8567 | 0.8733 | 0.0454 |
| current | w40_s20 | 3 | 8-10Hz|6-8Hz|2-4Hz | 3 | 0.8567 | 0.0000 | 0.8567 | 0.8567 | 0.0429 |

## Interpretation

- `bounded_mild` improves the fixed original GB3 no-drop candidate across the checked seed summary.
- This differs from expanded GB3, where `bounded_mild` did not improve the stable candidate.
- No held-out final test was used.

## Files

- Row-level CSV: `reports/primary_nodrop_orig_gb3_current_vs_bounded_stability_results.csv`
- Summary CSV: `reports/primary_nodrop_orig_gb3_current_vs_bounded_stability_summary.csv`
