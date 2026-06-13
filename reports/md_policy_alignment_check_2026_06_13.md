# Markdown Policy Alignment Check - 2026-06-13

This check records the active document alignment before any larger
preprocessing execution or Julia/Python bilingual refactor. No training was run.

## Active Policy Sources

Use these as the current authority, in this order after direct user
instructions and `AGENTS.md`:

1. `docs/decisions.md`
2. `docs/decision_log.md`
3. `reports/model_wise_execution_plan.md`
4. `reports/pipeline_literature_alignment_check.md`
5. `reports/hpo_ensemble_search_space_policy.md`
6. `reports/preprocessing_audit/artifact_threshold_family_decision.md`
7. `configs/preprocessing_hjorth_qc.yaml`
8. `docs/script_map.md`
9. `docs/handoff.md`
10. `docs/working_memory.md`

## Current Active Decisions

- Held-out institution test data are final-evaluation only.
- Existing site-wise scaled artifacts are transductive sensitivity/provenance,
  not formal primary inputs.
- Formal primary inputs should be rebuilt from train-fitted robust-scaling
  payloads.
- `robust_window_qc_standard` is the primary artifact-QC branch.
- Minimal/no-extra-QC, mild QC, and strict QC are sensitivity/diagnostic
  branches.
- Primary feature representation remains paper-faithful 0-30 Hz / 2-Hz bins;
  canonical bands remain a planned comparator.
- Recursive/adversarial channel drop is exploratory sensitivity only, not the
  primary pipeline.
- Model-wise selection supersedes the legacy grouped `GB3`/`all6` final plan.
- Best single model/candidate is primary; cross-model ensemble is secondary
  sensitivity after per-model candidates are frozen.

## Alignment Result

The active documents listed above are aligned on:

- train-fitted primary preprocessing direction;
- `robust_window_qc_standard` as primary artifact QC;
- no held-out test use for QC threshold fitting, scaler fitting, feature
  selection, model selection, hyperparameter tuning, or debugging;
- no-channel-drop primary policy;
- model-wise execution plan.

## Known Historical Documents

The following reports may contain old language about site-wise scaling,
recursive drop/recdrop, grouped `GB3`/`all6`, `gate_additive`, or held-out final
test result tables. Treat them as historical or exploratory unless a current
active document explicitly re-activates them:

- `reports/formal_*`
- `reports/primary_nodrop_*`
- `reports/expanded_gb3_*`
- `reports/four_track_train_cv_freeze_summary.md`
- `reports/report_figures/figure_captions.md`
- old notebook outputs in `*.ipynb`

Do not rewrite these historical reports wholesale, because they preserve the
development record. Instead, keep active-policy alignment in the authority
documents above.

## Julia/Python Refactor Gate

A Julia or streaming rewrite is allowed only after:

1. current Python artifacts are committed;
2. output contract is documented;
3. a tiny synthetic parity test exists;
4. one real-subject smoke comparison confirms feature shape and retained-window
   provenance;
5. the rewrite does not change labels, splits, filter parameters, artifact-QC
   policy, Hjorth formulas, feature layout, model selection, or metrics.

If any of those would change, stop and ask the user.

