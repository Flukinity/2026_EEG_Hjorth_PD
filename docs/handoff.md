# Handoff

Current work is the primary-policy alignment reset before more train-CV
experiments.

Completed recently:

- Added EPS export support and generated EPS report figures.
- Added resume filters to `scripts/run_formal_expanded_gb3_grid.py`.
- Completed `w40_s20/chcum60/bandk3` and `w40_s20/chcum60/bandk4`.
- Completed `w40_s20/chcum80/bandk3` and `w40_s20/chcum80/bandk4`.
- Completed all `w60_s60` formal batches.
- Filled missing `w30_s15/chcum80/bandk4` `recdrop4/5` rows with a separate non-overwriting summary file.
- Completed no-retraining multiplicative sensitivity check for the 36-row formal grid.
- Completed formal expanded all6 grid: 36 rows, 23 eligible, 13 ineligible, held-out final test skipped.
- Completed formal original GB3 grid: 36 rows, 22 eligible, 14 ineligible, held-out final test skipped.
- Completed formal original all6 grid: 36 rows, 19 eligible, 17 ineligible, held-out final test skipped.
- Aggregated formal expanded GB3 summary fragments into `reports/formal_expanded_gb3_grid_results.csv`.
- Created four-track train-CV comparison summary: `reports/formal_four_track_train_cv_summary.md`.
- Completed targeted n=50 search-budget sensitivity around the provisional winner settings; summary: `reports/search_budget_sensitivity_n50.md`.
- Paused GBDT search-space sensitivity pending user approval of reference-defensible ranges; draft: `reports/gbdt_search_space_reference_check.md`.
- Added broader design-guideline audit and heuristic checklist: `reports/experiment_design_guideline_audit.md`.
- User approved bounded policies for channel threshold, band count, gates, ensemble size, and all6 no-cap framing.
- Primary pipeline should move away from adversarial recursive channel drop; use standardization/harmonization + site-aware validation, with recdrop only as exploratory sensitivity/diagnostic.
- Added policy-alignment check: `reports/pipeline_policy_alignment_check.md`.
- Guarded channel-drop execution: `scripts/run_drop_mode_comparison.py` now
  blocks non-empty `drop*`/`recdrop*` modes unless
  `--allow-channel-drop-sensitivity` is provided; the GBDT search-space wrapper
  also blocks exploratory recdrop unless `--allow-exploratory-drop` is provided.
- Guarded legacy held-out-test evaluators:
  `scripts/rerun_manual_band_k_from_auto.py` and
  `scripts/evaluate_saved_ensemble_variants.py` now require
  `--allow-final-test`.
- Added primary no-drop runner: `scripts/run_primary_no_drop_grid.py`.
- Completed expanded GB3 primary no-drop train-CV grid: 12 rows, held-out final
  test skipped, summary at `reports/primary_nodrop_expanded_gb3_grid_summary.md`.
- Added ineligible-row handling so a drop mode with zero gate-passing candidates is recorded instead of aborting the whole grid.
- Added completed-batch skipping to the expanded all6 runner.
- Added `scripts/run_formal_orig_gb3_grid.py`.
- Added `scripts/run_formal_orig_all6_grid.py`.

In progress / exploratory only after no-drop policy reset:

- Formal expanded GB3 exploratory drop/recdrop grid is complete at 36 train-CV rows. Top train-CV candidate is `w40_s20/chcum60min10/bandk3/recdrop5`, CV balanced accuracy 0.8167, CV std 0.0861.
- Formal expanded all6 exploratory drop/recdrop grid is complete at 36 train-CV rows. Three rows tie at CV balanced accuracy 0.8256; lower CV std favors `w40_s20/chcum60min10/bandk3/recdrop5`, CV std 0.0920.
- Expanded all6 top ensembles are RF-heavy; report this as a model-family behavior rather than forcing family diversity after selection.
- Formal original GB3 exploratory drop grid is complete at 36 train-CV rows. Top train-CV candidate is `w60_s60/chcum60min10/bandk4/drop4`, CV balanced accuracy 0.8767, CV std 0.0429.
- Formal original all6 exploratory drop grid is complete at 36 train-CV rows. Top train-CV candidate is `w60_s60/chcum60min10/bandk3/drop4`, CV balanced accuracy 0.8633, CV std 0.0371.

Next session should:

1. Read `reports/pipeline_policy_alignment_check.md`.
2. Read `reports/primary_nodrop_expanded_gb3_grid_summary.md`.
3. Decide the next train-CV-only step: near-tie/stability check,
   `bounded_mild` sensitivity, or expanded all6 no-drop grid.

Do not:

- Use held-out test results for tuning or debugging.
- Delete/move markdown or result files while a batch is running.
- Treat any saved track winner as final until it is reproduced under the
  no-channel-drop primary policy and the user approves freeze/final-test
  evaluation.
- Do not treat saved drop/recdrop winners as primary evidence; they are exploratory
  sensitivity diagnostics after the no-drop primary policy reset.
