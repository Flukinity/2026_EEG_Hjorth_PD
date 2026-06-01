# Tuning Track Shortlist

This shortlist is based only on saved train-CV candidate tables inventoried by
`scripts/summarize_tuning_inventory.py`. It is not a final model-selection
decision and does not use held-out test results.

## Shared Interpretation Rule

- Prefer candidates that are stable across `additive_current`,
  `gate_additive`, and `multiplicative` rescoring.
- If rankings disagree, treat the track as needing protocol review or another
  controlled sweep.
- Do not use final held-out test performance to break ties.

## Track Status

| Track | Saved files | Current read | Suggested next action |
| --- | ---: | --- | --- |
| `expanded_gb3` | 30 | Relatively stable. Several drop6/recdrop6/chcum60/k4 variants select the same LGBM candidate with validation around 0.806 and near-zero gap. | Good first candidate for freeze after selection-rule confirmation and seed-stability summary. |
| `expanded_all6` | 6 | Several stable candidates. all6-auto favors CatBoost, while fixed-GB3-style files favor the same low-gap LGBM candidate as `expanded_gb3`. | Review whether all6 should be free to choose CatBoost/RF or intentionally tied to the GB3 feature setup. Then run one focused all6 comparison if needed. |
| `orig_gb3` | 21 | Mixed. Stable drop7/w40_s20 candidates have lower validation; drop4/manualk candidates show higher validation but more scorer disagreement. | Re-score and review feature/drop choices before retraining. Avoid using the paper-comparison test result to decide. |
| `orig_all6` | 7 | Most rule-sensitive. Additive often favors higher-validation SVM/CatBoost candidates with larger gaps; gate/multiplicative shifts toward lower-gap LGBM/CatBoost. | Highest priority if all four tracks must be finalized. Needs fixed selection rule before any new tuning. |

## Immediate Recommendation

1. Freeze the candidate-selection policy before launching new tuning.
2. Use `expanded_gb3` as the calibration case because saved evidence is most
   stable.
3. Then run a focused `expanded_all6` comparison with all6-specific tuning
   rather than forcing GB3 assumptions.
4. Return to `orig_gb3` and `orig_all6` after the policy is fixed, so paper-data
   comparisons use the same protocol.

## Open Protocol Choice

The main unresolved choice is whether to freeze:

- `gate_additive` as the primary rule with explicit validation/gap/train gates;
- `multiplicative` as the primary rule;
- or `gate_additive` primary plus `multiplicative` sensitivity check.

Current saved-output behavior suggests `gate_additive` primary plus
`multiplicative` sensitivity check is the most interpretable option, but this
still needs user approval before final tuning.
