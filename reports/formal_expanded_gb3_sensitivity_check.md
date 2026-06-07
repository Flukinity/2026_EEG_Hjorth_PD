# Formal Expanded GB3 Sensitivity Check

## Scope

- Sensitivity type: no-retraining multiplicative rescoring of the completed 0.3-30 Hz formal candidate tables.
- Held-out final test: not used.
- Rows checked: 36 formal grid rows.
- Gates/constants: validation >= 0.76, gap <= 0.12, train >= 0.84, gap scale 0.30, CV-std scale 0.20.

## Result

- The multiplicative top row remains in the same broad upstream family as the primary winner: `w40_s20` and `chcum60min10`.
- Multiplicative scoring prefers `bandk4/recdrop7` because its top single candidate has a smaller gap/std tradeoff.
- The primary gate-additive winner `w40_s20/chcum60min10/bandk3/recdrop5` remains high under multiplicative rescoring, but is not the top multiplicative row.
- Primary winner multiplicative rank: 4.

## Top Multiplicative Rows

| Rank | Config | Drop | Channels | Bands | Selected bands | Mult model | Mult rank | Mult score | Mult val BA | Gap | Val std | Primary ensemble BA |
|---:|---|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | `w40_s20` | `recdrop7` | 20 | 4 | `6-8Hz|8-10Hz|4-6Hz|2-4Hz` | `XGB` | 18 | 0.4000 | 0.8056 | 0.0413 | 0.0848 | 0.7956 |
| 2 | `w40_s20` | `recdrop4` | 18 | 3 | `6-8Hz|8-10Hz|2-4Hz` | `XGB` | 15 | 0.3980 | 0.7844 | 0.0599 | 0.0732 | 0.7844 |
| 3 | `w40_s20` | `recdrop5` | 18 | 4 | `6-8Hz|8-10Hz|2-4Hz|4-6Hz` | `XGB` | 18 | 0.3976 | 0.8067 | 0.0453 | 0.0839 | 0.7967 |
| 4 | `w40_s20` | `recdrop5` | 18 | 3 | `6-8Hz|8-10Hz|2-4Hz` | `XGB` | 18 | 0.3942 | 0.7967 | 0.0603 | 0.0761 | 0.8167 |
| 5 | `w40_s20` | `recdrop4` | 18 | 4 | `6-8Hz|8-10Hz|2-4Hz|4-6Hz` | `XGB` | 18 | 0.3895 | 0.7844 | 0.0650 | 0.0732 | 0.7756 |
| 6 | `w40_s20` | `recdrop7` | 20 | 3 | `6-8Hz|8-10Hz|4-6Hz` | `XGB` | 15 | 0.3829 | 0.7956 | 0.0512 | 0.0839 | 0.7956 |
| 7 | `w30_s15` | `recdrop5` | 18 | 3 | `6-8Hz|8-10Hz|2-4Hz` | `XGB` | 18 | 0.3822 | 0.7656 | 0.0889 | 0.0581 | 0.7856 |
| 8 | `w30_s15` | `recdrop5` | 18 | 4 | `6-8Hz|8-10Hz|2-4Hz|4-6Hz` | `XGB` | 18 | 0.3822 | 0.7656 | 0.0889 | 0.0581 | 0.7956 |

## Interpretation

- This check supports `w40_s20/chcum60min10` as a robust upstream choice.
- The exact `bandk3/recdrop5` versus `bandk4/recdrop7` choice is mildly policy-sensitive.
- Because the primary pre-specified policy is gate-additive and the full ensemble CV winner is `bandk3/recdrop5`, this sensitivity result should be reported as a robustness check rather than used to silently replace the frozen candidate.

## Missing Files

- None.
