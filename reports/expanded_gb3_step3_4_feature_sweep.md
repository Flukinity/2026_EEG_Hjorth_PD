# Expanded GB3 Step 3-4 Feature Sweep

This report compares recdrop5 and recdrop6 channel/band settings in pipeline
order after the Step 0-2 audit. It uses train-CV only and does not use held-out
test results.

## Script Change Before Running

`scripts/feature_subset_sweep.py` was updated to:

- support `--model-set gb3` so the diagnostic can match the GB3 track;
- support `--expected-band-count 15` so accidental band-cut feature DBs fail
  fast;
- suppress repeated sklearn feature-name warnings during the sweep.

The checked recdrop5/recdrop6 feature DBs both contained 15 bands, so the sweep
was valid for 0-30 Hz band-subset comparison.

## Inputs

Common settings:

- Raw payload: `data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl`
- Config: `w60_s45`
- Model set: GB3 only: LGBM, XGB, CatBoost
- Channel grid: 3, 10, 12, 15, 20, 25, 29
- Band grid: 3, 4, 5
- Expected band count: 15
- Validation: subject-wise train-CV

Outputs:

- `reports/expanded_gb3_recdrop5_feature_subset_sweep.csv`
- `reports/expanded_gb3_recdrop5_feature_subset_sweep_summary.csv`
- `reports/expanded_gb3_recdrop6_feature_subset_sweep.csv`
- `reports/expanded_gb3_recdrop6_feature_subset_sweep_summary.csv`

## Top Train-CV Results

### recdrop5

| Channels | Bands | Features | Mean train | Mean val | Mean gap | Mean selection |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 4 | 36 | 0.8333 | 0.8096 | 0.0237 | 0.7970 |
| 3 | 5 | 45 | 0.8351 | 0.8026 | 0.0324 | 0.7854 |
| 3 | 3 | 27 | 0.8350 | 0.7993 | 0.0357 | 0.7808 |
| 10 | 4 | 120 | 0.8376 | 0.7726 | 0.0650 | 0.7374 |

### recdrop6

| Channels | Bands | Features | Mean train | Mean val | Mean gap | Mean selection |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 5 | 45 | 0.8299 | 0.7996 | 0.0303 | 0.7835 |
| 3 | 4 | 36 | 0.8308 | 0.7963 | 0.0345 | 0.7782 |
| 3 | 3 | 27 | 0.8334 | 0.7961 | 0.0372 | 0.7769 |
| 10 | 3 | 90 | 0.8444 | 0.7893 | 0.0551 | 0.7597 |

## Interpretation

- The purely score-driven winner is `recdrop5`, 3 channels, 4 bands.
- The best recdrop6 score is close but slightly lower: 3 channels, 5 bands.
- Both best settings use only 3 channels, which is an extreme channel count and
  carries high biological-information-loss risk.
- If an explicit minimum practical channel count is required, the best
  less-aggressive candidate in this grid is `recdrop6`, 10 channels, 3 bands.
- This means channel count should not be frozen from this diagnostic alone.

## Balanced Rescoring Update

The initial sweep score was too favorable to low-gap, very-small-feature
candidates. A less gap-harsh sensitivity score was therefore applied to the
saved sweep summaries without rerunning training:

- gate first:
  - mean validation accuracy >= 0.76;
  - mean gap <= 0.12;
  - mean train accuracy threshold varied across 0.83, 0.84, 0.85;
- then rank with `Mean_Val_Acc - 0.30 * Mean_Gap`;
- feature count is treated as a tie-breaker, not a direct penalty.

Output:

- `reports/expanded_gb3_feature_sweep_train_gate_sensitivity.csv`
- `reports/expanded_gb3_feature_sweep_rescored_balanced.csv`

Sensitivity:

| Minimum train gate | Effect |
| ---: | --- |
| 0.83 | 3-channel candidates still pass and remain top-ranked. |
| 0.84 | 3-channel candidates are excluded; best candidate becomes recdrop6, 10 channels, 3 bands. |
| 0.85 | Only more restrictive recdrop6 mid/large-channel candidates pass; this may be too strict. |

Current interpretation:

- `min_train=0.84` is the most useful next-pass gate because it removes the
  likely underfit/over-compact 3-channel candidates without forcing only large
  channel sets.
- Under this gate, the top practical candidate is `recdrop6`, 10 channels, 3
  bands, with mean train 0.8444, mean validation 0.7893, and mean gap 0.0551.
- Keep the 3-channel recdrop5 candidate as an aggressive compact sensitivity
  comparison, not as the main freeze candidate.

## Recommended Next Comparison

Run the next candidate-level GB3 tuning pass on a small shortlist rather than a
broad grid:

1. Aggressive score winner:
   - recdrop5, `w60_s45`, 3 channels, 4 bands.
2. Train-gated practical candidate:
   - recdrop6, `w60_s45`, 10 channels, 3 bands.
3. Aggressive sensitivity candidate:
   - recdrop6, `w60_s45`, 3 channels, 5 bands.
4. Prior baseline comparator:
   - recdrop6, `w60_s45`, chcum60, 4 bands.

Use `gate_additive` as the primary candidate-selection rule and
`multiplicative` as sensitivity. Do not use held-out test performance to choose
between these candidates.

## Train-Only Practical Candidate Pass

The train-gated practical candidate was rerun without held-out final testing:

- dataset: expanded Iowa-train / Jim-test payload, microvolt-aligned;
- model set: GB3 (`LGBM`, `XGB`, `CatBoost`);
- adversarial channel removal: recursive `drop6`;
- window/step: `w60_s45`;
- channel rule: top 10 ranked channels;
- band rule: manual top 3 bands;
- candidate policy: `gate_additive`, validation >= 0.76, gap <= 0.12,
  train >= 0.84, gap penalty weight 0.30;
- ensemble size: 3;
- held-out final test: skipped.

Result:

| Setting | Value |
| --- | ---: |
| Selected channels | 10 |
| Selected bands | 3 |
| Best candidate validation accuracy | 0.8163 |
| Best candidate gap | 0.0995 |
| Ensemble CV accuracy | 0.7958 |
| Ensemble CV std | 0.1097 |

Selected bands:

- `6-8Hz`
- `8-10Hz`
- `2-4Hz`

Ensemble candidates after enforcing gate-passed-only selection:

| Model | Rank | Selection score | Train acc | Val acc | Gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| LGBM | 19 | 0.7468 | 0.8724 | 0.7758 | 0.0967 |
| XGB | 3 | 0.7674 | 0.8471 | 0.7858 | 0.0613 |
| CatBoost | 23 | 0.7865 | 0.9158 | 0.8163 | 0.0995 |

Interpretation:

- This candidate is no longer the highest validation-only setting, but it is a
  more biologically conservative and gate-compliant option than the 3-channel
  winners.
- The ensemble candidate selector now excludes failed-gate rows when
  `Candidate_Passed_Gates` is available, so family diversity cannot pull in a
  candidate that violates the approved gate policy.
- This remains a train-CV result only; do not treat it as a final model claim
  until the tuning policy and all four experiment tracks are frozen.
