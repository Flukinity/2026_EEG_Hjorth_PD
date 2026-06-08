# Formal Original GB3 Grid Summary

## Scope

- Dataset/track: original/paper-like dataset.
- Feature condition: Hjorth features, 0.3-30 Hz preprocessing, 0-30 Hz bands.
- Model set: GB3 (`LGBM`, `XGB`, `CatBoost`).
- Selection metric: subject-wise train-CV balanced accuracy.
- Candidate rule: `gate_additive`.
- Final held-out test: skipped for all rows.

## Completion Check

- Planned combinations: 3 windows x 2 channel rules x 2 band rules x 3 drop modes = 36 rows.
- Verified rows: 36.
- Summary CSV files: 12.
- Aggregated CSV: `reports/formal_orig_gb3_grid_results.csv`.
- Eligible rows: 22.
- Ineligible rows: 14, recorded as `No candidates passed the configured gates`.
- `final_test_skipped=True` for all rows.

## Current Top Train-CV Candidates

| Rank | Config | Channel rule | Band rule | Drop mode | Channels | Bands | Selected bands | Ensemble | CV balanced accuracy | CV std |
|---:|---|---|---|---|---:|---:|---|---|---:|---:|
| 1 | `w60_s60` | `chcum60min10` | `bandk4` | `drop4` | 15 | 4 | `8-10Hz`, `2-4Hz`, `4-6Hz`, `6-8Hz` | `LGBM`, `CatBoost`, `CatBoost` | 0.8767 | 0.0429 |
| 2 | `w60_s60` | `chcum80min10` | `bandk3` | `drop4` | 28 | 3 | `8-10Hz`, `2-4Hz`, `4-6Hz` | `XGB`, `CatBoost`, `CatBoost` | 0.8633 | 0.0371 |
| 3 | `w40_s20` | `chcum60min10` | `bandk3` | `drop4` | 17 | 3 | `8-10Hz`, `6-8Hz`, `4-6Hz` | `LGBM`, `XGB`, `CatBoost` | 0.8267 | 0.0533 |
| 4 | `w40_s20` | `chcum60min10` | `bandk4` | `drop4` | 17 | 4 | `8-10Hz`, `6-8Hz`, `4-6Hz`, `2-4Hz` | `LGBM`, `XGB`, `XGB` | 0.8233 | 0.0533 |

## Interpretation Notes

- The primary train-CV winner is `w60_s60/chcum60min10/bandk4/drop4`.
- Original/paper-like data are smaller than the expanded track, so the high CV balanced accuracy should be treated as provisional until stability checks and cross-track comparison are reviewed.
- Several high-scoring candidate rows are `drop4`, suggesting heavier channel removal was not favored under the current formal GB3 policy for the original track.
- No held-out test result was used in this grid completion or ranking.

## Provisional Selection

Primary train-CV candidate for original GB3, pending user freeze approval:

- `w60_s60/chcum60min10/bandk4/drop4`
- CV balanced accuracy: 0.8767
- CV std: 0.0429
- Ensemble: `LGBM`, `CatBoost`, `CatBoost`

## Next Step

Run the same formal policy for `orig_all6`, then compare all four tracks before any held-out final test evaluation.
