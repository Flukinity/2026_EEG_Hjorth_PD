# Expanded GB3 Primary No-Drop Stability Check

## Scope

- Dataset: expanded Iowa-train / Jim-test payload.
- Primary metric: subject-wise train-CV balanced accuracy.
- Domain-shift handling: no channel drop.
- Held-out final test: skipped for every row.
- Seeds checked: 42 from the full no-drop grid plus 123 and 2026 from the near-tie stability run.
- Near-tie family checked: `w30_s15` and `w40_s20`, `chcum60min10`, `bandk3`/`bandk4`.

## Stability Summary

| config | n_bands_selected | selected_bands | n_seeds | mean_cv | seed_std | min_cv | max_cv | mean_fold_std |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w40_s20 | 3.0000 | 6-8Hz|8-10Hz|2-4Hz | 3 | 0.8022 | 0.0058 | 0.7956 | 0.8056 | 0.0843 |
| w30_s15 | 3.0000 | 6-8Hz|8-10Hz|2-4Hz | 3 | 0.7956 | 0.0000 | 0.7956 | 0.7956 | 0.0816 |
| w40_s20 | 4.0000 | 6-8Hz|8-10Hz|2-4Hz|4-6Hz | 3 | 0.7952 | 0.0100 | 0.7856 | 0.8056 | 0.0829 |
| w30_s15 | 4.0000 | 6-8Hz|8-10Hz|2-4Hz|4-6Hz | 3 | 0.7922 | 0.0058 | 0.7856 | 0.7956 | 0.0803 |

## Interpretation

- `w40_s20/chcum60min10/bandk3` had the highest mean CV balanced accuracy across seeds: 0.8022, with minimum seed result 0.7956.
- `w30_s15/chcum60min10/bandk3` was the most seed-invariant candidate: all three seeds produced 0.7956.
- `bandk4` did not dominate the corresponding `bandk3` setting under stability checking.
- The next bounded GBDT search-space sensitivity should keep all upstream factors fixed and use `w40_s20/chcum60min10/bandk3` as the primary candidate, while retaining `w30_s15/chcum60min10/bandk3` as a near-tie backup if needed.

## Files

- Row-level CSV: `reports/primary_nodrop_expanded_gb3_stability_results.csv`
- Summary CSV: `reports/primary_nodrop_expanded_gb3_stability_summary.csv`
