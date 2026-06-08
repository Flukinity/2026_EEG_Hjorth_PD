# Formal Original All6 Grid Summary

## Scope

- Dataset/track: original/paper-like dataset.
- Feature condition: Hjorth features, 0.3-30 Hz preprocessing, 0-30 Hz bands.
- Model set: all6 (`LGBM`, `XGB`, `CatBoost`, `RF`, `SVM`, `LogReg`).
- Selection metric: subject-wise train-CV balanced accuracy.
- Candidate rule: `gate_additive`.
- Final held-out test: skipped for all rows.

## Completion Check

- Planned combinations: 3 windows x 2 channel rules x 2 band rules x 3 drop modes = 36 rows.
- Verified rows: 36.
- Summary CSV files: 12.
- Aggregated CSV: `reports/formal_orig_all6_grid_results.csv`.
- Eligible rows: 19.
- Ineligible rows: 17, recorded as `No candidates passed the configured gates`.
- `final_test_skipped=True` for all rows.

## Current Top Train-CV Candidates

| Rank | Config | Channel rule | Band rule | Drop mode | Channels | Bands | Selected bands | Ensemble | CV balanced accuracy | CV std |
|---:|---|---|---|---|---:|---:|---|---|---:|---:|
| 1 | `w60_s60` | `chcum60min10` | `bandk3` | `drop4` | 22 | 3 | `8-10Hz`, `2-4Hz`, `4-6Hz` | `CatBoost` | 0.8633 | 0.0371 |
| 2 | `w60_s60` | `chcum60min10` | `bandk4` | `drop4` | 22 | 4 | `8-10Hz`, `2-4Hz`, `4-6Hz`, `6-8Hz` | `RF`, `RF`, `RF`, `XGB` | 0.8433 | 0.0602 |
| 3 | `w40_s20` | `chcum60min10` | `bandk4` | `drop4` | 20 | 4 | `8-10Hz`, `2-4Hz`, `4-6Hz`, `6-8Hz` | `XGB`, `XGB`, `XGB`, `XGB`, `RF`, `RF` | 0.8400 | 0.0655 |
| 4 | `w60_s60` | `chcum80min10` | `bandk3` | `drop4` | 35 | 3 | `8-10Hz`, `2-4Hz`, `4-6Hz` | `CatBoost`, `RF`, `RF`, `RF`, `RF` | 0.8300 | 0.0915 |
| 5 | `w40_s20` | `chcum80min10` | `bandk3` | `drop4` | 34 | 3 | `8-10Hz`, `2-4Hz`, `4-6Hz` | `CatBoost`, `RF`, `RF`, `RF` | 0.8267 | 0.0712 |

## Interpretation Notes

- The primary train-CV winner is `w60_s60/chcum60min10/bandk3/drop4`.
- The top row is a single-model `CatBoost` ensemble under the no-cap all6 policy. This should be reported as a policy outcome, not manually balanced after selection.
- Original/paper-like data are smaller than the expanded track, so high CV balanced accuracy should be treated as provisional until stability checks and cross-track comparison are reviewed.
- Several high-scoring rows are `drop4`, consistent with the original GB3 track under the current formal policy.
- No held-out test result was used in this grid completion or ranking.

## Provisional Selection

Primary train-CV candidate for original all6, pending user freeze approval:

- `w60_s60/chcum60min10/bandk3/drop4`
- CV balanced accuracy: 0.8633
- CV std: 0.0371
- Ensemble: `CatBoost`

## Next Step

Compare all four formal train-CV tracks side by side and ask the user whether to freeze candidates before any held-out final test evaluation.
