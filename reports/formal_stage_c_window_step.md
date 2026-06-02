# Formal Stage C Window/Step Checkpoint

Last updated: 2026-06-02

This checkpoint selects window/step candidates for `expanded_gb3` using the
primary 0.3-30 Hz no-drop feature DB and subject-wise train-CV. No held-out
Jim/UNM test performance was inspected or used.

## Input

- Track: `expanded_gb3`
- Raw payload:
  `data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl`
- Feature DB:
  `data/processed/unified_features_cut_bands_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz.pkl`
- Output CSV:
  `data/processed/step1_window_step_results_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_formal_balacc_nodrop_gb3.csv`
- Model set for screening: GB3 (`LGBM`, `XGB`, `CatBoost`)
- Primary metric: subject-level balanced accuracy.
- Scoring:
  - `Selection_Score = balanced CV score - 0.35 * max(gap, 0) - 0.02 * log1p(mean segments per subject) / 10`
  - `gap = train balanced accuracy - validation balanced accuracy`

## Top Window/Step Results

| Rank | Config | Window | Step | Overlap | Mean segments/subject | CV balanced acc | Train balanced acc | Gap | Selection score |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `w30_s15` | 30.0 | 15.0 | 0.50 | 9.64 | 0.800 | 1.000 | 0.200 | 0.725 |
| 2 | `w40_s10` | 40.0 | 10.0 | 0.75 | 13.17 | 0.798 | 1.000 | 0.202 | 0.722 |
| 3 | `w40_s20` | 40.0 | 20.0 | 0.50 | 6.90 | 0.783 | 1.000 | 0.217 | 0.703 |
| 4 | `w60_s60` | 60.0 | 60.0 | 0.00 | 2.40 | 0.779 | 1.000 | 0.221 | 0.699 |
| 5 | `w50_s37.5` | 50.0 | 37.5 | 0.25 | 3.53 | 0.776 | 1.000 | 0.224 | 0.694 |
| 6 | `w60_s15` | 60.0 | 15.0 | 0.75 | 7.64 | 0.777 | 1.000 | 0.223 | 0.694 |
| 7 | `w30_s7.5` | 30.0 | 7.5 | 0.75 | 18.71 | 0.776 | 1.000 | 0.224 | 0.692 |
| 8 | `w40_s30` | 40.0 | 30.0 | 0.25 | 4.63 | 0.772 | 1.000 | 0.228 | 0.689 |
| 9 | `w50_s12.5` | 50.0 | 12.5 | 0.75 | 9.76 | 0.771 | 1.000 | 0.229 | 0.686 |
| 10 | `w50_s25` | 50.0 | 25.0 | 0.50 | 5.14 | 0.767 | 1.000 | 0.233 | 0.682 |

## Interpretation

- `w30_s15` is the top selection-score candidate and has 50% overlap.
- `w40_s10` is a near-tie by score, but uses 75% overlap and produces more
  segments per subject. It is therefore more vulnerable to redundant-window
  effects and should not be the primary formal candidate unless downstream
  evidence strongly favors it inside train-CV.
- All top candidates show train balanced accuracy of 1.0 and gaps around
  0.20-0.23. This means Stage C should not be interpreted as proving a final
  model is well-regularized; it only selects plausible segmentation candidates
  before adversarial drop/channel/band/model tuning.
- Conservative alternatives with fewer correlated windows are useful for the
  constrained pipeline-level search.

## Stage C Candidate Freeze

Freeze the following window/step levels for the next formal stages:

1. `w30_s15`: primary score winner.
2. `w40_s20`: near-top, 50% overlap, fewer segments than `w30_s15`.
3. `w60_s60`: lower score but no overlap and very low segment density;
   included as a redundancy-control sensitivity candidate.

Do not include `w40_s10` or `w30_s7.5` in the initial formal candidate set
because both use 75% overlap and create more correlated segment evidence.

## Next Checkpoint

Stage D should compare recursive adversarial drop levels using the frozen
window/step candidates above, train-CV/domain-shift diagnostics only, and no
held-out test performance.
