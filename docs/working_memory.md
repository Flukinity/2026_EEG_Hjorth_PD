# Working Memory

## Current Phase

Formal drop/recdrop train-CV grids are exploratory after the no-channel-drop
primary policy reset. The expanded GB3 primary no-drop train-CV grid is now
complete. Held-out final test must remain skipped until model selection is
explicitly frozen under the revised primary policy.

## Current Task

Review the expanded GB3 primary no-drop train-CV grid and decide the next
train-CV-only step.

## Active Files / Modules

- `scripts/run_formal_expanded_gb3_grid.py`
- `scripts/run_formal_expanded_all6_grid.py`
- `scripts/run_drop_mode_comparison.py`
- `scripts/run_gbdt_search_space_sensitivity.py`
- `scripts/run_primary_no_drop_grid.py`
- `reports/pipeline_policy_alignment_check.md`
- `reports/primary_nodrop_expanded_gb3_grid_summary.md`
- `reports/primary_nodrop_expanded_gb3_grid_results.csv`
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
- User approved bounded policies for exact channel threshold, band count, gates, ensemble size, and all6 no-cap framing.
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

## Next Actions

1. Review `reports/primary_nodrop_expanded_gb3_grid_summary.md`.
2. Choose the next train-CV-only step for expanded GB3: near-tie/stability
   check, bounded_mild sensitivity, or all6 no-drop grid.
3. Do not run held-out final test until the full model-selection path is frozen.

## Constraints To Remember

- Do not use final test for tuning, selection, feature engineering, threshold choice, or debugging.
- Do not delete, move, rename, or merge markdown/result files without explicit user approval.
- Treat `codex_prompt_eeg_gsp_extension.md` and `eeg_gsp_ad_pd_literature_pack.md` as future-use GSP extension references.
