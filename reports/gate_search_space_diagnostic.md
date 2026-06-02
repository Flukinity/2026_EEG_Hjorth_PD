# Gate and Search-Space Diagnostic

Last updated: 2026-06-02

This diagnostic uses saved train-CV candidate tables only. Held-out institution
test performance was not inspected for this check.

## Question

The original/paper-like all6 track selected RF only for both checked seeds. This
could mean RF is genuinely preferred, but it can also indicate that the current
gate policy or model-family search spaces are filtering candidates too
aggressively.

## Current Gate Reference

- Original all6:
  - minimum validation accuracy: 0.76
  - maximum train-validation gap: 0.14
  - minimum train accuracy: 0.84
- Expanded all6:
  - minimum validation accuracy: 0.79
  - maximum train-validation gap: 0.12
  - minimum train accuracy: 0.84

## Observed Pattern

| Track | Seed | Candidates | Passed gates | Main observation |
| --- | ---: | ---: | ---: | --- |
| `orig_all6` | 42 | 150 | 1 | Only RF passed; CatBoost/RF mostly failed gap, SVM/XGB/LGBM often failed validation or train gate |
| `orig_all6` | 123 | 150 | 1 | Only RF passed; same pattern as seed 42 |
| `expanded_all6` | 42 | 150 | 17 | RF/XGB/CatBoost/LGBM pool survives; LogReg and SVM remain weak under current gates |
| `expanded_all6` | 123 | 150 | 10 | Pool survives but is still RF/XGB/CatBoost/LGBM dominant |
| `orig_gb3` | 42 | 75 | 4 | Mostly CatBoost/XGB; many candidates fail gap |
| `expanded_gb3` | 42 | 75 | 12 | Candidate pool remains viable; XGB/LGBM often fail train gate under this setting |

## Interpretation

The original all6 RF-only result should not be interpreted as strong evidence
that RF is biologically or statistically superior. It is better treated as a
diagnostic showing that the current gates are too restrictive for the smaller
original dataset, especially when all six model families are included. This is
reinforced by the fact that expanded all6 uses stricter validation/gap gates
than original all6 but still keeps 10-17 passing candidates across four model
families.

The expanded all6 track does not collapse to one model, so the issue is not
purely a global bug in the selection code. However, the family-level failure
pattern suggests that search-space tuning should still be reviewed:

- CatBoost/RF and some LGBM/XGB candidates often fail the gap gate.
- SVM and LogReg tend to fail validation accuracy, and SVM can also fail the
  train-accuracy gate.
- LogReg appears poorly matched to the current high-dimensional Hjorth feature
  representation under the saved search range.

## Recommended Next Controlled Checks

Use train-CV only and keep upstream choices fixed during these diagnostics.

1. Gate sensitivity for original all6:
   - `max_gap`: 0.14, 0.16, 0.18
   - keep `min_val=0.76` initially
   - keep `min_train=0.84` initially
   - stop if at least 5-10 candidates pass without a large drop in validation
     quality
2. Train-gate sensitivity for SVM/XGB/LGBM:
   - compare `min_train=0.84` vs `0.82`
   - treat lower train gates as sensitivity only unless they improve stability
3. Search-space check by model family:
   - inspect whether CatBoost/RF are systematically too overfit under current
     ranges
   - inspect whether SVM/LogReg are systematically underfit or low-validation
     under current ranges
   - do not change multiple model-family ranges in one run
4. Ensemble-pool health criterion:
   - if fewer than 3 candidates pass gates, mark the track as "not freeze-ready"
     instead of accepting a one-model ensemble by default

## Saved-Output Gate Sensitivity

Using saved candidate tables only:

| Track | Gate | Seed 42 passed | Seed 123 passed | Surviving families |
| --- | --- | ---: | ---: | --- |
| `orig_all6` | val >= 0.76, gap <= 0.14, train >= 0.84 | 1 | 1 | RF |
| `orig_all6` | val >= 0.76, gap <= 0.16, train >= 0.84 | 4 | 5 | RF, CatBoost in seed 123 |
| `orig_all6` | val >= 0.76, gap <= 0.18, train >= 0.84 | 9 | 13 | CatBoost, RF |
| `orig_all6` | val >= 0.76, gap <= 0.20, train >= 0.84 | 24 | 22 | CatBoost, RF |
| `expanded_all6` | val >= 0.79, gap <= 0.12, train >= 0.84 | 17 | 10 | CatBoost, LGBM, RF, XGB |
| `expanded_all6` | val >= 0.79, gap <= 0.14, train >= 0.84 | 22 | 15 | CatBoost, LGBM, RF, XGB |

This supports a first pass focused on original-track gate sensitivity, not a
global relaxation of the expanded all6 gate.

## Original All6 Gate Rerun Results

The original all6 track was rerun with upstream choices fixed:

- raw payload: `data/processed/paper_raw_standardized_data_0p3_30.pkl`
- feature DB: `data/processed/unified_features_cut_bands_0p3_30hz_0_30hz.pkl`
- drop: `drop7`
- config: `w60_s30`
- channel rule: cumulative 0.80, selecting 34 channels
- band rule: manual top 3, selecting `8-10Hz`, `2-4Hz`, `6-8Hz`
- model set: all6
- parameter profile: `all6_regularized`
- final held-out test: skipped

| Gate | Seed | Ensemble models | Ensemble CV | CV std | Comment |
| --- | ---: | --- | ---: | ---: | --- |
| gap <= 0.14 | 42 | `RF` | 0.7764 | 0.0519 | Strict gate collapsed to one RF |
| gap <= 0.14 | 123 | `RF` | 0.7782 | 0.0713 | Strict gate collapsed to one RF |
| gap <= 0.16 | 42 | `RF|RF|RF|RF` | 0.7945 | 0.0744 | CV improves but RF-only |
| gap <= 0.16 | 123 | `RF|RF|RF|RF|CatBoost` | 0.7764 | 0.0775 | CatBoost enters, but CV does not improve |
| gap <= 0.18 | 42 | `RF|RF|RF|RF|CatBoost|RF` | 0.7945 | 0.0744 | Stable RF-dominant pool |
| gap <= 0.18 | 123 | `RF|RF|RF|RF|CatBoost|RF` | 0.7945 | 0.0744 | Stable RF-dominant pool |

Interpretation:

- Relaxing the gap gate from 0.14 to 0.18 resolves the one-model collapse and
  stabilizes the seed 42/123 ensemble CV result at 0.7945.
- The pool remains RF-dominant; CatBoost enters as one member, but LGBM, XGB,
  SVM, and LogReg still do not contribute.
- This supports `gap <= 0.18` as a more appropriate original-all6 gate
  sensitivity candidate, but it does not remove the need to inspect model-family
  search spaces, especially for SVM/LogReg and the gradient boosting families.
- Because no held-out final test was run, this remains a train-CV-only
  diagnostic.

## Caution

Changing the gates and changing the search space are different experimental
factors. The first pass should adjust gates while keeping search spaces fixed.
Only if the failure pattern remains should model-family search spaces be tuned.
