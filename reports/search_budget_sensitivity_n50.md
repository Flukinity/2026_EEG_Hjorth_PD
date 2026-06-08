# Search-Budget Sensitivity Analysis: n_candidates=50

## Scope

This sensitivity analysis increased the randomized-search budget from `n_candidates=25` to `n_candidates=50` for the current provisional winner settings only. It was run to check whether all6 model-family imbalance could plausibly reflect unequal effective search coverage across model families.

The analysis did not use held-out final test data. It reused the same preprocessing, feature condition, subject-wise train-CV metric, candidate gates, ensemble rules, and upstream window/channel/band/drop candidates as the corresponding primary settings.

## Compared Settings

| Track | Analysis | Drop mode | Channels | Bands | Selected bands | Best candidate model | Ensemble | CV balanced accuracy | CV std |
|---|---|---|---:|---:|---|---|---|---:|---:|
| Expanded GB3 | primary n=25 | `recdrop5` | 18 | 3 | `6-8Hz`, `8-10Hz`, `2-4Hz` | `XGB` | `LGBM`, `XGB`, `CatBoost` | 0.8167 | 0.0861 |
| Expanded GB3 | sensitivity n=50 | `recdrop5` | 18 | 3 | `6-8Hz`, `8-10Hz`, `2-4Hz` | `LGBM` | `LGBM`, `XGB`, `CatBoost` | 0.8167 | 0.0924 |
| Expanded all6 | primary n=25 | `recdrop5` | 23 | 3 | `6-8Hz`, `8-10Hz`, `2-4Hz` | `RF` | `RF`, `LGBM`, `RF`, `RF`, `RF`, `XGB` | 0.8256 | 0.0920 |
| Expanded all6 | sensitivity n=50 | `recdrop5` | 23 | 3 | `6-8Hz`, `8-10Hz`, `2-4Hz` | `RF` | `RF`, `RF`, `RF`, `LGBM`, `RF`, `RF` | 0.8256 | 0.0920 |
| Original GB3 | primary n=25 | `drop4` | 15 | 4 | `8-10Hz`, `2-4Hz`, `4-6Hz`, `6-8Hz` | `CatBoost` | `LGBM`, `CatBoost`, `CatBoost` | 0.8767 | 0.0429 |
| Original GB3 | sensitivity n=50 | `drop4` | 15 | 4 | `8-10Hz`, `2-4Hz`, `4-6Hz`, `6-8Hz` | `CatBoost` | `LGBM`, `CatBoost`, `CatBoost` | 0.8767 | 0.0429 |
| Original all6 | primary n=25 | `drop4` | 22 | 3 | `8-10Hz`, `2-4Hz`, `4-6Hz` | `CatBoost` | `CatBoost` | 0.8633 | 0.0371 |
| Original all6 | sensitivity n=50 | `drop4` | 22 | 3 | `8-10Hz`, `2-4Hz`, `4-6Hz` | `CatBoost` | `CatBoost`, `CatBoost`, `CatBoost`, `CatBoost`, `LGBM`, `RF` | 0.8467 | 0.0591 |

## Interpretation

- Expanded GB3 kept the same upstream setting, drop mode, selected features, and ensemble composition after increasing `n_candidates` to 50.
- Expanded all6 kept the same upstream setting, drop mode, selected features, CV balanced accuracy, and RF-heavy composition under the larger search budget.
- Original GB3 was unchanged by the larger search budget.
- Original all6 did not improve under the larger search budget; the selected ensemble became CatBoost-heavy with one RF member and lower CV balanced accuracy.
- These results do not support the narrow hypothesis that the current winners change simply because the primary `n_candidates=25` budget was too small.
- The result still does not prove intrinsic RF superiority. It only shows that, under the same gates and the tested n=50 sensitivity budget, the expanded all6 RF-heavy pattern persisted while original all6 favored CatBoost-heavy composition.

## Caution

This was a targeted sensitivity analysis around the provisional winner settings, not a full 36-combination rerun at `n_candidates=50`. A full-grid extended search would be more exhaustive but would also increase the risk of over-optimizing the train-CV procedure unless it is explicitly pre-specified as a secondary analysis.
