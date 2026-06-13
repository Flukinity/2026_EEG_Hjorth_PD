# Markdown Policy Alignment Check - 2026-06-10

Scope: project instruction/status/report Markdown files only. No model training,
preprocessing rebuild, feature extraction, or held-out test evaluation was run.

## Active Policy Anchor Files

Use these files for current experiment policy:

- `AGENTS.md`
- `docs/decisions.md`
- `docs/decision_log.md`
- `reports/experiment_design_guideline_audit.md`
- `reports/pipeline_literature_alignment_check.md`
- `reports/model_wise_execution_plan.md`
- `reports/hpo_ensemble_search_space_policy.md`
- `reports/tuning_experiment_todo.md`

## Current Active Policy Summary

- Held-out institution test results are final evaluation only.
- Primary formal design is model-wise pipeline selection, not legacy grouped
  `GB3`/`all6` selection.
- Recursive adversarial channel drop is exploratory sensitivity/diagnostic, not
  the primary domain-shift strategy.
- Existing site-wise scaling artifacts are transductive sensitivity if they use
  held-out-site distribution statistics.
- Preferred primary scaling direction is train-fitted robust scaling plus
  model-internal train-fitted scaling for scale-sensitive classifiers, pending
  scaling diagnostics after microvolt unit alignment.
- Keep paper-faithful 0-30 Hz / 2-Hz bins, and add canonical EEG bands as a
  comparator/sensitivity representation.
- Formal selection policy should move toward balanced accuracy with
  pre-specified gates and near-tie parsimony once implemented. Existing
  `gate_additive` and multiplicative scoring are sensitivity/rescoring
  policies.
- `n_candidates=25` is pilot/provisional only; `n_candidates=60` is the
  preferred freeze-ready budget when feasible; `n_candidates=50` is
  reduced-budget sensitivity.
- Cross-model ensemble is secondary/sensitivity only after per-model candidates
  are frozen.

## Conflicts / Drift Found

1. `docs/decisions.md` still named `gate_additive` as primary.
   - Action: updated to balanced accuracy + gates + near-tie parsimony as the
     preferred formal policy once implemented.
2. `reports/method_notes.md` framed adversarial channel removal as a method to
   reduce site-specific dependence.
   - Action: changed to adversarial/site classification as diagnostic and
     recursive channel removal as exploratory sensitivity only.
3. `reports/expanded_gb3_pipeline_order_plan.md` is an older GB3-only,
   drop-based plan.
   - Action: marked as superseded/historical at the top.
4. `reports/current_project_map.md` described site-wise scaling and grouped
   model pools as current.
   - Action: added status note and updated preprocessing/model sections to
     point to active policy docs.

## Files Not Fully Rewritten

Many result summaries under `reports/` intentionally preserve older
train-CV/drop/no-drop/grouped outputs. They should not be globally rewritten
because they are provenance records. Interpret them through the active policy
anchor files above.

## Remaining Known Alignment Risks

- Older notebooks may still contain outdated wording or execution order.
- Some legacy reports still mention `gate_additive`, `ens3`, `all6`, or
  recursive drop as if they were active because they record historical runs.
- The active code still needs implementation work for:
  - `gate_ba_parsimony`;
  - train-fitted scaling diagnostics/artifacts;
  - canonical-band feature artifacts;
  - ensemble-size curve / pruning sensitivity.

## Next Safe Step

Do not start new training yet. Next session should create the scaling
diagnostic script and verify whether train-fitted robust scaling is adequate
after microvolt unit alignment.
