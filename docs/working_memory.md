# Working Memory

## Current Phase

Formal drop/recdrop train-CV grids are exploratory after the no-channel-drop
primary policy reset. The expanded GB3 primary no-drop train-CV grid and
near-tie seed stability check are now complete. Held-out final test must remain
skipped until model selection is explicitly frozen under the revised primary
policy.

## Current Task

Pause before more training and finish policy/document alignment. Legacy
group-based `GB3`/`all6` outputs are intermediate exploration; final planning
uses model-wise pipeline selection for each pre-specified classifier and
dataset condition.

## Active Files / Modules

- `scripts/run_formal_expanded_gb3_grid.py`
- `scripts/run_formal_expanded_all6_grid.py`
- `scripts/run_drop_mode_comparison.py`
- `scripts/run_gbdt_search_space_sensitivity.py`
- `scripts/run_primary_no_drop_grid.py`
- `reports/pipeline_policy_alignment_check.md`
- `reports/primary_nodrop_expanded_gb3_grid_summary.md`
- `reports/primary_nodrop_expanded_gb3_grid_results.csv`
- `reports/primary_nodrop_expanded_gb3_stability_summary.md`
- `reports/primary_nodrop_expanded_gb3_stability_summary.csv`
- `reports/primary_nodrop_expanded_gb3_stability_results.csv`
- `reports/primary_nodrop_expanded_gb3_bounded_mild_sensitivity.md`
- `reports/primary_nodrop_expanded_gb3_bounded_mild_sensitivity.csv`
- `reports/primary_nodrop_expanded_all6_grid_summary.md`
- `reports/primary_nodrop_expanded_all6_grid_summary.csv`
- `reports/primary_nodrop_expanded_all6_grid_results.csv`
- `reports/primary_nodrop_expanded_all6_toprow_stability_summary.md`
- `reports/primary_nodrop_expanded_all6_toprow_stability_summary.csv`
- `reports/primary_nodrop_expanded_all6_toprow_stability_results.csv`
- `reports/primary_nodrop_expanded_all6_top_neartie_stability_summary.md`
- `reports/primary_nodrop_expanded_all6_top_neartie_stability_summary.csv`
- `reports/primary_nodrop_expanded_all6_top_neartie_stability_results.csv`
- `reports/primary_nodrop_orig_gb3_grid_summary.md`
- `reports/primary_nodrop_orig_gb3_top_neartie_stability_summary.md`
- `reports/primary_nodrop_orig_gb3_current_vs_bounded_stability_summary.md`
- `reports/primary_nodrop_orig_all6_grid_summary.md`
- `reports/primary_nodrop_orig_all6_top_neartie_stability_summary.md`
- `data/processed/drop_compare_summary_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_formal_balacc_*.csv`
- `data/processed/drop_compare_summary_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_formal_all6_balacc_*.csv`
- `reports/formal_expanded_gb3_grid_handoff.md`
- `reports/formal_expanded_gb3_grid_results.csv`
- `reports/formal_expanded_gb3_sensitivity_check.md`
- `reports/formal_expanded_all6_grid_summary.md`
- `reports/formal_expanded_all6_grid_results.csv`
- `reports/formal_orig_gb3_grid_summary.md`
- `reports/formal_orig_gb3_grid_results.csv`
- `reports/formal_orig_all6_grid_summary.md`
- `reports/formal_orig_all6_grid_results.csv`
- `reports/formal_four_track_train_cv_summary.md`
- `reports/md_policy_alignment_check_2026_06_10.md`
- `reports/next_week_scaling_to_training_runbook.md`

## Open Questions

- Formal expanded/original train-CV grids used drop/recdrop combinations and
  are now exploratory sensitivity diagnostics, not primary freeze evidence.
- Direct channel-drop execution is now guarded: non-empty `drop*`/`recdrop*`
  modes require `--allow-channel-drop-sensitivity`, and the GBDT sensitivity
  wrapper requires `--allow-exploratory-drop`.
- Legacy scripts that directly evaluate the held-out final test now require
  `--allow-final-test`: `rerun_manual_band_k_from_auto.py` and
  `evaluate_saved_ensemble_variants.py`. Legacy wrappers
  `run_candidate_stability.py` and `run_all6_candidate_tuning.py` are guarded
  the same way.
- Alignment check saved at `reports/pipeline_policy_alignment_check.md`.
- Formal expanded GB3 drop/recdrop grid has 36 train-CV rows across the planned window/channel/band/drop combinations.
- Exploratory drop-based top train-CV candidate: `w40_s20/chcum60min10/bandk3/recdrop5`, CV balanced accuracy 0.8167, CV std 0.0861.
- Multiplicative sensitivity favors the same broad upstream family (`w40_s20/chcum60min10`) but ranks `bandk4/recdrop7` first and the primary winner fourth.
- Expanded all6 grid completed 36 rows. Three rows tie at CV balanced accuracy 0.8256; lower CV std favors `w40_s20/chcum60min10/bandk3/recdrop5`.
- Expanded all6 produced RF-heavy ensembles and 13 ineligible rows where no candidates passed the pre-specified gates.
- Original GB3 exploratory drop-based grid completed 36 rows. Top train-CV candidate is `w60_s60/chcum60min10/bandk4/drop4`, CV balanced accuracy 0.8767, CV std 0.0429.
- Original GB3 exploratory top score is high on a smaller dataset; do not treat it as primary evidence.
- Original all6 exploratory drop-based grid completed 36 rows. Top train-CV candidate is `w60_s60/chcum60min10/bandk3/drop4`, CV balanced accuracy 0.8633, CV std 0.0371.
- Original all6 top row is a single-model `CatBoost` ensemble under the no-cap all6 policy; report this as a policy outcome rather than forcing model-family diversity after selection.
- Four-track summary saved at `reports/formal_four_track_train_cv_summary.md`; no held-out final test result was used.
- Targeted n=50 search-budget sensitivity completed at the provisional winner settings; summary saved at `reports/search_budget_sensitivity_n50.md`.
- n=50 did not change expanded GB3, expanded all6, or original GB3 winners; original all6 decreased from CV BA 0.8633 to 0.8467.
- GBDT search-space sensitivity was paused before completion. A reference check and proposed bounded mild search space are saved at `reports/gbdt_search_space_reference_check.md`.
- Broader guideline audit added at `reports/experiment_design_guideline_audit.md`; it lists heuristic design choices that need documentation or sensitivity checks before more training.
- User previously approved bounded policies for exact channel threshold, band
  count, gates, and ensemble size. Legacy all6 no-cap framing is superseded by
  model-wise pipeline selection.
- After harmonization discussion, primary pipeline should move away from adversarial recursive channel drop. Use no-channel-drop primary with standardization/harmonization + site-aware validation; keep recdrop only as exploratory sensitivity/diagnostic.
- No 0.3-40 Hz processed artifact is currently present; cutoff sensitivity would require a separate artifact-building stage.
- EPS figure copies are in `reports/report_figures_eps/` but are not yet tracked.
- Markdown cleanup is only at candidate-classification stage until the user approves deletion/move/merge.
- Expanded GB3 primary no-drop grid completed 12 train-CV rows with no held-out
  final test. Best completed rows tie at ensemble CV balanced accuracy 0.7956.
  Top rows include `w30_s15/chcum60min10/bandk4`,
  `w40_s20/chcum60min10/bandk3`, and `w30_s15/chcum60min10/bandk3`.
  One row (`w60_s60/chcum60min10/bandk4`) was ineligible because no candidate
  passed gates.
- Expanded GB3 primary no-drop near-tie stability checked seeds 42/123/2026
  for `w30_s15` and `w40_s20` with `chcum60min10` and `bandk3`/`bandk4`.
  `w40_s20/chcum60min10/bandk3` had the highest mean CV balanced accuracy
  (0.8022), while `w30_s15/chcum60min10/bandk3` was perfectly seed-invariant
  at 0.7956 across the three seeds. Held-out final test was skipped.
- Expanded GB3 bounded_mild sensitivity at
  `w40_s20/chcum60min10/bandk3` completed with CV balanced accuracy 0.7856,
  lower than the current profile seed42 result of 0.7956. Held-out final test
  was skipped.
- Expanded all6 primary no-drop grid completed 12 rows with no held-out final
  test. 9 rows completed and 3 were ineligible. Best train-CV row:
  `w40_s20/chcum80min10/bandk4`, CV balanced accuracy 0.8167, CV std 0.0905.
  Top rows remain RF-heavy under the no-cap all6 policy.
- Expanded all6 top-row seed stability checked seeds 42/123/2026 for
  `w40_s20/chcum80min10/bandk4`. Mean CV balanced accuracy was 0.8093, seed SD
  0.0119, min/max 0.7956/0.8167. The row remains RF-heavy across seeds.
- Expanded all6 near-tie seed stability also checked `w40_s20/chcum80min10/bandk3`.
  `bandk4` and `bandk3` were nearly identical by seed-mean CV BA:
  0.8093 vs 0.8089, respectively. Both remain RF-heavy.
- Original GB3 no-drop grid and stability are complete. Current-profile
  seed42 top `w60_s60/chcum60min10/bandk4` was not stable; the current-profile
  stable row was `w40_s20/chcum60min10/bandk3` with mean CV BA 0.8567 and seed
  SD 0.0000. `bounded_mild` improved that fixed row to mean CV BA 0.8678.
- Original all6 no-drop grid and top/near-tie stability are complete. Top row
  `w60_s60/chcum60min10/bandk4` had mean CV BA 0.8656, seed SD 0.0096, and
  RF-heavy ensembles.
- Markdown policy alignment check completed at
  `reports/md_policy_alignment_check_2026_06_10.md`. Central docs now mark
  site-wise scaling as transductive sensitivity, train-fitted scaling as the
  preferred primary direction pending diagnostics, recursive channel drop as
  exploratory sensitivity, and legacy GB3/all6 plans as historical/intermediate.
- Next-week runbook saved at
  `reports/next_week_scaling_to_training_runbook.md`. If the user says
  "진행시켜", start there and proceed from scaling diagnostics to plan
  finalization, pipeline updates, alignment checks, and formal train-CV only
  after those gates are passed.
- Scaling diagnostics were generated in `reports/scaling_diagnostics/`.
  Result: current saved original/expanded payloads are already site-wise scaled
  and should remain transductive sensitivity; formal primary needs train-fitted
  robust-scaling payloads rebuilt from unscaled filtered signals.
- Added `scripts/diagnose_scaling_protocols.py` and
  `scripts/rebuild_trainfit_scaling_payload.py`. The trainfit builder supports
  original/expanded datasets and global/channel scaler scopes, with dry-run and
  overwrite guard. It now stores `filtered_unscaled` pre-scaling diagnostics in
  scaler fit provenance.
- Built four train-fitted 0.3-30 Hz payload variants: original/global,
  original/channel, expanded/global, expanded/channel. Diagnostics saved under
  `reports/scaling_diagnostics_trainfit_payloads/`.
- Added and ran `scripts/audit_payload_outliers.py`. Outlier audit saved under
  `reports/payload_outlier_audit_trainfit/`. Central unit-aligned distributions
  look much closer after 10^6 correction and filtering, but large subject/channel
  outliers remain: original train `train_039`/`ft9`, original train
  `train_018`/`ft10`, expanded train `PD1391`/fronto-central channels, and
  expanded test `907_1_PD_REST`/`T7` are prominent examples. No exclusions or
  clipping were applied.
- Added leakage-safe Hjorth QC scaffold for the intended preprocessing policy:
  `configs/preprocessing_hjorth_qc.yaml`,
  `src/eeg_pd_hjorth/preprocessing/`,
  `src/eeg_pd_hjorth/pipelines/hjorth_qc_pipeline.py`,
  `src/eeg_pd_hjorth/reports/qc_reports.py`, and synthetic tests. This is not
  yet wired into formal feature DB rebuilding or model training.
- Added citation-ready QC rationale files:
  `reports/methods_hjorth_qc_rationale.md`,
  `reports/preprocessing_audit/hjorth_qc_citation_map.md`,
  `reports/preprocessing_audit/leakage_audit_checklist.md`,
  `reports/preprocessing_audit/qc_reporting_template.md`, and
  `reports/references_hjorth_qc.bib`.
- Applied evidence-expansion-aware pipeline revision. New repo-local policy and
  logs: `reports/literature_search_expansion_policy.md`,
  `reports/evidence_graded_pipeline_decision_table.md`, and
  `reports/literature_search_logs/`.
- Code now supports `gate_ba_parsimony` candidate selection and
  `literature_bounded` as a parameter-profile name. This does not yet change
  formal runner defaults.
- Applied `artifact_qc_candidate_policy.md`. Config and code now support
  `robust_quantile_mad` with standard branch values:
  within-window quantile 0.995, train-tail quantile 0.990, scaled MAD z 4.0,
  bad-channel fraction to reject window 0.20, subject-channel bad-window
  fraction 0.30, min retained windows 3, and min retained fraction 0.50.
  Mild, strict, and minimal-no-extra-QC branches are documented.
- User approved `robust_window_qc_standard` as the primary artifact-QC branch
  on 2026-06-13. Minimal/no-extra-QC, mild, and strict branches remain
  sensitivity/diagnostic candidates.
- `scripts/build_unified_features_from_payload.py` now has optional
  `--artifact-qc-mode robust_window_qc_standard`, fits QC thresholds on train
  windows only, applies the same retained-window mask to all 2-Hz bands, and
  writes QC CSV/JSON reports. Synthetic smoke build passed.
- Added `reports/md_policy_alignment_check_2026_06_13.md`,
  `docs/repository_index.md`, and
  `reports/julia_python_bilingual_preprocessing_plan.md`.
- Julia/Python bilingual preprocessing remains planning-only. Do not implement
  it until the current Python/QC scaffold is committed and parity criteria are
  explicit.
- Added `docs/julia_workflow_memory.md` so future sessions can reuse the Julia
  workflow boundaries and validation checklist without re-deriving them.
- Installed Julia via Homebrew cask and verified `julia version 1.12.6`.
  `scripts/check_julia_hjorth_parity.py` passed on synthetic data with
  max absolute difference `1.110e-15` versus Python Hjorth reference.
- Added and ran `scripts/check_julia_real_recording_smoke.py` on
  `data/interim/raw/PD1811.vhdr`: 8 channels, 5000 samples, fs=500,
  feature shape `(17, 24)`, max absolute difference `6.548e-11`.
- Added experimental `--hjorth-backend julia` to
  `scripts/build_unified_features_from_payload.py`. Tiny feature-builder smoke
  showed Python backend and Julia backend feature DB arrays matched exactly
  (`max_abs_diff=0.000e+00`).
- Tiny feature-builder smoke with `robust_window_qc_standard` also passed:
  Python and Julia Hjorth backends matched exactly after QC retained-window
  masking, and rejected-window reports matched.
- Added `scripts/check_julia_real_payload_backend_smoke.py` and ran it on real
  BrainVision recordings. It creates a tiny real payload, runs Python/Julia
  feature-builder backends with primary QC, and matched exactly
  (`max_abs_diff=0.000e+00`). The smoke exposed a repeated 0-2 Hz filter
  float32 overflow warning that needs inspection before formal rebuild. Its
  one-subject QC retention pattern is not scientifically interpretable.
- Added `scripts/diagnose_feature_filter_overflow.py`. On three real
  recordings and 0-10 Hz 2-Hz bins, direct-form Cheby2/filtfilt had nonfinite
  values and float32 overflow risk only in 0-2 Hz (`worst_direct_abs_max`
  about `5.44e306`), while equivalent SOS filtering had no nonfinite rows and
  `worst_sos_abs_max` about `368.65`.
- User approved switching the Cheby2 feature-filter implementation from
  direct-form `filtfilt` to SOS `sosfiltfilt`. The filter specification
  remains Cheby2/order=4/rs=40; only the numerical implementation changed.
  Real-payload Python/Julia backend smoke passed after the switch with no
  feature-filter overflow warning and `max_abs_diff=0.000e+00`.
- Formal primary-QC SOS feature DB rebuilds completed for four train-fitted
  payloads: paper/global, paper/channel, expanded/global, expanded/channel.
  Output feature DBs are in `data/processed/*primaryqc_sos.pkl`; QC reports are
  under `reports/qc/` and are large (~1.2GB, not committed). Retention summary
  saved to `reports/preprocessing_audit/primaryqc_sos_feature_db_retention_summary.*`.
  Some configs have zero retained windows for some subjects, especially
  expanded longer-window configs, so run retention-aware train-CV/selection
  checks before model training.
- Retention eligibility check found no config in any of the four feature DBs
  where every train/test subject has at least one retained window. This creates
  a human-controlled preprocessing/evaluation decision: define QC-failed
  subject handling, loosen/sensitize QC, or use a no-extra-QC primary branch.
  Do not start model training until the user approves the handling rule.

## Next Actions

1. Commit the feature rebuild retention summary and memory update; do not
   commit `reports/qc/` unless explicitly requested.
2. Ask the user to choose the QC-failed subject handling policy before model
   training. Options include pre-specified subject exclusion, loosening QC and
   rebuilding, or making standard QC sensitivity-only.
3. After approval, run train-CV-only retention/stability diagnostics and re-run
   alignment checks before formal model-wise train-CV.

## Constraints To Remember

- Do not use final test for tuning, selection, feature engineering, threshold choice, or debugging.
- Do not delete, move, rename, or merge markdown/result files without explicit user approval.
- Treat `codex_prompt_eeg_gsp_extension.md` and `eeg_gsp_ad_pd_literature_pack.md` as future-use GSP extension references.
- Do not run capped/diversity sensitivity unless the user re-approves it; model-family caps were dropped as insufficiently standard.
- Do not remove, clamp, or exclude outlier subjects/channels/samples without
  explicit approval because that changes preprocessing/data inclusion logic.
- Include ExtraTrees in the model-wise primary list, interpreted with RF as the
  bagged/randomized tree family.
- KNN/GaussianNB should use bounded train-CV feature-setting grids, not native
  channel/band importance extraction.
- Cross-model ensemble is secondary/sensitivity only after per-model candidates
  are frozen.
- Native-compatible model-wise runs now default to `--windows auto`, meaning
  Step1 searches all window/step configs in the feature DB. Manual window
  overrides are sensitivity/debugging only.
