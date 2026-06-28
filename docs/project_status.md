# Project Status

Last updated: 2026-06-28

## Current Goal

Current project phase closed. The repository now preserves the final
EEG-Hjorth-PD report package, figures, result tables, and decision trail so the
work can be understood later without relying on chat history.

## Current Experiment Phase

Complete / archived for the current report package. Do not continue tuning,
final-test evaluation, model-selection changes, or preprocessing changes in
this phase unless the user explicitly opens a new study phase.

## Repository Structure Summary

- `AGENTS.md`: highest-priority project operating rules.
- `docs/`: compact memory, decisions, status, handoff, and lifecycle notes.
- `reports/`: final report assets, experiment plans, audit notes, result
  tables, and historical exploratory outputs.
- `configs/`: preprocessing and QC configuration.
- `scripts/`: reproducible builders, runners, aggregators, and report scripts.
- `src/`: reusable EEG/Hjorth preprocessing and feature utilities.
- `data/`: generated data and feature artifacts; intentionally ignored by git.

## Important Files

- Final Word report: `reports/professor_report_final_results_methods.docx`
- Report Markdown: `reports/professor_report_final_results_methods.md`
- Final EPS folder: `reports/final_report_eps/`
- Final held-out result table: `reports/final_test_results_table.csv`
- Figure captions: `reports/report_figures/figure_captions.md`
- Reference alignment audit: `reports/reference_paper_alignment_audit.md`
- Formal train-CV aggregate: `reports/formal_modelwise_train_cv_aggregate.csv`
- Final-test progress table:
  `reports/frozen_per_model_final_tests_progress.csv`

## Frozen Decisions

- Direct project reference paper:
  `papers/1-s2.0-S1353802022000190.pdf`.
- Citation [1] in the final report refers to Lee et al.,
  "Predicting Parkinson's disease using gradient boosting decision tree models
  with electroencephalography signals," Parkinsonism and Related Disorders 95
  (2022) 77-85, DOI `10.1016/j.parkreldis.2022.01.011`.
- Original and expanded dataset results must remain distinct.
- Held-out test data are final evaluation only, not a tuning/debugging signal.
- Final-test row set for this package is the approved 16 per-model
  best-single candidates.
- Cross-model ensemble was not included in the current final-test target set.
- Recursive/adversarial channel drop is not primary evidence in this package.

## Open Decisions Requiring User Input

None for the closed report package.

Future work would require a new decision if it changes clinical claim strength,
preprocessing, feature representation, final-test targets, model-selection
policy, or manuscript scope.

## Current Best Result

Final held-out-test results are recorded in
`reports/final_test_results_table.csv` and summarized in
`reports/professor_report_final_results_methods.md`.

High-level reading:

- Expanded dataset best held-out balanced accuracy: CatBoost, 0.732.
- Original/paper-like dataset best held-out balanced accuracy: RF, 0.643.
- These values should be interpreted with the report limitations and the
  train-CV/final-test distinction preserved.

## Experiments Run So Far

- Unit alignment, 0.3-30 Hz filtering, Hjorth feature extraction, and
  train-fitted robust scaling candidates were evaluated.
- Artifact/QC policies and retention feasibility were audited before formal
  model-wise training.
- Formal model-wise train-CV was run for original and expanded datasets.
- Near-tie and seed-stability checks were run before freezing final-test
  candidates.
- Within-model ensemble size-curve selected `k=1`; best-single candidates were
  used for final testing.
- Approved 16-row held-out final-test batch completed and was consolidated.
- Final figures, EPS exports, and professor-facing Word report were produced.

## Known Leakage Risks

- Reopening held-out test results for tuning or debugging would invalidate the
  closed evaluation.
- Historical drop/recdrop or site-wise/transductive outputs remain in the
  repository and must not be confused with primary evidence.
- Older notebooks and reports may describe superseded grouped GB3/all6 plans.

## Known Reproducibility Risks

- Large raw logs and QC report directories are intentionally not committed.
- `data/processed/` artifacts are ignored by git because they are large.
- Some historical outputs remain for provenance, so future readers should use
  this status file and `reports/reference_paper_alignment_audit.md` to identify
  the current final package.

## Known Maintainability Issues

- The repository still contains exploratory notebooks and historical scripts.
- No refactoring was performed during project closure by user request.
- Generated reports and provenance files are numerous; use
  `docs/handoff.md` as the short navigation layer.

## Next 3 Recommended Actions

1. For submission/reporting, use the Word report and EPS files listed above.
2. If a new study phase is opened, create a new plan before changing any
   preprocessing, model-selection, or final-test logic.
3. Before any future training, rerun lightweight alignment checks and confirm
   which result artifacts are considered active.

## Do Not Do / Caution List

- Do not run expensive training as part of this closure state.
- Do not change final-test targets after seeing final-test results.
- Do not tune from the held-out test table.
- Do not treat historical exploratory outputs as current primary evidence.
- Do not delete large provenance files unless the user explicitly asks.

