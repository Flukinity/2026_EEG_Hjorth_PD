# Expanded GB3 Pipeline-Order Plan

Status: superseded / historical.

This document records an older expanded-GB3-only plan. It is retained for
provenance, but it is no longer the active formal experiment plan. Current
planning is model-wise, no-channel-drop primary, train-CV-only, and uses the
scaling/harmonization policy in:

- `reports/experiment_design_guideline_audit.md`
- `reports/pipeline_literature_alignment_check.md`
- `reports/model_wise_execution_plan.md`
- `reports/hpo_ensemble_search_space_policy.md`

Do not use this file to justify new training runs unless the user explicitly
re-approves this legacy GB3-only/drop-based workflow.

This plan is for the next controlled tuning pass on `expanded_gb3`. It should
be followed before any downstream candidate freeze or final held-out test use.

## Fixed Policy

- Historical primary selection rule in this superseded plan was
  `gate_additive`; this is not the active formal selection policy.
- Sensitivity check: `multiplicative`.
- Validation source: subject-wise train-CV only.
- Held-out institution test: final reporting only after freeze.
- Core behavior changes requiring approval:
  - preprocessing;
  - feature definitions;
  - label mapping;
  - split logic;
  - metric definitions;
  - threshold choices;
  - clinical assumptions.

## Step 0. Artifact Audit

Goal: verify the input artifacts before model tuning.

Checklist:

- Confirm expanded/new dataset artifact.
- Confirm train/test institution direction.
- Confirm raw unit alignment.
- Confirm 0.3-30 Hz filtering and 0-30 Hz band layout if this remains the
  approved condition.
- Confirm site-wise scaling was fit without held-out-test leakage.
- Confirm subject IDs and labels are aligned.
- Confirm feature layout dimensions match channel/band/Hjorth assumptions.

Output:

- short audit note in `reports/tuning_experiment_todo.md` or a dedicated audit
  report.

## Step 1. Window/Step Review

Goal: choose window/step before channel/band/model tuning.

Use:

- saved window/step result tables if current artifacts match;
- otherwise rerun window/step search only for the current artifact.

Criteria:

- train-CV score;
- train-validation gap;
- segment density / over-segmentation risk;
- stability across model families if available.

Do not:

- select a tiny step solely for higher segment count;
- use held-out test performance.

## Step 2. Adversarial Drop Review

Goal: decide whether the current recursive drop level is still justified after
window/step review.

Use:

- adversarial/site separability diagnostics;
- recursive drop order;
- train-CV model performance after candidate drop levels.

Compare plausible levels:

- previous useful range: drop4/drop5/drop6/drop7.
- avoid excessive biological-information loss.

## Step 3. Channel Selection

Goal: choose channel rule/count for the current window/drop condition.

Compare:

- cumulative-importance thresholds, e.g. 50%, 60%, 70%, 80%;
- elbow candidates, including early elbows;
- minimum practical channel count if elbow is extreme.

Use:

- train-CV only;
- `gate_additive` primary and `multiplicative` sensitivity when summarizing
  downstream candidate effects.

## Step 4. Band Selection

Goal: choose band count/list after channel rule is fixed.

Compare:

- clinically plausible `band_k` values such as 3/4/5;
- elbow-derived options;
- ensure selected bands are reported as track-specific choices.

## Step 5. Hyperparameter Tuning

Goal: tune GB3 candidates only after Steps 0-4 are fixed.

Models:

- LGBM;
- XGB;
- CatBoost.

Policy:

- `gate_additive` primary ranking;
- `multiplicative` sensitivity check;
- narrow profile adjustment before broad random search;
- stop when controlled sweeps no longer improve train-CV score/stability.

## Step 6. Ensemble Tuning

Goal: choose ensemble size/cap after candidate pool is fixed.

Compare:

- ens3;
- ens5;
- ens7 if needed.

Prefer:

- smaller ensemble when train-CV performance is near-tied and stability is not
  worse.

## Step 7. Seed Stability

Goal: verify selected settings are not seed artifacts.

Suggested:

- 3-5 seeds if compute allows;
- record mean, minimum, and standard deviation of subject-wise CV metrics.

## Step 8. Freeze Proposal

Before final test, record:

- preprocessing artifact;
- window/step;
- drop mode;
- channel rule/count/list;
- band rule/count/list;
- candidate selection policy and gates;
- hyperparameter profile;
- ensemble rule;
- seed stability summary.

Only after this record is complete should held-out test evaluation be run or
reported.
