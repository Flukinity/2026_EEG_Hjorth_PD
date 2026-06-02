# Formal Stage E/E2 Feature Complexity And Pipeline Search Plan

Last updated: 2026-06-02

This plan freezes the initial constrained search grid for `expanded_gb3` before
running expensive model-selection jobs. It follows the approved rule that final
pipeline selection must occur inside train-CV only and that held-out Jim/UNM
test performance must not be inspected.

## Fixed Inputs

- Track: `expanded_gb3`
- Primary metric: subject-level balanced accuracy.
- Primary frequency artifact: 0.3-30 Hz / 0-30 Hz.
- Model set: GB3 (`LGBM`, `XGB`, `CatBoost`).
- Held-out test: not used.

## Frozen Upstream Candidate Axes

Window/step candidates from Stage C:

1. `w30_s15`: primary Stage C score winner.
2. `w40_s20`: lower segment density, 50% overlap.
3. `w60_s60`: no-overlap redundancy-control candidate.

Adversarial drop candidates from Stage D:

1. `recdrop4`: conservative site-artifact removal.
2. `recdrop5`: target-AUC site harmonization level.
3. `recdrop7`: stronger site-artifact removal sensitivity candidate.

## Feature Complexity Axes

Channel rules:

1. `chcum60_min10`: cumulative channel-importance threshold 0.60 with minimum
   10 channels. This protects against extremely small elbow solutions while
   allowing lower-dimensional models.
2. `chcum80_min10`: cumulative threshold 0.80 with minimum 10 channels. This is
   the broader signal-preservation candidate.

Band rules:

1. `band_k3`: top 3 bands after band-importance ranking. This matches the
   earlier minimum-band policy and avoids overly broad band inclusion.
2. `band_k4`: top 4 bands as a slightly broader sensitivity candidate.

## Initial Search Size

| Axis | Levels |
| --- | ---: |
| Window/step | 3 |
| Adversarial drop | 3 |
| Channel rule | 2 |
| Band rule | 2 |
| Model-set/search profile | 1 |

Total initial combinations: 3 * 3 * 2 * 2 = 36.

This matches the approved initial-pass cap. Do not add levels after inspecting
held-out test performance.

## Scoring Policy

Primary candidate ranking:

- subject-level balanced accuracy;
- `gate_additive` downstream candidate selection;
- multiplicative score as sensitivity check after the primary pool is built;
- report subject-level accuracy, PD sensitivity, HC specificity, F1, CV
  variability, and train-validation gap.

## Execution Notes

- Use formal `recdropN` presets, not historical `dropN` presets.
- Use `--primary-metric balanced_accuracy`.
- Use `--skip-final-test` during all search runs.
- Keep output tags explicit and non-overwriting.
- If a run exposes a code/preset/layout bug, stop and document it rather than
  patching downstream settings around the issue.

## Prepared Drop-Specific Feature Artifacts

The following no-training artifacts were prepared so formal runs can reuse the
same dropped-channel feature DBs instead of rebuilding them repeatedly:

| Drop mode | Feature DB | Channels | Features per segment |
| --- | --- | ---: | ---: |
| `recdrop4` | `data/processed/unified_features_cut_bands_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_formal_recdrop4.pkl` | 55 | 2,475 |
| `recdrop5` | `data/processed/unified_features_cut_bands_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_formal_recdrop5.pkl` | 54 | 2,430 |
| `recdrop7` | `data/processed/unified_features_cut_bands_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_formal_recdrop7.pkl` | 52 | 2,340 |

## Next Step

Run the 36-combination train-CV-only search or, if compute is constrained,
execute it in batches by drop level:

1. `recdrop4`
2. `recdrop5`
3. `recdrop7`

Do not run the held-out final test until the pipeline is frozen.
