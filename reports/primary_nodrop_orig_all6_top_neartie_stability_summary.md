# Original All6 Primary No-Drop Top/Near-Tie Stability

## Scope

- Dataset: original/paper-like payload.
- Model set: LGBM, XGB, CatBoost, RF, SVM, Logistic Regression.
- Candidates: top row `w60_s60/chcum60min10/bandk4` and near-tie row `w60_s60/chcum80min10/bandk3` from original all6 no-drop grid.
- Primary metric: subject-wise train-CV balanced accuracy.
- Domain-shift handling: no channel drop.
- Held-out final test: skipped for every row.
- Seeds checked: 42, 123, 2026.

## Stability Summary

| config | n_channels_selected | n_bands_selected | selected_bands | n_seeds | mean_cv | seed_std | min_cv | max_cv | mean_fold_std | mean_rf_count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w60_s60 | 24 | 4 | 8-10Hz|2-4Hz|4-6Hz|6-8Hz | 3 | 0.8656 | 0.0096 | 0.8600 | 0.8767 | 0.0585 | 5.0000 |
| w60_s60 | 38 | 3 | 8-10Hz|2-4Hz|4-6Hz | 3 | 0.8500 | 0.0088 | 0.8433 | 0.8600 | 0.0677 | 0.0000 |

## Interpretation

- The top all6 row `w60_s60/chcum60min10/bandk4` remains strongest by seed-mean CV BA.
- The top all6 row is RF-heavy across seeds, so report it as a no-cap model-pool outcome rather than forced model diversity.
- No held-out final test was used.

## Files

- Row-level CSV: `reports/primary_nodrop_orig_all6_top_neartie_stability_results.csv`
- Summary CSV: `reports/primary_nodrop_orig_all6_top_neartie_stability_summary.csv`
