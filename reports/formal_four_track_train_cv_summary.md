# Formal Four-Track Train-CV Summary

## Scope

This summary compares the four planned report-track experiments after train-CV selection only.

- Expanded dataset, GB3.
- Expanded dataset, all6.
- Original/paper-like dataset, GB3.
- Original/paper-like dataset, all6.

All tracks use Hjorth features under the 0.3-30 Hz / 0-30 Hz condition, subject-wise train-CV balanced accuracy, and the `gate_additive` selection policy. Held-out final test evaluation was skipped in every grid row.

## Provisional Track Winners

| Track | Config | Channel rule | Band rule | Drop mode | Channels | Bands | Selected bands | Ensemble | CV balanced accuracy | CV std |
|---|---|---|---|---|---:|---:|---|---|---:|---:|
| Expanded GB3 | `w40_s20` | `chcum60min10` | `bandk3` | `recdrop5` | 18 | 3 | `6-8Hz`, `8-10Hz`, `2-4Hz` | `LGBM`, `XGB`, `CatBoost` | 0.8167 | 0.0861 |
| Expanded all6 | `w40_s20` | `chcum60min10` | `bandk3` | `recdrop5` | 23 | 3 | `6-8Hz`, `8-10Hz`, `2-4Hz` | `RF`, `LGBM`, `RF`, `RF`, `RF`, `XGB` | 0.8256 | 0.0920 |
| Original GB3 | `w60_s60` | `chcum60min10` | `bandk4` | `drop4` | 15 | 4 | `8-10Hz`, `2-4Hz`, `4-6Hz`, `6-8Hz` | `LGBM`, `CatBoost`, `CatBoost` | 0.8767 | 0.0429 |
| Original all6 | `w60_s60` | `chcum60min10` | `bandk3` | `drop4` | 22 | 3 | `8-10Hz`, `2-4Hz`, `4-6Hz` | `CatBoost` | 0.8633 | 0.0371 |

## Interpretation Notes

- The expanded tracks favor `w40_s20/chcum60min10/bandk3/recdrop5`.
- The original tracks favor `w60_s60/chcum60min10/drop4`, with GB3 choosing `bandk4` and all6 choosing `bandk3`.
- The original/paper-like dataset is smaller, so its higher train-CV scores should be treated cautiously until the freeze decision and any approved final held-out evaluation.
- The all6 tracks may produce RF-heavy or single-family ensembles under the no-cap policy. This is a selection-policy outcome and should not be manually rebalanced after the fact.
- No held-out final test result was used in the train-CV grids, candidate ranking, feature selection, threshold choice, or debugging.

## Freeze Decision Needed

Before any held-out final test evaluation, the user should approve whether these four provisional winners are frozen as the final candidates for their respective tracks.
