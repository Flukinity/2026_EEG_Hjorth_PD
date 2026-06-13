# Handoff

Current work is paused after the primary-policy/document alignment reset before
more train-CV experiments.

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
- User approved bounded policies for channel threshold, band count, gates, and
  ensemble size. Legacy all6 no-cap framing is superseded by the 2026-06-10
  model-wise pipeline decision.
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
- Completed Markdown policy alignment check:
  `reports/md_policy_alignment_check_2026_06_10.md`.
- Added next-week execution runbook:
  `reports/next_week_scaling_to_training_runbook.md`.
- Active policy now treats site-wise scaling as transductive sensitivity,
  train-fitted robust scaling as the preferred primary direction pending
  diagnostics, recursive channel drop as exploratory sensitivity, and legacy
  grouped `GB3`/`all6` plans as historical/intermediate.
- Added scaling diagnostics script:
  `scripts/diagnose_scaling_protocols.py`.
- Generated saved-artifact scaling diagnostics:
  `reports/scaling_diagnostics/`.
- Added train-fitted payload builder:
  `scripts/rebuild_trainfit_scaling_payload.py`.
- User approved building both train-fitted `global` and `channel` robust
  scaling variants as bounded preprocessing candidates.
- Built four train-fitted 0.3-30 Hz payload variants:
  original/global, original/channel, expanded/global, expanded/channel.
- Generated train-fitted payload diagnostics:
  `reports/scaling_diagnostics_trainfit_payloads/`.
- Added and ran outlier audit:
  `scripts/audit_payload_outliers.py` ->
  `reports/payload_outlier_audit_trainfit/`.
- Microvolt unit alignment plus 0.3-30 Hz filtering looks centrally plausible,
  especially for the expanded dataset, but large subject/channel outliers remain
  and must be reviewed before feature DB rebuild.
- Added leakage-safe Hjorth artifact/QC scaffold and references:
  `configs/preprocessing_hjorth_qc.yaml`,
  `src/eeg_pd_hjorth/preprocessing/`,
  `src/eeg_pd_hjorth/pipelines/hjorth_qc_pipeline.py`,
  `src/eeg_pd_hjorth/reports/qc_reports.py`,
  `reports/methods_hjorth_qc_rationale.md`,
  `reports/preprocessing_audit/`, and
  `reports/references_hjorth_qc.bib`.
- Synthetic smoke checks passed. `pytest` is not installed in the current venv,
  so pytest-formatted tests were syntax-checked and equivalent manual smoke
  checks were run.
- Applied evidence-expansion-aware pipeline revision:
  `reports/literature_search_expansion_policy.md`,
  `reports/evidence_graded_pipeline_decision_table.md`, and
  `reports/literature_search_logs/`.
- Added code support for `gate_ba_parsimony` and `literature_bounded` profile
  naming. This is support only; formal runner defaults have not been changed.
- Applied `artifact_qc_candidate_policy.md`: config/code now use
  `robust_quantile_mad` channel-wise thresholds with standard branch values
  (`within_window_quantile=0.995`, `train_tail_quantile=0.990`,
  `mad_z=4.0`, bad-channel fraction window rejection `0.20`). Mild/strict and
  minimal-no-extra-QC branches are documented in
  `configs/preprocessing_hjorth_qc.yaml` and
  `reports/preprocessing_audit/artifact_threshold_family_decision.md`.
- User approved `robust_window_qc_standard` as the primary artifact-QC branch.
- `scripts/build_unified_features_from_payload.py` now supports
  `--artifact-qc-mode robust_window_qc_standard`, fits artifact thresholds on
  train windows only, applies retained-window masks consistently across all
  2-Hz bands, and writes QC reports. Synthetic smoke build passed.
- Added active-policy alignment and navigation docs:
  `reports/md_policy_alignment_check_2026_06_13.md`,
  `docs/repository_index.md`, and
  `reports/julia_python_bilingual_preprocessing_plan.md`.
- Julia/Python bilingual preprocessing is planning-only. Do not rewrite the
  feature builder in Julia until the current Python state is committed and a
  parity-test contract is approved.
- Julia runtime is installed (`julia version 1.12.6`). Synthetic Julia/Python
  Hjorth parity passed with max absolute difference `1.110e-15`.
- Real-recording Julia/Python Hjorth smoke passed on
  `data/interim/raw/PD1811.vhdr` with max absolute difference `6.548e-11`.
- Feature builder now supports experimental `--hjorth-backend julia`.
  Tiny synthetic feature DB smoke matched Python backend exactly
  (`max_abs_diff=0.000e+00`).
- QC-inclusive backend smoke also passed with
  `--artifact-qc-mode robust_window_qc_standard`; Python and Julia backends
  matched after retained-window masking.
- Real-payload backend smoke script now exists:
  `scripts/check_julia_real_payload_backend_smoke.py`. It builds a tiny
  real-recording payload, runs Python and Julia feature-builder backends with
  primary QC, and matched feature DBs/QC reports exactly
  (`max_abs_diff=0.000e+00`) in the last smoke.
  Its one-subject QC retention pattern is not scientifically interpretable.
- Real-payload smoke caution: the 0-2 Hz feature-filter path emitted a
  float32 overflow warning. Treat this as a pre-formal-rebuild inspection item,
  not as permission to change feature definitions silently.
- Filter-overflow diagnostic was run with
  `scripts/diagnose_feature_filter_overflow.py`. Direct-form Cheby2/filtfilt
  produced nonfinite values and float32 overflow risk in 0-2 Hz on all three
  checked real recordings; equivalent SOS filtering did not. This supported
  the now-approved SOS implementation change.
- User approved SOS implementation. `cheby2_bandpass_filter()` now uses
  `sosfiltfilt` with the same Cheby2/order/rs/band settings. Real-payload
  Python/Julia backend smoke passed after the switch with no feature-filter
  overflow warning.
- Formal feature DB rebuilds completed for train-fitted primary-QC SOS
  artifacts: paper/global, paper/channel, expanded/global, and expanded/channel.
  Feature DBs are in `data/processed/*primaryqc_sos.pkl`; QC reports are under
  `reports/qc/` and are large (~1.2GB, not committed by default). Retention
  summary is in
  `reports/preprocessing_audit/primaryqc_sos_feature_db_retention_summary.md`.
  Some configs have zero retained windows for some subjects, so do
  retention-aware train-CV checks before training.
- Retention eligibility check found zero configs where all train/test subjects
  retain at least one window. Do not start model training until the user
  approves how to handle QC-failed subjects/configs.

In progress / exploratory only after no-drop policy reset:

- Formal expanded GB3 exploratory drop/recdrop grid is complete at 36 train-CV rows. Top train-CV candidate is `w40_s20/chcum60min10/bandk3/recdrop5`, CV balanced accuracy 0.8167, CV std 0.0861.
- Formal expanded all6 exploratory drop/recdrop grid is complete at 36 train-CV rows. Three rows tie at CV balanced accuracy 0.8256; lower CV std favors `w40_s20/chcum60min10/bandk3/recdrop5`, CV std 0.0920.
- Expanded all6 top ensembles are RF-heavy; report this as a model-family behavior rather than forcing family diversity after selection.
- Formal original GB3 exploratory drop grid is complete at 36 train-CV rows. Top train-CV candidate is `w60_s60/chcum60min10/bandk4/drop4`, CV balanced accuracy 0.8767, CV std 0.0429.
- Formal original all6 exploratory drop grid is complete at 36 train-CV rows. Top train-CV candidate is `w60_s60/chcum60min10/bandk3/drop4`, CV balanced accuracy 0.8633, CV std 0.0371.

If the user says "진행시켜", next session should:

1. Read `reports/next_week_scaling_to_training_runbook.md`.
2. Review `reports/payload_outlier_audit_trainfit/outlier_audit_summary.md`.
3. User decision needed: handle subjects/configs with zero retained windows
   after `robust_window_qc_standard` (subject exclusion, looser QC rebuild, or
   standard-QC-as-sensitivity).
4. Run retention/stability diagnostics using train-CV only, with held-out test
   still blind.
5. Rerun alignment checks, then start formal model-wise train-CV only after the
   preprocessing artifact paths are recorded.

Do not:

- Use held-out test results for tuning or debugging.
- Delete/move markdown or result files while a batch is running.
- Treat any saved track winner as final until it is reproduced under the
  no-channel-drop primary policy and the user approves freeze/final-test
  evaluation.
- Do not treat saved drop/recdrop winners as primary evidence; they are exploratory
  sensitivity diagnostics after the no-drop primary policy reset.
- Do not run formal training before scaling diagnostics and plan alignment are
  complete.
- Do not remove/clamp/exclude outlier subjects/channels/samples without explicit
  user approval.
