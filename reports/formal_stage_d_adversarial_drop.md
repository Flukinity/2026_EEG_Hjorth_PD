# Formal Stage D Adversarial Drop Checkpoint

Last updated: 2026-06-02

This checkpoint records recursive adversarial channel-removal candidates for
the formal `expanded_gb3` rewind experiment. It uses saved domain-separation
diagnostics and train-CV planning only. No held-out disease-classification test
performance was inspected or used.

## Input

- Track: `expanded_gb3`
- Primary feature DB:
  `data/processed/unified_features_cut_bands_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz.pkl`
- Recursive drop file:
  `data/processed/adversarial_recursive_drop_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_recursive_7.csv`
- Target-AUC drop file:
  `data/processed/adversarial_drop_channels_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_recursive_auc065.pkl`
- Max-7 drop file:
  `data/processed/adversarial_drop_channels_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_recursive_7.pkl`
- Stage C window candidates: `w30_s15`, `w40_s20`, `w60_s60`.

## Recursive Drop Order

| Round | Channel index | Channel name | Mean site AUC before drop | Mean importance share | Top-10 presence |
| ---: | ---: | --- | ---: | ---: | ---: |
| 1 | 42 | P1 | 0.948 | 0.249 | 1.0 |
| 2 | 43 | P2 | 0.943 | 0.214 | 1.0 |
| 3 | 44 | P3 | 0.895 | 0.185 | 1.0 |
| 4 | 52 | POz | 0.798 | 0.144 | 1.0 |
| 5 | 46 | P5 | 0.694 | 0.071 | 1.0 |
| 6 | 45 | P4 | 0.638 | 0.046 | 1.0 |
| 7 | 36 | Fp1 | 0.628 | 0.034 | 0.7 |

Interpretation:

- The first four channels dominate site discrimination and are consistently
  high-rank site features.
- Drop 5 reaches the pre-recorded target mean site AUC criterion
  (`final_mean_auc` about 0.638 for the target-AUC run).
- Drop 7 further reduces site discrimination, but removes more signal-bearing
  channels and therefore carries greater biological-information-loss risk.

## Site AUC For Stage C Window Candidates

After recursive drop 7:

| Config | Site AUC |
| --- | ---: |
| `w30_s15` | 0.605 |
| `w40_s20` | 0.611 |
| `w60_s60` | 0.644 |

After target-AUC recursive drop 5:

| Config | Site AUC |
| --- | ---: |
| `w30_s15` | 0.609 |
| `w40_s20` | 0.670 |
| `w60_s60` | 0.638 |

## Preset Naming Issue Found

The historical `DROP_CHANNEL_PRESETS` names `drop4`, `drop6`, and `drop7` do
not match this formal recursive expanded-dataset channel order. To preserve old
results while avoiding accidental misuse, new formal preset names were added:

- `recdrop4`: P1, P2, P3, POz
- `recdrop5`: P1, P2, P3, POz, P5
- `recdrop6`: P1, P2, P3, POz, P5, P4
- `recdrop7`: P1, P2, P3, POz, P5, P4, Fp1

Formal runs should use `recdropN`, not the historical `dropN` presets.

## Stage D Candidate Freeze

Freeze the following adversarial drop levels for constrained pipeline-level
search:

1. `recdrop4`: conservative site-artifact removal with lower biological
   information-loss risk.
2. `recdrop5`: target-AUC level; mean site AUC falls below about 0.65.
3. `recdrop7`: stronger site-artifact removal sensitivity candidate.

`recdrop6` is not excluded from later sensitivity analysis, but the initial
formal search uses three levels to keep the pipeline search budget constrained.

## Next Checkpoint

Stage E should compare channel/band complexity under the frozen Stage C/D
candidate levels using train-CV only. The initial constrained search budget
should remain small enough to avoid uncontrolled parameter fishing.
