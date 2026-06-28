# Expanded All6 Top/Near-Tie Seed Stability

## Scope

- Dataset: expanded Iowa-train / Jim-test payload.
- Candidates fixed from all6 no-drop grid: `w40_s20/chcum80min10/bandk4` and near-tie `bandk3`.
- Primary metric: subject-wise train-CV balanced accuracy.
- Domain-shift handling: no channel drop.
- Held-out final test: skipped for every row.
- Seeds checked: 42, 123, 2026.

## Summary

| band_rule | n_bands_selected | selected_bands | n_seeds | mean_cv | seed_std | min_cv | max_cv | mean_fold_std |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bandk4 | 4.0000 | 6-8Hz|8-10Hz|4-6Hz|2-4Hz | 3 | 0.8093 | 0.0119 | 0.7956 | 0.8167 | 0.0866 |
| bandk3 | 3.0000 | 6-8Hz|8-10Hz|4-6Hz | 3 | 0.8089 | 0.0115 | 0.7956 | 0.8156 | 0.0900 |

## Seed-Level Rows

| band_rule | seed | ensemble_cv_acc | ensemble_cv_std | best_candidate_model | best_candidate_val_acc | best_candidate_gap | ensemble_models | final_test_skipped |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bandk3 | 42 | 0.8156 | 0.0933 | RF | 0.8256 | 0.0391 | RF|RF|RF|RF|XGB|RF | True |
| bandk3 | 123 | 0.7956 | 0.0833 | RF | 0.8267 | 0.0482 | RF|RF|RF|RF|RF|RF | True |
| bandk3 | 2026 | 0.8156 | 0.0933 | RF | 0.8156 | 0.0593 | RF|RF|RF|XGB|RF|RF | True |
| bandk4 | 42 | 0.8167 | 0.0905 | RF | 0.8167 | 0.0582 | RF|RF|RF | True |
| bandk4 | 123 | 0.7956 | 0.0833 | RF | 0.8167 | 0.0608 | RF|XGB|RF | True |
| bandk4 | 2026 | 0.8156 | 0.0859 | RF | 0.8156 | 0.0645 | RF|RF|RF|LGBM | True |

## Interpretation

- `bandk4` has the higher seed-mean CV balanced accuracy, while `bandk3` has a slightly lower mean and similar seed variability.
- The all6 advantage over expanded GB3 remains modest and RF-heavy, so this should be framed as model-pool sensitivity unless the user freezes all6 as primary after reviewing the stability tradeoff.
- No held-out final test was used.

## Files

- Row-level CSV: `reports/primary_nodrop_expanded_all6_top_neartie_stability_results.csv`
- Summary CSV: `reports/primary_nodrop_expanded_all6_top_neartie_stability_summary.csv`
