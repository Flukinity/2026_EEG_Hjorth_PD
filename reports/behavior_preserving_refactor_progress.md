# Behavior-Preserving Refactor Progress

## 2026-06-01 Batch 1

### Scope

Started with validation infrastructure and low-risk helper extraction only.

### Changes

- Added `reports/behavior_preserving_refactor_plan.md`.
- Added `scripts/compare_refactor_outputs.py` for read-only CSV/JSON/PKL comparison.
- Refactored `scripts/evaluate_saved_ensemble_variants.py` to extract ensemble variant constants and `build_default_variants()`.
- Refactored `scripts/check_pipeline_sanity.py` to separate config-template checks from general path checks.

### Behavior-Preservation Notes

- No preprocessing, feature extraction, split, balancing, model, threshold, voting, or metric logic was changed.
- The `evaluate_saved_ensemble_variants.py` variant list remains:
  - `ens3_nocap_majority`
  - `ens3_cap2_majority`
  - `ens4_nocap_majority`
  - `ens4_cap2_majority`
  - `ens5_nocap_majority`
  - `ens5_cap2_majority`
  - `ens6_nocap_majority`
  - `ens6_cap2_majority`
  - `ens7_nocap_majority`
  - `ens7_cap2_majority`

### Checks

- `.venv/bin/python -m py_compile scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `.venv/bin/python scripts/compare_refactor_outputs.py <same CSV> <same CSV>`
- `.venv/bin/python scripts/compare_refactor_outputs.py <same JSON> <same JSON>`
- `.venv/bin/python scripts/check_pipeline_sanity.py`

## 2026-06-01 Batch 2

### Scope

Selected an executable before/after comparison target and made the evaluator write to a separate output tag.

### Changes

- Added `--output-tag` to `scripts/evaluate_saved_ensemble_variants.py`.
- Documented the first before/after target in `reports/behavior_preserving_refactor_plan.md`.

### Behavior-Preservation Notes

- Default behavior is unchanged because `--output-tag` defaults to empty and falls back to `--tag`.
- Existing baseline outputs are not overwritten when `--output-tag` is provided.

### Planned Comparison Command

```bash
.venv/bin/python scripts/evaluate_saved_ensemble_variants.py \
  --tag 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42 \
  --output-tag 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42_refactorcheck \
  --feature-tag 0p3_30hz_0_30hz_drop7_all6_auto \
  --config w60_s30 \
  --early 45
```

### Completed Comparison

- Ran the planned command with output tag `0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42_refactorcheck`.
- Compared baseline and refactorcheck summary CSVs.
- Compared all per-variant files for:
  - `step4_ensemble_candidates`
  - `step4_ensemble_threshold_cv`
  - `test_subject_predictions`
  - `test_threshold_sensitivity`

### Result

- All comparisons passed.
- This confirms that the `evaluate_saved_ensemble_variants.py` helper extraction and `--output-tag` addition preserved outputs for the selected validation target.

### Next Safe Target

- Continue with report/inspection scripts only:
  - `scripts/build_report_docx.py`
  - `scripts/make_report_figures.py`
  - `scripts/inventory_raw_data.py`
  - `scripts/audit_raw_payload.py`

Avoid `scripts/run_drop_mode_comparison.py` until a concrete before/after comparison target is selected.

## 2026-06-01 Batch 3

### Scope

Cleaned duplicated orchestration helpers in candidate-grid scripts.

### Changes

- Added `scripts/run_grid_helpers.py`.
- Updated `scripts/run_candidate_stability.py` to use shared helpers for integer-grid parsing, banner output, summary annotation, and sorting.
- Updated `scripts/run_all6_candidate_tuning.py` to use the same helpers.

### Behavior-Preservation Notes

- Subprocess command arguments are unchanged.
- Summary output filenames are unchanged.
- Sort columns are unchanged.
- No tuning run was launched for this batch.

### Checks

- `.venv/bin/python -m py_compile scripts/run_grid_helpers.py scripts/run_candidate_stability.py scripts/run_all6_candidate_tuning.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `run_grid_helpers.parse_ints()` smoke check.
- `.venv/bin/python scripts/check_pipeline_sanity.py`

## 2026-06-01 Batch 4

### Scope

Consolidated direct-script import path setup.

### Changes

- Added `scripts/script_bootstrap.py`.
- Updated read-only and orchestration scripts to call `add_project_paths(__file__)` instead of manually editing `sys.path`.

### Behavior-Preservation Notes

- This changes only import bootstrap behavior for direct script execution.
- Scientific logic and command arguments are unchanged.

### Checks

- `.venv/bin/python -m py_compile scripts/script_bootstrap.py scripts/audit_raw_payload.py scripts/inventory_raw_data.py scripts/upgrade_payload_schema.py scripts/check_pipeline_sanity.py scripts/evaluate_saved_ensemble_variants.py scripts/run_grid_helpers.py scripts/run_candidate_stability.py scripts/run_all6_candidate_tuning.py scripts/compare_refactor_outputs.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `--help` smoke checks for `inventory_raw_data.py`, `audit_raw_payload.py`, `upgrade_payload_schema.py`, and `evaluate_saved_ensemble_variants.py`.

## 2026-06-01 Batch 5

### Scope

Expanded structural sanity coverage for the new refactor files.

### Changes

- Updated `scripts/check_pipeline_sanity.py` to require:
  - `reports/behavior_preserving_refactor_plan.md`
  - `reports/behavior_preserving_refactor_progress.md`
  - `scripts/script_bootstrap.py`
  - `scripts/compare_refactor_outputs.py`
  - `scripts/run_grid_helpers.py`

### Behavior-Preservation Notes

- This is a read-only check expansion.
- No pipeline execution behavior changed.

### Checks

- `.venv/bin/python -m py_compile scripts/check_pipeline_sanity.py scripts/script_bootstrap.py scripts/compare_refactor_outputs.py scripts/run_grid_helpers.py scripts/evaluate_saved_ensemble_variants.py scripts/run_candidate_stability.py scripts/run_all6_candidate_tuning.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`

## 2026-06-01 Batch 6

### Scope

Applied import-bootstrap helper to the main comparison runner and manual band-k rerunner without touching pipeline logic.

### Changes

- Updated `scripts/run_drop_mode_comparison.py` to use `add_project_paths(__file__)`.
- Updated `scripts/rerun_manual_band_k_from_auto.py` to use `add_project_paths(__file__)`.

### Behavior-Preservation Notes

- Only direct-script import path setup changed.
- No defaults, arguments, selection logic, preprocessing, feature extraction, model fitting, metrics, or output writing behavior changed.

### Checks

- `.venv/bin/python -m py_compile scripts/script_bootstrap.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/run_grid_helpers.py scripts/run_candidate_stability.py scripts/run_all6_candidate_tuning.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `--help` smoke checks for `run_drop_mode_comparison.py` and `rerun_manual_band_k_from_auto.py`.
- Re-ran the saved-output comparison target with output tag `0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42_refactorcheck2`.
- Compared baseline vs refactorcheck2 summary CSV.
- Compared all per-variant candidate, threshold, prediction, and threshold-sensitivity CSVs.

### Result

- All comparisons passed.

## 2026-06-01 Batch 7

### Scope

Finished import-bootstrap consolidation in remaining direct-run scripts.

### Changes

- Updated these scripts to use `add_project_paths(__file__)`:
  - `scripts/build_unified_features_from_payload.py`
  - `scripts/rebuild_paper_payload.py`
  - `scripts/rebuild_expanded_iowa_train_payload.py`
  - `scripts/make_swapped_expanded_payload.py`
  - `scripts/feature_subset_sweep.py`

### Behavior-Preservation Notes

- Only import path setup changed.
- No preprocessing, feature extraction, split, balancing, model, metric, or output-writing logic was edited.

### Checks

- `.venv/bin/python -m py_compile scripts/script_bootstrap.py scripts/build_unified_features_from_payload.py scripts/rebuild_paper_payload.py scripts/rebuild_expanded_iowa_train_payload.py scripts/make_swapped_expanded_payload.py scripts/feature_subset_sweep.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py`
- `--help` smoke checks for `build_unified_features_from_payload.py`, `rebuild_paper_payload.py`, `make_swapped_expanded_payload.py`, `rebuild_expanded_iowa_train_payload.py`, and `feature_subset_sweep.py`.
- `.venv/bin/python scripts/check_pipeline_sanity.py`

### Notes

- `feature_subset_sweep.py --help` triggered a Matplotlib cache warning because the default user cache directory was not writable. This did not affect project outputs.

## 2026-06-01 Batch 8

### Scope

Started report figure script cleanup.

### Changes

- Added `MODEL_LABEL_MAP` and `format_model_list()` to `scripts/make_report_figures.py`.
- Replaced duplicated model-label formatting in Figure 5 and Figure 10 table generation.

### Behavior-Preservation Notes

- Formatting output should remain identical for the same model strings.
- Existing figure files were not regenerated in this batch to avoid overwriting report artifacts during code cleanup.

### Checks

- `.venv/bin/python -m py_compile scripts/make_report_figures.py scripts/rerun_manual_band_k_from_auto.py scripts/run_drop_mode_comparison.py scripts/run_grid_helpers.py scripts/check_pipeline_sanity.py`
- `make_report_figures.format_model_list()` smoke check.

## 2026-06-01 Batch 9

### Scope

Cleaned `scripts/rerun_manual_band_k_from_auto.py` without changing command behavior.

### Changes

- Reused `parse_list` from `run_drop_mode_comparison.py`.
- Reused `print_run_banner` from `run_grid_helpers.py`.
- Extracted `resolve_config_key()`.
- Added `SUMMARY_SORT_COLUMNS`.

### Behavior-Preservation Notes

- Config resolution sort keys are unchanged.
- Summary sort columns are unchanged.
- Subprocess/model/evaluation behavior is unchanged.

### Checks

- `.venv/bin/python -m py_compile scripts/make_report_figures.py scripts/rerun_manual_band_k_from_auto.py scripts/run_drop_mode_comparison.py scripts/run_grid_helpers.py scripts/check_pipeline_sanity.py`
- `.venv/bin/python scripts/rerun_manual_band_k_from_auto.py --help`
- `.venv/bin/python scripts/check_pipeline_sanity.py`

## 2026-06-01 Batch 10

### Scope

Started the smallest safe split from `scripts/run_drop_mode_comparison.py`.

### Changes

- Added `scripts/pipeline_tagging.py` for pure tag/config parsing helpers.
- Moved `format_seconds_for_key`, `make_config_key`, `parse_list`, `parse_manual_band_k`, `parse_config_overrides`, `parse_int_list`, and `experiment_tag` into the helper module.
- Updated `scripts/run_drop_mode_comparison.py`, `scripts/rerun_manual_band_k_from_auto.py`, and `scripts/build_unified_features_from_payload.py` to import those helpers.

### Behavior-Preservation Notes

- Helper bodies were copied without changing parsing, tag naming, or config-key formatting behavior.
- No preprocessing, feature extraction, split, balancing, model, metric, threshold, voting, or output semantics were edited.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/build_unified_features_from_payload.py scripts/make_report_figures.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `pipeline_tagging` parser/tag smoke check.
- `.venv/bin/python scripts/rerun_manual_band_k_from_auto.py --help`
- `.venv/bin/python scripts/check_pipeline_sanity.py`

### Notes

- Full saved-output refactor comparison was not rerun in this batch to keep the session within the requested scope and avoid extra runtime.

## 2026-06-01 Batch 11

### Scope

Continued the next small split from `scripts/run_drop_mode_comparison.py`.

### Changes

- Added `scripts/pipeline_io.py` for pickle IO and feature-layout helpers.
- Moved `load_pickle`, `save_pickle`, `infer_layout`, `band_names`, and `channel_names` into the helper module.
- Updated direct users to import these helpers from `pipeline_io`.

### Behavior-Preservation Notes

- Helper bodies were copied without changing pickle behavior, layout inference, band naming, or channel naming.
- No preprocessing, feature extraction, split, balancing, model, metric, threshold, voting, or output semantics were edited.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_io.py scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/build_unified_features_from_payload.py scripts/evaluate_saved_ensemble_variants.py scripts/make_report_figures.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `pipeline_io` pickle/layout smoke check.
- `.venv/bin/python scripts/evaluate_saved_ensemble_variants.py --help`
- `.venv/bin/python scripts/check_pipeline_sanity.py`

### Notes

- Full saved-output refactor comparison was run after Batch 10 and Batch 11:
  - `.venv/bin/python scripts/evaluate_saved_ensemble_variants.py --tag 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42 --output-tag 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42_refactorcheck3 --feature-tag 0p3_30hz_0_30hz_drop7_all6_auto --config w60_s30 --early 45`
  - Baseline vs `refactorcheck3` comparison passed for 41 saved CSV outputs.

## 2026-06-01 Batch 12

### Scope

Started feature-subset helper extraction from `scripts/run_drop_mode_comparison.py`.

### Changes

- Added `scripts/pipeline_features.py`.
- Moved `filter_by_channels`, `filter_feature_subset`, and `make_subject_table` into the helper module.
- Updated direct users to import feature-subset helpers from `pipeline_features`.

### Behavior-Preservation Notes

- Helper bodies were copied without changing reshape order, channel indexing, band indexing, subject aggregation, or NaN handling.
- `drop_channels_from_feature_db` was intentionally left in `run_drop_mode_comparison.py` for a later, separately validated batch.
- No preprocessing, feature extraction definition, split, balancing, model, metric, threshold, voting, or output semantics were edited.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_features.py scripts/pipeline_io.py scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `pipeline_features` reshape/subset smoke check.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `.venv/bin/python scripts/evaluate_saved_ensemble_variants.py --tag 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42 --output-tag 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42_refactorcheck4 --feature-tag 0p3_30hz_0_30hz_drop7_all6_auto --config w60_s30 --early 45`
- Baseline vs `refactorcheck4` comparison passed for 41 saved CSV outputs.

## 2026-06-01 Batch 13

### Scope

Finished feature-layout helper extraction from `scripts/run_drop_mode_comparison.py`.

### Changes

- Moved `drop_channels_from_feature_db` into `scripts/pipeline_features.py`.

### Behavior-Preservation Notes

- Function body was copied without changing drop-index sorting, keep-index order, common-channel update, reshape order, or split names.
- No preprocessing, feature extraction definition, split, balancing, model, metric, threshold, voting, or output semantics were edited.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_features.py scripts/pipeline_io.py scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `drop_channels_from_feature_db` reshape/drop smoke check.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

## 2026-06-01 Batch 28

### Scope

Moved the drop-mode comparison CLI parser out of `scripts/run_drop_mode_comparison.py`.

### Changes

- Added `scripts/pipeline_cli_args.py`.
- Moved the drop-mode comparison argument parser to `parse_drop_mode_comparison_args`.
- Updated `scripts/run_drop_mode_comparison.py` so it remains a thin CLI entry point.
- Updated `docs/script_map.md` and `scripts/check_pipeline_sanity.py` to include the new helper module.

### Behavior-Preservation Notes

- Parser options, defaults, choices, help strings, and usage output were preserved.
- No experiment logic, preprocessing, feature extraction, label handling, split policy, model logic, metric definitions, threshold rule, or clinical assumptions were intentionally changed.

### Checks

- `.venv/bin/python scripts/run_drop_mode_comparison.py --help` before/after comparison with `diff -u`; no differences.
- `.venv/bin/python -m py_compile scripts/pipeline_cli_args.py scripts/run_drop_mode_comparison.py`
- `.venv/bin/python scripts/check_cli_help.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`

## 2026-06-02 Batch 39

### Scope

Extracted explicit payload filtering and scaling helpers.

### Changes

- Added `scripts/payload_signal_processing.py`.
- Moved paper MNE FIR filtering into `mne_bandpass_filter_paper`.
- Moved expanded MNE FIR filtering into `mne_bandpass_filter_expanded`.
- Moved paper global site-wise robust scaling into `site_robust_scale_global`.
- Moved expanded channel-wise site robust scaling into `site_robust_scale_by_channel`.
- Added the helper module to lightweight sanity checks and `docs/script_map.md`.

### Behavior-Preservation Notes

- Paper and expanded filtering wrappers remain separate because their preprocessing differs:
  - paper uses `data.astype(np.float64)` and `fir_design="firwin"`;
  - expanded uses `np.nan_to_num(data.astype(np.float64))` and the previous MNE defaults.
- Global and channel-wise robust scaling remain separate explicit functions.
- Subject selection, label mapping, train/test direction, channel ordering, payload schema, feature extraction, model logic, metrics, and thresholds were not changed.

### Validation

- Rebuilt paper payload to temporary output:
  - `data/processed/_refactor_check_paper_raw_standardized_data_0p3_30.pkl`
  - Snapshot matched baseline exactly after excluding `payload_path`.
- Rebuilt expanded payload to temporary output:
  - `data/processed/_refactor_check_expanded_iowa_train_jim_test_raw_rebuilt_0p3_30.pkl`
  - Snapshot matched baseline within tolerance after excluding `payload_path` and `notes`.
  - Observed max absolute snapshot-stat difference: `1.52587890625e-05` at `/train/first_subject/max`.
  - The `notes` mismatch reflects the current rebuild script writing unit-scale notes while the existing canonical payload was created with an older note string.
- Deleted the temporary `.pkl` rebuild outputs after validation to recover disk space.
- Kept small JSON validation snapshots under `reports/payload_snapshots/`.

### Checks

- `.venv/bin/python -m py_compile scripts/payload_signal_processing.py scripts/rebuild_paper_payload.py scripts/rebuild_expanded_iowa_train_payload.py scripts/check_pipeline_sanity.py`
- `diff -u` before/after `--help` output for both rebuild scripts
- toy-array smoke check for both scaling helpers
- `.venv/bin/python scripts/check_cli_help.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`

## 2026-06-01 Batch 38

### Scope

Extracted expanded-payload subject and channel selection helpers.

### Changes

- Added `scripts/payload_expanded_selection.py`.
- Moved `get_balanced_subject_ids` and `common_valid_channels` out of `scripts/rebuild_expanded_iowa_train_payload.py`.
- Added the helper module to lightweight sanity checks and `docs/script_map.md`.

### Behavior-Preservation Notes

- Function bodies were copied without changing session matching, first-label selection, PD/control matching, `RandomState(seed)` balancing, metadata column exclusion, channel intersection, sorting, or return types.
- Site assembly, unit scaling, filtering, channel-wise robust scaling, payload creation, split direction, and output defaults were not changed.
- Full payload rebuild was not run in this batch.

### Checks

- `.venv/bin/python -m py_compile scripts/payload_expanded_selection.py scripts/rebuild_expanded_iowa_train_payload.py scripts/check_pipeline_sanity.py`
- `diff -u` before/after `--help` output for `rebuild_expanded_iowa_train_payload.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `.venv/bin/python scripts/check_cli_help.py`
- `git diff --check`

### Notes

- A direct `master_df.pkl` selection smoke check was started but stopped because loading the file was slower/heavier than expected for a lightweight refactor pass. No output files were written by that check.

## 2026-06-01 Batch 37

### Scope

Extracted paper MATLAB read/extract helpers.

### Changes

- Added `scripts/payload_paper_mat.py`.
- Moved `get_channel_names` and `extract_subjects` out of `scripts/rebuild_paper_payload.py`.
- Added the helper module to lightweight sanity checks and `docs/script_map.md`.

### Behavior-Preservation Notes

- Function bodies were copied without changing `pz` to `cpz` normalization, short-subject detection, condition label mapping, channel indexing, truncation to shortest channel length, dtype conversion, or return types.
- Filtering, scaling, payload creation, split direction, and output defaults were not changed.
- Full payload rebuild was not run in this batch.

### Checks

- `.venv/bin/python -m py_compile scripts/payload_paper_mat.py scripts/rebuild_paper_payload.py scripts/check_pipeline_sanity.py`
- `diff -u` before/after `--help` output for `rebuild_paper_payload.py`
- Channel-name smoke check for UNM OFF and Iowa MATLAB files
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `.venv/bin/python scripts/check_cli_help.py`

## 2026-06-01 Batch 36

### Scope

Extracted payload rebuild diagnostic summary helpers.

### Changes

- Added `scripts/payload_rebuild_helpers.py`.
- Moved `summarize_split` from `rebuild_paper_payload.py`.
- Moved `summarize_site_stage` from `rebuild_expanded_iowa_train_payload.py`.
- Added the helper module to lightweight sanity checks and `docs/script_map.md`.

### Behavior-Preservation Notes

- Only diagnostic summary/printing helpers were moved.
- Filtering, scaling, subject selection, label mapping, channel selection/order, split direction, payload schema, and output defaults were not changed.
- Rebuild scripts were not executed.

### Checks

- `.venv/bin/python -m py_compile scripts/payload_rebuild_helpers.py scripts/rebuild_paper_payload.py scripts/rebuild_expanded_iowa_train_payload.py scripts/check_pipeline_sanity.py`
- `diff -u` before/after `--help` output for `rebuild_paper_payload.py`
- `diff -u` before/after `--help` output for `rebuild_expanded_iowa_train_payload.py`
- `.venv/bin/python scripts/check_cli_help.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`

## 2026-06-01 Batch 35

### Scope

Started payload rebuild refactor preparation with read-only snapshot infrastructure.

### Changes

- Added `reports/payload_rebuild_refactor_plan.md`.
- Added `scripts/snapshot_raw_payload.py`.
- Added `parse_payload_snapshot_args` to `scripts/pipeline_cli_args.py`.
- Added the snapshot script to lightweight CLI/sanity checks and `docs/script_map.md`.
- Wrote baseline payload snapshots under `reports/payload_snapshots/`.

### Behavior-Preservation Notes

- No payload rebuild internals were changed.
- No preprocessing, filtering, scaling, subject selection, label mapping, split, feature extraction, model, metric, or threshold logic was changed.
- Snapshot generation is read-only with respect to payload inputs.

### Baseline Snapshots

- `reports/payload_snapshots/paper_raw_standardized_data_0p3_30.json`: train=54, test=28, channels=62.
- `reports/payload_snapshots/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30.json`: train=98, test=56, channels=59.
- `reports/payload_snapshots/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.json`: train=98, test=56, channels=59.

### Checks

- `.venv/bin/python -m py_compile scripts/snapshot_raw_payload.py scripts/pipeline_cli_args.py scripts/check_cli_help.py scripts/check_pipeline_sanity.py`
- `.venv/bin/python scripts/snapshot_raw_payload.py --help`
- `.venv/bin/python scripts/snapshot_raw_payload.py data/processed/paper_raw_standardized_data_0p3_30.pkl`
- `.venv/bin/python scripts/snapshot_raw_payload.py data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30.pkl`
- `.venv/bin/python scripts/snapshot_raw_payload.py data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl`
- `.venv/bin/python scripts/check_cli_help.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

## 2026-06-01 Batch 34

### Scope

Moved the last non-helper script argument parsers into the shared CLI helper.

### Changes

- Added parser helpers for `run_adversarial_channel_ranking.py` and `feature_subset_sweep.py`.
- Added `feature_subset_sweep.py` to `scripts/check_cli_help.py`.

### Behavior-Preservation Notes

- This is parser-only cleanup. Adversarial channel ranking, recursive drop behavior, feature-subset sweep logic, model choices, metrics, selection scores, file naming, and defaults were intentionally left unchanged.
- Before/after `--help` output was compared for both scripts.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_cli_args.py scripts/run_adversarial_channel_ranking.py scripts/feature_subset_sweep.py scripts/check_cli_help.py`
- `diff -u` before/after `--help` output for the two scripts
- `.venv/bin/python scripts/check_cli_help.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

## 2026-06-01 Batch 33

### Scope

Moved remaining small wrapper/check script argument parsing into the shared CLI helper.

### Changes

- Added parser helpers for `run_all6_candidate_tuning.py`, `run_candidate_stability.py`, and `compare_refactor_outputs.py`.
- Added `compare_refactor_outputs.py` to `scripts/check_cli_help.py`.

### Behavior-Preservation Notes

- This is parser-only cleanup. Candidate/stability orchestration commands, defaults, sort columns, summary filenames, subprocess calls, and refactor comparison logic were intentionally left unchanged.
- Before/after `--help` output was compared for all three scripts.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_cli_args.py scripts/run_all6_candidate_tuning.py scripts/run_candidate_stability.py scripts/compare_refactor_outputs.py scripts/check_cli_help.py`
- `diff -u` before/after `--help` output for the three scripts
- `.venv/bin/python scripts/check_cli_help.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

## 2026-06-01 Batch 32

### Scope

Moved small utility script argument parsing into the shared CLI helper.

### Changes

- Added parser helpers for `audit_raw_payload.py`, `inventory_raw_data.py`, and `build_unified_features_from_payload.py`.
- Added audit/inventory scripts to `scripts/check_cli_help.py`.

### Behavior-Preservation Notes

- This is parser-only cleanup. Raw inventory, payload audit, feature extraction, filtering, Hjorth computation, window/step grid, output filenames, and payload schema handling were intentionally left unchanged.
- Before/after `--help` output was compared for all three scripts.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_cli_args.py scripts/audit_raw_payload.py scripts/inventory_raw_data.py scripts/build_unified_features_from_payload.py scripts/check_cli_help.py`
- `diff -u` before/after `--help` output for the three scripts
- `.venv/bin/python scripts/check_cli_help.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

## 2026-06-01 Batch 31

### Scope

Moved saved-ensemble variant evaluation helpers out of `scripts/evaluate_saved_ensemble_variants.py`.

### Changes

- Added `scripts/pipeline_saved_ensemble_eval.py`.
- Moved candidate-parameter parsing, default variant construction, threshold sensitivity, and one-variant evaluation.
- Kept `scripts/evaluate_saved_ensemble_variants.py` as the CLI wrapper for argument parsing, candidate table loading, repeated variant execution, and summary output.
- Updated `docs/script_map.md` and `scripts/check_pipeline_sanity.py` to include the new helper module.

### Behavior-Preservation Notes

- Function bodies were copied without changing numpy-repr parsing, parameter rank layout, default ensemble-size range, model-family caps, threshold policy, feature subset indexing, ensemble selection, thresholding, final-test voting, threshold sensitivity output, filenames, or summary sort order.
- No preprocessing, feature extraction definition, label handling, split policy, model logic, metric definitions, threshold rule, or clinical assumptions were intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_saved_ensemble_eval.py scripts/evaluate_saved_ensemble_variants.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `.venv/bin/python scripts/check_cli_help.py`
- Reran saved ensemble evaluation with output tag `0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42_savedensemble_refactor_check`.
- Baseline `savedensemble_refactor_baseline` vs refactor-check `savedensemble_refactor_check` comparison passed for 41 saved CSV outputs.

## 2026-06-01 Batch 32

### Scope

Moved the saved-ensemble variant CLI parser into the shared CLI helper module.

### Changes

- Added `parse_saved_ensemble_eval_args` to `scripts/pipeline_cli_args.py`.
- Updated `scripts/evaluate_saved_ensemble_variants.py` to use the shared parser helper.

### Behavior-Preservation Notes

- Parser options, defaults, help strings, and usage output were preserved.
- No experiment logic, preprocessing, feature extraction, label handling, split policy, model logic, metric definitions, threshold rule, or clinical assumptions were intentionally changed.

### Checks

- `.venv/bin/python scripts/evaluate_saved_ensemble_variants.py --help` before/after comparison with `diff -u`; no differences.
- `.venv/bin/python -m py_compile scripts/pipeline_cli_args.py scripts/evaluate_saved_ensemble_variants.py`
- `.venv/bin/python scripts/check_cli_help.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`

## 2026-06-01 Batch 33

### Scope

Moved shared report plotting helpers out of `scripts/make_report_figures.py`.

### Changes

- Added `scripts/pipeline_report_plotting.py`.
- Moved percentage formatting, model-list formatting, table rendering, window/step heatmap rendering, and band-importance plotting.
- Updated `scripts/make_report_figures.py` to keep figure-specific data choices, captions, and report wording while importing shared plotting helpers.
- Updated `docs/script_map.md` and `scripts/check_pipeline_sanity.py` to include the new helper module.

### Behavior-Preservation Notes

- Plotting helper bodies were copied without changing figure sizes, DPI, colors, fonts, table layout, heatmap aggregation, band importance aggregation, output filenames, or caption text.
- No model results, preprocessing, feature extraction definition, label handling, split policy, model logic, metric definitions, threshold rule, or clinical assumptions were intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_report_plotting.py scripts/make_report_figures.py`
- `MPLCONFIGDIR=/private/tmp/matplotlib .venv/bin/python scripts/make_report_figures.py > reports/run_logs/make_report_figures_refactor_check.log 2>&1`
- SHA-256 snapshot comparison passed for 10 figure PNG files and `figure_captions.md`.

## 2026-06-01 Batch 34

### Scope

Moved report figure caption text out of `scripts/make_report_figures.py`.

### Changes

- Added `scripts/pipeline_report_captions.py`.
- Moved the `figure_captions.md` source text into `FIGURE_CAPTIONS_TEXT`.
- Updated `scripts/make_report_figures.py` so `write_caption_file` only writes the imported text.
- Updated `docs/script_map.md` and `scripts/check_pipeline_sanity.py` to include the new helper module.

### Behavior-Preservation Notes

- Caption text and output filename were preserved exactly.
- No figure data, model results, preprocessing, feature extraction definition, label handling, split policy, model logic, metric definitions, threshold rule, or clinical assumptions were intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_report_captions.py scripts/make_report_figures.py`
- `MPLCONFIGDIR=/private/tmp/matplotlib .venv/bin/python scripts/make_report_figures.py > reports/run_logs/make_report_figures_caption_refactor_check.log 2>&1`
- SHA-256 snapshot comparison passed for 10 figure PNG files and `figure_captions.md`.

## 2026-06-01 Batch 35

### Scope

Centralized runtime output setup and common warning filters.

### Changes

- Added `scripts/pipeline_runtime.py`.
- Moved common matplotlib cache/backend setup and warning filters into `configure_runtime`.
- Updated `scripts/run_drop_mode_comparison.py`, `scripts/rerun_manual_band_k_from_auto.py`, `scripts/evaluate_saved_ensemble_variants.py`, `scripts/run_adversarial_channel_ranking.py`, and `scripts/pipeline_report_plotting.py` to use the shared runtime setup.
- Updated `docs/script_map.md`, `scripts/check_pipeline_sanity.py`, and `reports/refactor_backlog.md`.

### Behavior-Preservation Notes

- This cleanup only centralizes runtime environment defaults and warning filters. It does not set joblib worker counts, change model parameters, change random seeds, change data loading, or change any output schema.
- No model results, preprocessing, feature extraction definition, label handling, split policy, model logic, metric definitions, threshold rule, or clinical assumptions were intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_runtime.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/run_adversarial_channel_ranking.py scripts/pipeline_report_plotting.py`
- `.venv/bin/python scripts/check_cli_help.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `MPLCONFIGDIR=/private/tmp/matplotlib .venv/bin/python scripts/make_report_figures.py > reports/run_logs/make_report_figures_runtime_cleanup_check.log 2>&1`
- SHA-256 snapshot comparison passed for 10 figure PNG files and `figure_captions.md`.

## 2026-06-01 Batch 31

### Scope

Strengthened lightweight refactor guard checks.

### Changes

- Added payload rebuild/schema scripts to `scripts/check_cli_help.py`.
- Added import checks for active `scripts/pipeline_*.py` helper modules in `scripts/check_pipeline_sanity.py`.
- Set `MPLCONFIGDIR` inside the sanity check to keep import-only checks quiet and writable.

### Behavior-Preservation Notes

- This only expands diagnostics. It does not run training or modify data, preprocessing, features, splits, model behavior, metrics, thresholds, or clinical assumptions.

### Checks

- `.venv/bin/python -m py_compile scripts/check_cli_help.py scripts/check_pipeline_sanity.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `.venv/bin/python scripts/check_cli_help.py`
- `git diff --check`

## 2026-06-01 Batch 30

### Scope

Moved payload rebuild script argument parsing into the shared CLI helper.

### Changes

- Added payload parser helpers to `scripts/pipeline_cli_args.py`.
- Updated `scripts/rebuild_paper_payload.py`, `scripts/rebuild_expanded_iowa_train_payload.py`, `scripts/make_swapped_expanded_payload.py`, and `scripts/upgrade_payload_schema.py` to call the shared parser helpers.

### Behavior-Preservation Notes

- This is parser-only cleanup. The payload construction, site scaling, filtering, label handling, split policy, schema upgrade logic, and output defaults were intentionally left unchanged.
- Before/after `--help` output was compared for all four payload scripts.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_cli_args.py scripts/rebuild_paper_payload.py scripts/rebuild_expanded_iowa_train_payload.py scripts/make_swapped_expanded_payload.py scripts/upgrade_payload_schema.py`
- `diff -u` before/after `--help` output for the four payload scripts
- `.venv/bin/python scripts/check_cli_help.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

## 2026-06-01 Batch 29

### Scope

Moved manual band-k rerun execution out of `scripts/rerun_manual_band_k_from_auto.py`.

### Changes

- Added `scripts/pipeline_manual_band_rerun.py`.
- Moved `resolve_config_key` and `run_one`.
- Kept `scripts/rerun_manual_band_k_from_auto.py` as the CLI wrapper for argument parsing, model-set activation, payload loading, repeated mode execution, and summary output.
- Updated `docs/script_map.md` and `scripts/check_pipeline_sanity.py` to include the new helper module.

### Behavior-Preservation Notes

- Function bodies were copied without changing config selection sorting, manual band-k parsing, selected channel reuse, selected band order, feature subset indexing, candidate evaluation, ensemble selection, thresholding, final-test voting, output filenames, or output schemas.
- No preprocessing, feature extraction definition, label handling, split policy, model logic, metric definitions, threshold rule, or clinical assumptions were intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_manual_band_rerun.py scripts/rerun_manual_band_k_from_auto.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `.venv/bin/python scripts/check_cli_help.py`
- Reran `scripts/rerun_manual_band_k_from_auto.py --output-run-tag manualk_refactor_check` with stdout/stderr redirected to `reports/run_logs/manualk_refactor_check.log`.
- Baseline `manualk_refactor_baseline` vs refactor-check `manualk_refactor_check` comparison passed for summary CSV, per-drop JSON files, selected channel/band pickles, sampled parameter pickles, candidate score CSVs, ensemble candidate CSVs, threshold CV CSVs, and subject prediction CSVs.

## 2026-06-01 Batch 30

### Scope

Moved the manual band-k rerun CLI parser into the shared CLI helper module.

### Changes

- Added `parse_manual_band_rerun_args` to `scripts/pipeline_cli_args.py`.
- Updated `scripts/rerun_manual_band_k_from_auto.py` to use the shared parser helper.

### Behavior-Preservation Notes

- Parser options, defaults, choices, help strings, and usage output were preserved.
- No experiment logic, preprocessing, feature extraction, label handling, split policy, model logic, metric definitions, threshold rule, or clinical assumptions were intentionally changed.

### Checks

- `.venv/bin/python scripts/rerun_manual_band_k_from_auto.py --help` before/after comparison with `diff -u`; no differences.
- `.venv/bin/python -m py_compile scripts/pipeline_cli_args.py scripts/rerun_manual_band_k_from_auto.py`
- `.venv/bin/python scripts/check_cli_help.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`

### Notes

- Full saved-output comparison was not rerun for this batch because the saved-ensemble evaluator does not call the drop-channel DB construction path. The moved function was validated with a direct shape/order smoke check.

## 2026-06-01 Batch 14

### Scope

Moved selection-rule helpers out of `scripts/run_drop_mode_comparison.py`.

### Changes

- Added `scripts/pipeline_selection.py`.
- Moved `select_channel_count`, `curve_elbow_count`, `second_derivative_elbow_count`, and `band_elbow_count`.

### Behavior-Preservation Notes

- Function bodies were copied without changing threshold clipping, tie behavior, elbow distance calculation, cumulative fallback, or min-count handling.
- No preprocessing, feature extraction definition, split, balancing, model, metric, threshold, voting, or output semantics were edited.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_selection.py scripts/pipeline_features.py scripts/pipeline_io.py scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `pipeline_selection` count/elbow smoke check.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

### Notes

- Full saved-output comparison was not rerun for this batch because saved-ensemble evaluation does not call channel/band selection-rule code. The moved functions were validated with direct count/elbow smoke checks.

## 2026-06-01 Batch 15

### Scope

Moved model-output inspection helper out of `scripts/run_drop_mode_comparison.py`.

### Changes

- Added `scripts/pipeline_model_helpers.py`.
- Moved `extract_feature_importance`.

### Behavior-Preservation Notes

- Function body was copied without changing pipeline unwrapping, tree-model importance handling, linear-model coefficient handling, or error behavior.
- Model definitions, hyperparameters, training, selection, metrics, thresholding, and voting were not edited.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_model_helpers.py scripts/pipeline_selection.py scripts/pipeline_features.py scripts/pipeline_io.py scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `pipeline_model_helpers` feature-importance smoke check.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

### Notes

- The first inline smoke command had a Python syntax error due to defining a class after semicolons; it did not execute project code. The corrected smoke check passed.

## 2026-06-01 Batch 16

### Scope

Moved relatively safe model registry helpers and started medium-risk helper extraction.

### Changes

- Added `scripts/pipeline_model_registry.py`.
- Moved `GB3_MODEL_TYPES`, `ALL6_MODEL_TYPES`, `ENABLED_MODEL_TYPES`, `set_enabled_models`, and `model_templates_for_importance`.
- Added `enabled_model_types()` so downstream code reads the current model-set state from the registry module.
- Moved `subject_vote` into `scripts/pipeline_model_helpers.py`.

### Behavior-Preservation Notes

- Model type lists, template definitions, random states, class weights, and model factory parameters were copied without intentional changes.
- `param_distributions` and ensemble family-cap iteration now call `enabled_model_types()` instead of reading a local global list; this preserves the prior stateful behavior after `set_enabled_models()`.
- No preprocessing, feature extraction definition, split, balancing, hyperparameter ranges, metric, threshold, or voting rule was intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_model_registry.py scripts/pipeline_model_helpers.py scripts/pipeline_selection.py scripts/pipeline_features.py scripts/pipeline_io.py scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `pipeline_model_registry` and `subject_vote` smoke check.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`
- `.venv/bin/python scripts/evaluate_saved_ensemble_variants.py --tag 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42 --output-tag 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42_refactorcheck5 --feature-tag 0p3_30hz_0_30hz_drop7_all6_auto --config w60_s30 --early 45`
- Baseline vs `refactorcheck5` comparison passed for 41 saved CSV outputs.

### Notes

- The registry smoke check emitted a Matplotlib cache-directory warning while importing project dependencies; this did not affect project outputs.

## 2026-06-01 Batch 17

### Scope

Started medium-risk orchestration extraction by moving only Step 1 window/step search.

### Changes

- Added `scripts/pipeline_window_search.py`.
- Moved `step1_window_search` out of `scripts/run_drop_mode_comparison.py`.

### Behavior-Preservation Notes

- Function body was copied without changing config iteration, subject aggregation option, group split setup, hard-voting rule, scoring equation, CSV output, or final sort order.
- No preprocessing, feature extraction definition, split policy, balancing, model hyperparameters, metric definitions, threshold rules, or voting semantics were intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_window_search.py scripts/pipeline_model_registry.py scripts/pipeline_model_helpers.py scripts/pipeline_selection.py scripts/pipeline_features.py scripts/pipeline_io.py scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `pipeline_window_search.step1_window_search` synthetic fixture smoke check with a dummy model factory.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

### Notes

- The first inline fixture command had a Python syntax error due to defining a class after semicolons; it did not execute project code. The corrected fixture smoke check passed.
- The fixture smoke check emitted a Matplotlib cache-directory warning while importing project dependencies; this did not affect project outputs.

## 2026-06-01 Batch 18

### Scope

Moved channel-importance calculation out of `scripts/run_drop_mode_comparison.py`.

### Changes

- Added `scripts/pipeline_importance.py`.
- Moved `channel_importance`.

### Behavior-Preservation Notes

- Function body was copied without changing feature layout inference, subject aggregation option, StratifiedGroupKFold setup, feature-importance summation over bands/channels, min-max normalization, channel selection, CSV output, or return values.
- `band_importance` remains in `scripts/run_drop_mode_comparison.py` for a separate batch.
- No preprocessing, feature extraction definition, split policy, balancing, model hyperparameters, metric definitions, threshold rules, or voting semantics were intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_importance.py scripts/pipeline_window_search.py scripts/pipeline_model_registry.py scripts/pipeline_model_helpers.py scripts/pipeline_selection.py scripts/pipeline_features.py scripts/pipeline_io.py scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `channel_importance` synthetic fixture smoke check with a dummy model factory.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

### Notes

- The fixture smoke check emitted a Matplotlib cache-directory warning while importing project dependencies; this did not affect project outputs.

## 2026-06-01 Batch 19

### Scope

Finished importance-step extraction by moving band-importance calculation.

### Changes

- Moved `band_importance` into `scripts/pipeline_importance.py`.
- Removed now-unused imports from `scripts/run_drop_mode_comparison.py`.

### Behavior-Preservation Notes

- Function body was copied without changing selected-channel filtering, subject aggregation option, StratifiedGroupKFold setup, subject-level validation voting, feature-importance summation over bands, accuracy weighting, elbow band selection, CSV output, or return values.
- No preprocessing, feature extraction definition, split policy, balancing, model hyperparameters, metric definitions, threshold rules, or voting semantics were intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_importance.py scripts/pipeline_window_search.py scripts/pipeline_model_registry.py scripts/pipeline_model_helpers.py scripts/pipeline_selection.py scripts/pipeline_features.py scripts/pipeline_io.py scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `band_importance` synthetic fixture smoke check with a dummy model factory.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

### Notes

- The fixture smoke check emitted a Matplotlib cache-directory warning while importing project dependencies; this did not affect project outputs.

## 2026-06-01 Batch 20

### Scope

Started high-risk model pipeline extraction with parameter distributions only.

### Changes

- Added `scripts/pipeline_params.py`.
- Moved `param_distributions` and `sample_params`.

### Behavior-Preservation Notes

- Function bodies were copied without changing any distribution ranges, profile names, model-type filtering, random seed offsets, or `ParameterSampler` order.
- No model fitting, candidate scoring, ensemble selection, thresholding, final test, preprocessing, feature extraction definition, split policy, or metric logic was intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_params.py scripts/pipeline_importance.py scripts/pipeline_window_search.py scripts/pipeline_model_registry.py scripts/pipeline_model_helpers.py scripts/pipeline_selection.py scripts/pipeline_features.py scripts/pipeline_io.py scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `pipeline_params` profile/model-set smoke check.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

### Notes

- The parameter smoke check emitted a Matplotlib cache-directory warning while importing project dependencies; this did not affect project outputs.

## 2026-06-01 Batch 21

### Scope

Moved model fitting/training helper out of `scripts/run_drop_mode_comparison.py`.

### Changes

- Added `scripts/pipeline_training.py`.
- Moved `fit_boosting_model`.

### Behavior-Preservation Notes

- Function body was copied without changing parameter cleanup, internal train/validation split, random states, early stopping, model constructors, RF/SVM/LogReg handling, or fallback behavior.
- No candidate scoring, ensemble selection, thresholding, final test, preprocessing, feature extraction definition, split policy, or metric logic was intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_training.py scripts/pipeline_params.py scripts/pipeline_importance.py scripts/pipeline_window_search.py scripts/pipeline_model_registry.py scripts/pipeline_model_helpers.py scripts/pipeline_selection.py scripts/pipeline_features.py scripts/pipeline_io.py scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `pipeline_training.fit_boosting_model` LogReg smoke check.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`
- `.venv/bin/python scripts/evaluate_saved_ensemble_variants.py --tag 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42 --output-tag 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42_refactorcheck6 --feature-tag 0p3_30hz_0_30hz_drop7_all6_auto --config w60_s30 --early 45`
- Baseline vs `refactorcheck6` comparison passed for 41 saved CSV outputs.

### Notes

- The smoke check emitted a Matplotlib cache-directory warning and a scikit-learn future warning for `penalty`; these did not affect project outputs.

## 2026-06-01 Batch 22

### Scope

Moved candidate evaluation out of `scripts/run_drop_mode_comparison.py`.

### Changes

- Added `scripts/pipeline_candidate_eval.py`.
- Moved `evaluate_candidates`.
- Updated `scripts/rerun_manual_band_k_from_auto.py` to import `evaluate_candidates` from the new helper module.

### Behavior-Preservation Notes

- Function body was copied without changing StratifiedKFold setup, segment concatenation, model fitting call, subject voting, score/gap calculation, sort order, CSV output, or return value.
- No parameter distributions, model fitting behavior, ensemble selection, thresholding, final test, preprocessing, feature extraction definition, split policy, or metric logic was intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_candidate_eval.py scripts/pipeline_training.py scripts/pipeline_params.py scripts/pipeline_importance.py scripts/pipeline_window_search.py scripts/pipeline_model_registry.py scripts/pipeline_model_helpers.py scripts/pipeline_selection.py scripts/pipeline_features.py scripts/pipeline_io.py scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `pipeline_candidate_eval.evaluate_candidates` synthetic fixture smoke check with monkeypatched model fitting.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

### Notes

- The fixture smoke check emitted a Matplotlib cache-directory warning while importing project dependencies; this did not affect project outputs.

## 2026-06-01 Batch 23

### Scope

Moved ensemble candidate selection and ensemble cross-validation out of `scripts/run_drop_mode_comparison.py`.

### Changes

- Added `scripts/pipeline_ensemble.py`.
- Moved `select_diverse_ensemble_candidates` and `ensemble_cv`.
- Updated saved-ensemble and manual-rerun scripts to import ensemble helpers from the new module.

### Behavior-Preservation Notes

- Function bodies were copied without changing family-cap behavior, pool relaxation, sort order, fold setup, model fitting call, vote aggregation, majority threshold, threshold sweep, CSV output, or return values.
- No parameter distributions, model fitting behavior, final test, preprocessing, feature extraction definition, split policy, or metric definitions were intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_ensemble.py scripts/pipeline_candidate_eval.py scripts/pipeline_training.py scripts/pipeline_params.py scripts/pipeline_importance.py scripts/pipeline_window_search.py scripts/pipeline_model_registry.py scripts/pipeline_model_helpers.py scripts/pipeline_selection.py scripts/pipeline_features.py scripts/pipeline_io.py scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `pipeline_ensemble` synthetic fixture smoke check with monkeypatched model fitting.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`
- `.venv/bin/python scripts/evaluate_saved_ensemble_variants.py --tag 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42 --output-tag 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42_refactorcheck7 --feature-tag 0p3_30hz_0_30hz_drop7_all6_auto --config w60_s30 --early 45`
- Baseline vs `refactorcheck7` comparison passed for 41 saved CSV outputs.

### Notes

- The smoke check and saved-output run emitted Matplotlib cache-directory warnings; these did not affect project outputs.

## 2026-06-01 Batch 24

### Scope

Moved final held-out test evaluation out of `scripts/run_drop_mode_comparison.py`.

### Changes

- Added `scripts/pipeline_final_eval.py`.
- Moved `final_test`.
- Updated saved-ensemble and manual-rerun scripts to import `final_test` from the new module.

### Behavior-Preservation Notes

- Function body was copied without changing feature subset layout, channel/band index lookup, train segment construction, model fitting call, subject vote aggregation, threshold rule, prediction table schema, classification report settings, CSV output, or return values.
- No parameter distributions, model fitting behavior, ensemble selection, preprocessing, feature extraction definition, split policy, or metric definitions were intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_final_eval.py scripts/pipeline_ensemble.py scripts/pipeline_candidate_eval.py scripts/pipeline_training.py scripts/pipeline_params.py scripts/pipeline_importance.py scripts/pipeline_window_search.py scripts/pipeline_model_registry.py scripts/pipeline_model_helpers.py scripts/pipeline_selection.py scripts/pipeline_features.py scripts/pipeline_io.py scripts/pipeline_tagging.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py scripts/compare_refactor_outputs.py`
- `pipeline_final_eval.final_test` synthetic fixture smoke check.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`
- `.venv/bin/python scripts/evaluate_saved_ensemble_variants.py --tag 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42 --output-tag 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42_refactorcheck8 --feature-tag 0p3_30hz_0_30hz_drop7_all6_auto --config w60_s30 --early 45`
- Baseline vs `refactorcheck8` comparison passed for 41 saved CSV outputs.

### Notes

- The saved-output run emitted sklearn feature-name warnings that were previously hidden indirectly by importing `run_drop_mode_comparison.py`; this is output noise from the refactor boundary, not a saved-result change.

## 2026-06-01 Batch 25

### Scope

Moved drop-mode experiment orchestration out of `scripts/run_drop_mode_comparison.py`.

### Changes

- Added `scripts/pipeline_drop_runner.py`.
- Moved `DROP_CHANNEL_PRESETS` and `run_one_drop_mode`.
- Kept `scripts/run_drop_mode_comparison.py` as the CLI wrapper containing `parse_args` and `main`.

### Behavior-Preservation Notes

- `run_one_drop_mode` was copied without changing drop presets, output filenames, window/step selection, channel/band selection, candidate evaluation, ensemble selection, final test evaluation, summary JSON schema, or printed status lines.
- No preprocessing, feature extraction definition, label handling, split policy, model logic, metric definitions, threshold rule, or clinical assumptions were intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_drop_runner.py scripts/run_drop_mode_comparison.py scripts/rerun_manual_band_k_from_auto.py scripts/evaluate_saved_ensemble_variants.py scripts/check_pipeline_sanity.py`
- `pipeline_drop_runner.run_one_drop_mode` synthetic fixture smoke check with monkeypatched heavy helpers.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

### Notes

- The synthetic smoke check emitted a Matplotlib cache-directory warning while importing project dependencies; this did not affect project outputs.

## 2026-06-01 Batch 27

### Scope

Added lightweight documentation and checks for the refactored script layout.

### Changes

- Added `docs/script_map.md` to document active script responsibilities.
- Added `reports/refactor_backlog.md` to collect safe cleanup candidates, behavior-sensitive candidates, and approval-required changes.
- Added `scripts/check_cli_help.py` to verify selected CLI scripts still expose usable `--help` output.
- Updated `scripts/check_pipeline_sanity.py` to require the new script-map, backlog, CLI-help check, and split pipeline modules.
- Updated `scripts/rerun_manual_band_k_from_auto.py` to import `sample_params` and `set_enabled_models` from their new helper modules instead of relying on the thin CLI wrapper.

### Behavior-Preservation Notes

- No experiment logic, preprocessing, feature extraction, label handling, split policy, model logic, metric definitions, threshold rule, or clinical assumptions were intentionally changed.
- The `rerun_manual_band_k_from_auto.py` import update restores the same helper functions from their canonical modules after the CLI wrapper was thinned.

### Checks

- `.venv/bin/python -m py_compile scripts/check_cli_help.py scripts/check_pipeline_sanity.py scripts/rerun_manual_band_k_from_auto.py`
- `.venv/bin/python scripts/check_cli_help.py`
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`
- Full saved-output comparison was not rerun for this batch because exercising `run_one_drop_mode` end-to-end would start expensive training jobs.

## 2026-06-01 Batch 26

### Scope

Moved top-level drop-mode comparison orchestration out of `scripts/run_drop_mode_comparison.py`.

### Changes

- Added `scripts/pipeline_drop_comparison.py`.
- Moved model-set activation, payload loading, drop-mode validation, repeated `run_one_drop_mode` calls, comparison-summary sorting, CSV output, and summary printing.
- Kept `scripts/run_drop_mode_comparison.py` as a CLI entry point containing `parse_args` and `main`.

### Behavior-Preservation Notes

- The moved function preserves drop-mode parsing, unknown-mode validation, label conversion, result sort columns/order, output filename, CSV schema, printed summary, and return value.
- No preprocessing, feature extraction definition, label handling, split policy, model logic, metric definitions, threshold rule, or clinical assumptions were intentionally changed.

### Checks

- `.venv/bin/python -m py_compile scripts/pipeline_drop_comparison.py scripts/pipeline_drop_runner.py scripts/run_drop_mode_comparison.py`
- `pipeline_drop_comparison.run_drop_mode_comparison` synthetic fixture smoke check with monkeypatched I/O and `run_one_drop_mode`.
- `.venv/bin/python scripts/check_pipeline_sanity.py`
- `git diff --check`

### Notes

- The synthetic smoke check emitted a Matplotlib cache-directory warning while importing project dependencies; this did not affect project outputs.
