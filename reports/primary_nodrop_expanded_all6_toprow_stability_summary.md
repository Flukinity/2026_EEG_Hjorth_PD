# Expanded All6 Top-Row Seed Stability

## Scope

- Dataset: expanded Iowa-train / Jim-test payload.
- Candidate fixed from all6 no-drop grid: `w40_s20/chcum80min10/bandk4`.
- Primary metric: subject-wise train-CV balanced accuracy.
- Domain-shift handling: no channel drop.
- Held-out final test: skipped for every row.
- Seeds checked: 42, 123, 2026.

## Seed Results

| seed | ensemble_cv_acc | ensemble_cv_std | best_candidate_model | best_candidate_val_acc | best_candidate_gap | ensemble_models | final_test_skipped |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 42 | 0.8167 | 0.0905 | RF | 0.8167 | 0.0582 | RF|RF|RF | True |
| 123 | 0.7956 | 0.0833 | RF | 0.8167 | 0.0608 | RF|XGB|RF | True |
| 2026 | 0.8156 | 0.0859 | RF | 0.8156 | 0.0645 | RF|RF|RF|LGBM | True |

## Stability Summary

- Mean CV BA: 0.8093
- Seed SD: 0.0119
- Min/Max CV BA: 0.7956 / 0.8167
- Mean fold CV std: 0.0866

## Interpretation

- The seed42 top-row score of 0.8167 was mostly reproduced by seed2026 at 0.8156, but seed123 dropped to 0.7956.
- The fixed all6 top-row mean across seeds is 0.8093, above the expanded GB3 stable candidate mean of 0.8022, but with larger seed variability.
- The ensembles remain RF-heavy across seeds, so this should be reported as a model-pool outcome under the no-cap all6 policy rather than manually forced diversity after selection.
- No held-out final test was used.

## Files

- Row-level CSV: `reports/primary_nodrop_expanded_all6_toprow_stability_results.csv`
- Summary CSV: `reports/primary_nodrop_expanded_all6_toprow_stability_summary.csv`
