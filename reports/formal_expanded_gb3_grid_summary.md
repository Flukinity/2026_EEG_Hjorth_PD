# Formal Expanded GB3 Grid Summary

## Scope

- Dataset/track: expanded Iowa-train / Jim-test payload.
- Feature condition: Hjorth features, 0.3-30 Hz preprocessing, 0-30 Hz bands.
- Model set: GB3 (`LGBM`, `XGB`, `CatBoost`).
- Selection metric: subject-wise train-CV balanced accuracy.
- Final held-out test: skipped for all rows.

## Completion Check

- Planned combinations: 3 windows x 2 channel rules x 2 band rules x 3 drop modes = 36 rows.
- Verified rows: 36.
- Summary CSV files: 13, because `w30_s15/chcum80min10/bandk4` was completed through one original summary plus a separate non-overwriting `*_missing_recdrop45.csv`.
- `final_test_skipped=True` for all rows.

## Current Top Train-CV Candidate

| Rank | Config | Channel rule | Band rule | Drop mode | Channels | Bands | Selected bands | Ensemble | CV balanced accuracy | CV std |
|---:|---|---|---|---|---:|---:|---|---|---:|---:|
| 1 | `w40_s20` | `chcum60min10` | `bandk3` | `recdrop5` | 18 | 3 | `6-8Hz`, `8-10Hz`, `2-4Hz` | `LGBM`, `XGB`, `CatBoost` | 0.8167 | 0.0861 |
| 2 | `w40_s20` | `chcum80min10` | `bandk3` | `recdrop5` | 29 | 3 | `6-8Hz`, `8-10Hz`, `2-4Hz` | `LGBM`, `XGB`, `CatBoost` | 0.8056 | 0.0848 |
| 3 | `w40_s20` | `chcum80min10` | `bandk4` | `recdrop4` | 30 | 4 | `6-8Hz`, `8-10Hz`, `2-4Hz`, `4-6Hz` | `LGBM`, `XGB`, `CatBoost` | 0.8056 | 0.0848 |
| 4 | `w30_s15` | `chcum80min10` | `bandk3` | `recdrop7` | 29 | 3 | `6-8Hz`, `8-10Hz`, `2-4Hz` | `LGBM`, `XGB`, `CatBoost` | 0.8056 | 0.0924 |

## Interpretation Notes

- The top candidate uses `w40_s20`, which avoids the very dense segmentation of smaller step settings while retaining stronger train-CV performance than `w60_s60`.
- `bandk3` is favored in the top rank; `bandk4` remains close in several tied/near-tied rows.
- `chcum60min10` produced the best single row, while `chcum80min10` produced close alternatives with more channels.
- No held-out test result was used in this grid completion or ranking.

## Next Decision

The user approved a sensitivity check before moving forward. The completed no-retraining multiplicative rescoring is documented in `reports/formal_expanded_gb3_sensitivity_check.md`.

Current interpretation:

- Primary pre-specified gate-additive winner remains `w40_s20/chcum60min10/bandk3/recdrop5`.
- Multiplicative sensitivity also favors the same broad upstream family, `w40_s20/chcum60min10`, but ranks `bandk4/recdrop7` first and the primary winner fourth.
- This should be reported as mild sensitivity of the exact band/drop choice, not as a reason to silently replace the pre-specified primary winner.
