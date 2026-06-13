# Next-Week Runbook: Scaling Diagnostics To Formal Training

Purpose: when the user says "진행시켜", continue from policy alignment into
scaling diagnostics, plan finalization, pipeline updates, alignment checks, and
only then formal training. Do not use held-out final test results for tuning.

## Current Start State

- Markdown policy alignment was completed in
  `reports/md_policy_alignment_check_2026_06_10.md`.
- Active policy anchors:
  - `AGENTS.md`
  - `docs/decisions.md`
  - `reports/experiment_design_guideline_audit.md`
  - `reports/pipeline_literature_alignment_check.md`
  - `reports/model_wise_execution_plan.md`
  - `reports/hpo_ensemble_search_space_policy.md`
  - `reports/tuning_experiment_todo.md`
- Current site-wise robust scaling artifacts are transductive sensitivity if
  they use held-out-site distribution statistics.
- Preferred primary direction is train-fitted robust scaling plus model-internal
  train-fitted scaling for scale-sensitive classifiers, pending diagnostics.
- Legacy grouped `GB3`/`all6` and recursive drop results are historical or
  exploratory unless explicitly remapped under the active policy.

## Stop / Approval Rules

Stop and ask the user before:

- changing label definitions, feature definitions, split logic, metric formulas,
  threshold rules, or clinical assumptions;
- making site-wise/transductive scaling the primary protocol;
- using held-out final test results;
- running expensive formal training before diagnostics and plan alignment are
  complete;
- deleting, moving, or renaming result/provenance files.

## Phase 1 - Scaling Diagnostic Script

Goal: build diagnostics without changing model behavior.

Created script:
`scripts/diagnose_scaling_protocols.py`.

It can:

1. Load the relevant raw/payload artifacts for original and expanded dataset
   directions.
2. Confirm microvolt/unit alignment metadata or saved conversion assumptions.
3. Compute descriptive summaries for:
   - raw unit-aligned signals;
   - filtered signals;
   - extracted Hjorth features before post-filter scaling if available;
   - train-fitted robust-scaled features;
   - site-wise/transductive-scaled features.
4. Produce report artifacts under `reports/scaling_diagnostics/`, for example:
   - per-site median/IQR tables;
   - channel-level distribution plots;
   - Hjorth activity/mobility/complexity distribution plots;
   - site-classification/adversarial AUC as a domain-shift diagnostic;
   - scaler fit-provenance table: fit subjects, fit sites, held-out excluded.
5. Clearly label held-out-site plots as descriptive only.

Completed checks:

- CLI help works.
- Script compiles.
- Smoke diagnostic ran.
- Full saved-artifact diagnostic ran to `reports/scaling_diagnostics/`.

Diagnostic result:

- Current saved original and expanded payloads are already site-wise scaled.
- Current site-wise payloads should remain transductive sensitivity/provenance
  artifacts.
- Formal primary needs new train-fitted robust-scaling payloads rebuilt from
  unscaled filtered signals.

## Phase 2 - Scaling Decision Memo

Update or create `reports/scaling_diagnostics/decision_memo.md`.

Required content:

- Which protocol is recommended as primary:
  - train-fitted robust scaling;
  - no post-filter scaling;
  - train-only harmonization candidate;
  - site-wise/transductive sensitivity only.
- Whether train-fitted robust scaling appears adequate after unit alignment.
- What remains descriptive-only because it used held-out distribution.
- Leakage/provenance risks.

If the diagnostics are ambiguous, stop and ask the user before rebuilding
formal feature artifacts.

## Phase 3 - Plan Finalization

Before code changes for formal training, update:

- `reports/pipeline_literature_alignment_check.md`
- `reports/experiment_design_guideline_audit.md`
- `reports/model_wise_execution_plan.md`
- `reports/hpo_ensemble_search_space_policy.md`
- `reports/tuning_experiment_todo.md`
- `docs/decisions.md` or `docs/decision_log.md` if the user approves a
  human-controlled decision.

Plan must specify:

- primary preprocessing protocol;
- sensitivity preprocessing protocols;
- frequency representation candidates:
  - paper-faithful 0-30 Hz / 2-Hz bins;
  - canonical EEG bands comparator;
- feature-selection candidate rules;
- model-wise classifier list;
- HPO profile and candidate budget;
- selection policy:
  - balanced accuracy + gates + near-tie parsimony primary once implemented;
  - `gate_additive` and multiplicative sensitivity only;
- ensemble-size curve / pruning sensitivity after per-model candidate pools are
  frozen;
- held-out final test remains skipped until freeze.

## Phase 4 - Pipeline Implementation

Implement only after Phase 3 is consistent.

Likely changes:

- Add train-fitted robust scaling artifact builder or mode.
- Add scaling fit-provenance logging.
- Add canonical-band feature artifact builder/mode.
- Implement `gate_ba_parsimony`.
- Add ensemble-size curve/pruning summary after per-model candidate pools are
  fixed.
- Ensure model-wise runners do not silently reuse grouped `GB3`/`all6` choices.

Current implementation status:

- Added `scripts/rebuild_trainfit_scaling_payload.py`.
- The builder supports original and expanded datasets, global and channel-wise
  robust scaling, dry-run, overwrite guard, and scaler fit-provenance metadata.
- The builder stores `pre_scaling_diagnostics` for the `filtered_unscaled`
  stage before robust scaling. This is the direct check for whether unit
  alignment plus fixed filtering leaves severe site shift.
- Help, compile, dry-runs, and actual rebuild completed.
- Built payloads:
  - `data/processed/paper_raw_trainfit_global_0p3_30.pkl`
  - `data/processed/paper_raw_trainfit_channel_0p3_30.pkl`
  - `data/processed/expanded_iowa_train_jim_test_raw_trainfit_global_0p3_30_uv_aligned.pkl`
  - `data/processed/expanded_iowa_train_jim_test_raw_trainfit_channel_0p3_30_uv_aligned.pkl`
- Train-fitted payload diagnostics saved to
  `reports/scaling_diagnostics_trainfit_payloads/`.
- Outlier audit script added and run:
  `scripts/audit_payload_outliers.py` ->
  `reports/payload_outlier_audit_trainfit/`.

Next implementation step:

- Review `reports/payload_outlier_audit_trainfit/outlier_audit_summary.md`.
- Do not remove or clip any outlier without explicit user approval.
- Decide whether outliers require an approved artifact/QC sensitivity policy or
  whether to proceed to feature DB rebuild with no extra outlier handling.
- If acceptable, rebuild feature DBs for the accepted train-fitted
  global/channel payloads.

Validation before training:

- CLI help checks.
- Smoke tests on tiny/non-expensive mode if available.
- Alignment check across docs and runner defaults.
- Confirm no held-out final test path is called by default.
- Confirm generated feature DB tags encode dataset direction and scaler scope.

## Phase 5 - Formal Train-CV Runs

Run only after Phases 1-4 are complete.

Order:

1. Original dataset, model-wise train-CV.
2. Expanded dataset, model-wise train-CV.
3. Sensitivity representations/protocols only if pre-specified and compute
   allows.
4. Seed stability for near-tied frozen candidates.
5. Cross-model ensemble sensitivity only after per-model candidates are frozen.

Do not run final held-out test until the user explicitly approves the frozen
candidate list and final-test execution.

## Expected Final Report For That Session

Changed files:

- ...

Checks run:

- ...

Result:

- scaling diagnostic outcome;
- plan finalization outcome;
- code changes made;
- training status, if formal train-CV was approved and run.

사용자 확인 필요:

- preprocessing primary decision if diagnostics are ambiguous;
- final frozen candidates before any held-out test;
- final claim strength.

Risks:

- held-out distribution diagnostics are descriptive only;
- existing site-wise artifacts remain transductive sensitivity;
- older reports/notebooks may still contain historical policy language.
