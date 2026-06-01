# Tuning Experiment TODO

This file tracks planned model-selection experiments. It is not approval to use
the held-out test set for tuning.

## Guardrails

- Do not use held-out institution test performance for tuning, feature
  selection, threshold selection, or model selection.
- Change one experimental factor at a time.
- Keep all validation subject-wise.
- Keep preprocessing, feature definitions, label mapping, train/test split, and
  metric definitions unchanged unless explicitly approved.
- Treat this as exploratory until a selection rule is frozen before final test
  evaluation.

## Current Problem

Recent tuning alternates between underfitting and overfitting:

- Strong regularization can make train/validation scores both low.
- Relaxed regularization can improve validation but increase the train-validation
  gap.
- The current additive selection score can let one good term compensate too much
  for a weak term.

## Literature-Informed Plan

### Batch T1. Freeze A Safer Candidate Selection Rule

Goal: compare selection-score rules using train-CV only.

Candidate rules:

- Existing additive score.
- Gate + additive score:
  - discard candidates with validation below a minimum;
  - discard candidates with gap above a maximum;
  - discard candidates with train accuracy below a minimum.
- Multiplicative score:
  - `score = val_acc * gap_factor * stability_factor * complexity_factor`.
- Pareto-style shortlist:
  - maximize validation accuracy;
  - minimize train-validation gap;
  - minimize fold/seed variance when available;
  - prefer simpler feature/model settings within a near-tie region.

Suggested first implementation:

1. Add rule options without changing defaults.
2. Re-score already saved candidate tables where possible.
3. Compare top candidates by validation accuracy, gap, selected model family,
   feature count, and stability.
4. Do not inspect held-out test results while choosing the rule.

### Batch T2. Fine Regularization After Rule Is Frozen

Goal: reduce underfit/overfit oscillation with a narrow parameter-profile sweep.

Only after T1:

- Tune gap/regularization around the currently best profile.
- Keep `n_candidates`, seed, drop mode, channel rule, band count, window/step,
  and model set fixed unless explicitly testing one of those factors.
- Compare using the frozen T1 rule.

### Batch T3. Seed Stability

Goal: check whether the selected candidate is stable.

- Run 3-5 seeds or reuse saved seed runs.
- Report mean, minimum, and standard deviation of subject-wise CV metrics.
- Prefer a slightly lower mean if minimum/variance is better.

### Batch T4. Final Freeze

Only after T1-T3:

- Freeze selection rule.
- Freeze hyperparameter profile.
- Freeze ensemble size/cap rule.
- Then run or report held-out test once.

## Proposed First Action

Implement a read-only/saved-output rescoring utility or extend existing candidate
evaluation code so that candidate tables can be ranked by:

- `additive_current`
- `gate_additive`
- `multiplicative`

Use train-CV fields only. If saved candidate tables lack fold-level variance,
start with validation accuracy, train-validation gap, feature count, and segment
density where available.

Status:

- Added candidate-selection rule options to candidate evaluation:
  - `additive_current`
  - `gate_additive`
  - `multiplicative`
- Preserved `additive_current` as the default for backward-compatible behavior.
- Added `scripts/rescore_candidate_scores.py` for read-only rescoring of saved
  `step4_candidate_scores_*.csv` files without retraining.
- Initial saved-output check on expanded `recdrop6_gb3_k4_chcum60_n25_seed42_ens3`:
  - `multiplicative` and `gate_additive` both kept `LGBM rank 18` as the top candidate;
  - multiplicative scoring slightly reordered candidates with similar validation accuracy by preferring smaller train-validation gaps;
  - no held-out test result was used in this rescoring.

Generated exploratory rescoring files:

- `reports/tuning_rescore_recdrop6_gb3_chcum60_multiplicative.csv`
- `reports/tuning_rescore_recdrop6_gb3_chcum60_gate_additive.csv`

## Open Decisions

- Exact validation minimum for the gate.
- Exact maximum allowed gap.
- Whether train accuracy minimum should be absolute or relative to validation.
- Whether model simplicity/feature count should be a gate or a tie-breaker.
- Whether seed stability should be required before or after narrowing the
  parameter profile.
