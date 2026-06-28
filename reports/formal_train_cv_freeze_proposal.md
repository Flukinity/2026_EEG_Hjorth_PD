# Formal Train-CV Overall-Winner Summary

Date: 2026-06-24

This file summarizes the current overall train-CV winners after near-tie
seed-stability review. It is not the full per-model freeze table. For the
model-wise comparison required before held-out final-test evaluation, use:

- `reports/formal_modelwise_best_per_model_freeze_candidates.csv`
- `reports/formal_modelwise_best_per_model_freeze_candidates.md`

Held-out final-test data were not used for tuning, feature selection,
threshold selection, model selection, debugging, or seed-stability analysis.

## Scope

Current formal comparison uses:

- no-channel-drop primary artifacts;
- subject-level grouped train-CV;
- train-fitted global/channel robust scaling candidates;
- model-wise selection rather than legacy grouped GB3/all6 selection;
- subject-level balanced accuracy as the primary selection metric;
- supporting CV variability, train/validation gap, sensitivity, specificity,
  and reproducibility checks;
- final test skipped for all train-CV and stability rows.

## Stability Rule Applied

Near-tie candidates were selected from the formal train-CV aggregate using the
approved near-tie/seed-stability policy. Additional seed checks used seeds 123
and 2026, with seed 42 retained as the base formal aggregate row.

Rows with timeout or quarantine are retained as execution-feasibility evidence
but should not be used as frozen primary candidates without a separate
user-approved follow-up.

## Overall Winners By Dataset/Scaling Scope

| Condition | Proposed model | Config | Channel rule | Band rule | Mean CV balanced accuracy | Seed SD | CV BA range | Mean gap | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| expanded_channel | ExtraTrees | w20_s5 | chcum80min10 | bandk3 | 0.8256 | 0.0000 | 0.0000 | 0.0591 | stable |
| expanded_global | ExtraTrees | w20_s5 | chcum80min10 | bandk3 | 0.8322 | 0.0058 | 0.0100 | 0.0549 | stable |
| paper_channel | LDA | w20_s5 | chelbowmin10 | bandk4 | 0.8900 | 0.0000 | 0.0000 | 0.1040 | stable |
| paper_global | LDA | w20_s5 | chelbowmin10 | bandk4 | 0.8900 | 0.0000 | 0.0000 | 0.1040 | stable |

Source files:

- `reports/formal_modelwise_train_cv_aggregate.csv`
- `reports/near_tie_seed_stability_targets.csv`
- `reports/near_tie_seed_stability_actual_progress.csv`
- `reports/near_tie_seed_stability_summary.csv`
- `reports/near_tie_seed_stability_best_by_condition.csv`

## Quarantined Target

One RF target was quarantined due to execution infeasibility:

- condition: expanded_global
- model: RF
- config: w20_s5
- channel rule: chelbowmin10
- band rule: bandk3
- seed 123 status: stuck_timeout_killed after more than 12 hours
- seed 2026 status: quarantined_skipped

This target is not recommended for primary freeze. It may be revisited only
under a separate RF-specific timeout-controlled plan if the user explicitly
requests that analysis.

This quarantine does not remove RF as a model family from the formal evidence:
other RF rows completed in the formal train-CV and seed-stability workflow.
The quarantined row is therefore treated as a target-specific execution
failure, not as evidence for or against RF performance. The paired seed was
skipped to avoid partially representing the target after the first additional
seed became infeasible.

## Overall-Winner Summary

Overall-winner summary:

- paper/original: LDA with `chelbowmin10`, `bandk4`, `w20_s5`.
- expanded: ExtraTrees with `chcum80min10`, `bandk3`, `w20_s5`.
- scaling sensitivity: retain both global and channel-wise scaling results in
  reporting, because both were pre-specified train-fitted candidates.

Required next gate:

1. Review the per-model freeze table.
2. Review the train-CV-only ensemble size-curve table.
3. Decide which eligible per-model candidates should receive held-out
   final-test evaluation.
4. Run reporting-alignment checks for figure/table generation.
5. Only after explicit user approval, run held-out final-test evaluation for
   the selected frozen per-model candidates.

## Ensemble Size-Curve Result

The ensemble-size policy was applied after the per-model candidate table was
created. For each eligible per-model candidate pool, train-CV evaluated
`k=1..Kmax` using only gate-passing candidates. The frozen size was the
smallest `k` within a one-SE-style margin of the best train-CV ensemble size.

Result: all 16 eligible per-model candidates selected `k=1`. Therefore the
current frozen per-model result is the best single candidate for every eligible
model, and within-model ensembling is not promoted as a final-test target under
the pre-specified parsimony rule.

Source files:

- `reports/formal_traincv_ensemble_size_curve.csv`
- `reports/formal_traincv_ensemble_freeze_candidates.csv`
- `reports/formal_traincv_ensemble_size_curve.md`

## Remaining Risks

- Seed-stability was performed only for near-tie candidates, not every
  candidate in the full search space.
- The RF timeout/quarantine is an execution-feasibility risk and should be
  reported separately from model performance.
- Reporting scripts still need a post-result alignment pass before formal
  figures and tables are regenerated.
- No held-out final-test claim should be made until the freeze decision is
  explicitly approved and the final-test evaluation is run once under the
  frozen policy.
