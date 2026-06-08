# Formal Expanded All6 Grid Summary

## Scope

- Dataset/track: expanded Iowa-train / Jim-test payload.
- Feature condition: Hjorth features, 0.3-30 Hz preprocessing, 0-30 Hz bands.
- Model set: all6 (`LGBM`, `XGB`, `CatBoost`, `RF`, `SVM`, `LogReg`).
- Selection metric: subject-wise train-CV balanced accuracy.
- Candidate rule: `gate_additive`.
- Final held-out test: skipped for all rows.

## Completion Check

- Planned combinations: 3 windows x 2 channel rules x 2 band rules x 3 drop modes = 36 rows.
- Verified rows: 36.
- Summary CSV files: 12.
- Aggregated CSV: `reports/formal_expanded_all6_grid_results.csv`.
- Eligible rows: 23.
- Ineligible rows: 13, recorded as `No candidates passed the configured gates`.
- `final_test_skipped=True` for all rows.

## Current Top Train-CV Candidates

| Rank | Config | Channel rule | Band rule | Drop mode | Channels | Bands | Selected bands | Ensemble | CV balanced accuracy | CV std |
|---:|---|---|---|---|---:|---:|---|---|---:|---:|
| 1 | `w40_s20` | `chcum60min10` | `bandk3` | `recdrop5` | 23 | 3 | `6-8Hz`, `8-10Hz`, `2-4Hz` | `RF`, `LGBM`, `RF`, `RF`, `RF`, `XGB` | 0.8256 | 0.0920 |
| 2 | `w30_s15` | `chcum60min10` | `bandk3` | `recdrop4` | 24 | 3 | `6-8Hz`, `8-10Hz`, `2-4Hz` | `RF`, `RF`, `RF`, `RF`, `RF`, `CatBoost` | 0.8256 | 0.0984 |
| 3 | `w40_s20` | `chcum80min10` | `bandk4` | `recdrop7` | 34 | 4 | `6-8Hz`, `4-6Hz`, `8-10Hz`, `2-4Hz` | `RF`, `RF`, `RF`, `RF`, `RF`, `RF` | 0.8256 | 0.0984 |
| 4 | `w30_s15` | `chcum60min10` | `bandk3` | `recdrop7` | 23 | 3 | `6-8Hz`, `8-10Hz`, `4-6Hz` | `RF`, `RF`, `RF`, `LGBM`, `LGBM`, `RF` | 0.8156 | 0.0933 |

## Interpretation Notes

- Three rows tie at CV balanced accuracy 0.8256. The primary tie-breaker by lower CV std favors `w40_s20/chcum60min10/bandk3/recdrop5`.
- The all6 search frequently collapses toward RF-heavy ensembles. This is a model-family behavior to report, not a reason to force family balance after the fact.
- `w60_s60` produced many ineligible rows under the current gates, suggesting the current all6 gate/search policy does not support that window as strongly as `w30_s15` or `w40_s20`.
- No held-out test result was used in this grid completion or ranking.

## Provisional Selection

Primary train-CV candidate for expanded all6, pending user freeze approval:

- `w40_s20/chcum60min10/bandk3/recdrop5`
- CV balanced accuracy: 0.8256
- CV std: 0.0920
- Ensemble: `RF`, `LGBM`, `RF`, `RF`, `RF`, `XGB`

## Next Step

Run the same formal policy for `orig_gb3`, then `orig_all6`, before regenerating final report figures and running any held-out final tests.
