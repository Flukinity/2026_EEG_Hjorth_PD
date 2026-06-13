# Decisions

This file is a compact index of confirmed design decisions. The formal human-controlled decision log remains `docs/decision_log.md`.

## Confirmed

- Use subject-wise validation/splitting unless the user explicitly approves a different protocol.
- Treat held-out institution test results as final evaluation only, not as a tuning or debugging signal.
- Use subject-wise train-CV balanced accuracy as the central selection metric.
- Use balanced accuracy with pre-specified gates and near-tie parsimony as the
  preferred formal selection policy once implemented. Keep `gate_additive` and
  multiplicative scoring as sensitivity/rescoring policies, not the final
  primary policy.
- Use evidence-graded policy status for all major pipeline choices:
  primary, paper-faithful, bounded candidate, train-CV-selected sensitivity,
  transductive sensitivity, exploratory, or reject.
- Use `gate_ba_parsimony` as the formal primary selector once formal runners are
  wired: gates -> balanced accuracy -> near-tie parsimony. `gate_additive` and
  multiplicative remain sensitivity/rescoring only.
- Keep 0.3-30 Hz / 0-30 Hz as the primary frequency condition; 0.3-40 Hz is a train-CV-only sensitivity candidate that requires a separate artifact before comparison.
- Keep the paper-faithful 0-30 Hz / 2-Hz-bin representation, but add canonical
  EEG bands as a comparator/sensitivity representation before final reporting.
- Treat current site-wise robust scaling artifacts as transductive sensitivity
  unless explicitly re-approved as a target-site-calibration protocol.
- Prefer train-fitted robust scaling plus model-internal train-fitted scaling
  for scale-sensitive classifiers as the primary deployment-style direction,
  pending scaling diagnostics after microvolt unit alignment.
- Scaling diagnostics on 2026-06-13 showed that current saved primary payloads
  are already site-wise scaled, so they should remain transductive sensitivity
  rather than formal primary inputs.
- Build both train-fitted robust scaling variants, `global` and `channel`, as
  bounded preprocessing candidates. Compare them only within the pre-specified
  train-CV/diagnostic policy, not using held-out final test performance.
- Use channel-wise train-derived artifact thresholds as the primary artifact-QC
  threshold family. Exact quantiles/MAD multipliers remain bounded candidates or
  train-CV-selected settings, not field standards.
- Adopt the pre-formal artifact-QC candidate set from
  `artifact_qc_candidate_policy.md` for the next audit:
  `minimal_no_extra_rejection`, `robust_window_qc_mild`,
  `robust_window_qc_standard`, and `robust_window_qc_strict`. The standard QC
  branch uses within-window quantile 0.995, train-tail quantile 0.990, scaled
  MAD z 4.0, bad-channel fraction window rejection at 0.20, subject-channel bad
  window fraction 0.30, minimum retained windows 3, and minimum retained
  fraction 0.50. These are bounded candidates, not EEG-PD standards.
- Promote `robust_window_qc_standard` to the primary artifact-QC branch for the
  next formal preprocessing rebuild. Keep `minimal_no_extra_rejection`,
  `robust_window_qc_mild`, and `robust_window_qc_strict` as sensitivity or
  diagnostic branches.
- Replace the legacy group-based `GB3`/`all6` final-comparison plan with
  model-wise pipeline selection for each pre-specified classifier.
- Include ExtraTrees in the primary model-wise candidate list, interpreted with
  RF as the bagged/randomized tree family.
- Use bounded train-CV feature-setting grids for KNN/GaussianNB rather than
  native feature-importance extraction.
- Run cross-model ensemble only as secondary/sensitivity after per-model
  candidates are frozen.
- Report the best single candidate as the primary model result; evaluate
  ensembles only as a size-curve/pruning sensitivity after candidate pools are
  frozen.
- Treat capped/diversity ensemble selection as not pursued unless re-approved; no-cap model-pool selection remains the default for broad model pools.
- Treat GSP extension files as phase-2/future-use references rather than a replacement for the current Hjorth/GDBM pipeline.

## Open / Needs User Input

- Final formal model/config claim strength after revised model-wise grids.
- Whether to proceed with canonical-band artifact generation before or after the
  train-fitted 2-Hz primary feature DB rebuild.
- Whether to track `reports/report_figures_eps/` in git.
- Whether to delete or archive duplicate refactoring instruction files after all running batches finish.

## Conflict Notes

- Older reports/notebooks may still describe `gate_additive`, site-wise
  scaling, recursive channel drop, or grouped `GB3`/`all6` plans as active.
  Treat those as historical/exploratory unless a current top-level plan says
  otherwise.
