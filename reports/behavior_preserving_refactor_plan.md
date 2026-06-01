# Behavior-Preserving Refactor Plan

This plan defines how to clean the codebase without changing scientific behavior. It separates refactor validation from scientific comparisons such as GB3 vs all-model-pool.

## Goal

Improve maintainability, reproducibility, and readability while preserving current outputs for identical experiment conditions.

Behavior-preserving means:

- Same dataset tag.
- Same model pool.
- Same random seed.
- Same parameter profile.
- Same drop mode / dropped channels.
- Same channel and band selection rule.
- Same window/step candidate set.
- Same threshold and voting policy.

Under those identical conditions, refactoring should preserve selected configuration, selected channels, selected bands, ensemble candidates, subject predictions, and reported metrics.

## Non-Negotiable No-Change Areas

Do not change these without explicit user approval:

- Preprocessing behavior.
- Feature extraction behavior.
- Train/test split logic.
- Class balancing or class-ratio adjustment logic.
- Label mapping.
- Channel or band selection formulas.
- Window/step selection score formula.
- Model families, hyperparameter ranges, early stopping, or random seed behavior.
- Threshold, voting, aggregation, or metric formulas.
- Existing result files.

If a proposed cleanup touches any of these, stop and report before editing.

## Allowed Refactor Types

Allowed without changing outputs:

- Add read-only validation scripts.
- Add docstrings and comments.
- Extract pure formatting/report helpers when outputs are verified identical.
- Rename local variables when scoped and tested.
- Split large scripts into helper functions only when call order, default values, and serialized outputs remain identical.
- Add config templates that are not wired into active execution.
- Add smoke tests and structural sanity checks.
- Mark notebook cells as deprecated in comments, without deleting or reordering executable logic.

## Refactor Validation vs Scientific Comparison

### Refactor Validation

For the same experiment condition before and after refactor, these should match:

- Selected window/step config.
- Selected channel list.
- Selected band list.
- Candidate score table rows and ordering.
- Ensemble candidate list.
- CV threshold table.
- Final threshold.
- Test subject predictions.
- Summary metrics.

If any of these differ, treat it as a possible behavior change and stop.

### Scientific Comparison

For different model pools or dataset groups, differences are expected and should not be treated as refactor failure.

Examples:

- GB3 vs all-model-pool may select different windows, channels, bands, and ensemble candidates.
- Original/paper-like dataset vs expanded Iowa/UI-train Jim/UNM-test split may select different settings.

Those differences should be documented as model-dependent or dataset-dependent selection results.

## Validation Artifacts to Compare

Use exact file tags for each experiment. Important artifact classes:

- `selected_channels_*.pkl`
- `selected_bands_*.pkl`
- `step1_window_step_results_*.csv`
- `step3_band_importance_*.csv`
- `step4_candidate_scores_*.csv`
- `step4_ensemble_candidates_*.csv`
- `step4_ensemble_threshold_cv_*.csv`
- `test_subject_predictions_*.csv`
- `drop_compare_summary_*.csv`
- `drop_result_*.json`

For large feature DBs, do not compare entire pickle files casually. Prefer metadata, shape summaries, selected channel/band lists, and final downstream CSV/prediction equality unless a full hash check is explicitly requested.

## Refactor Order

### Step 1. Validation Infrastructure

- Add a read-only output comparison script.
- Add a documented list of comparison targets.
- Run self-comparison to confirm the validator behaves correctly.

### Step 2. Report/Document Scripts

Targets:

- `scripts/make_report_figures.py`
- `scripts/build_report_docx.py`

Allowed changes:

- Extract repeated formatting helpers.
- Improve names/docstrings.
- Keep generated figure/table content identical unless user approves figure wording changes.

Validation:

- Regenerate figures only if explicitly needed.
- Compare figure filenames and key caption text.
- If image bytes differ due only to timestamp/backend rendering, visually inspect before accepting.

### Step 3. Inspection Scripts

Targets:

- `scripts/check_pipeline_sanity.py`
- `scripts/inventory_raw_data.py`
- `scripts/audit_raw_payload.py`

Allowed changes:

- Improve diagnostics.
- Add read-only checks.

Validation:

- Script exits successfully.
- No data/result files modified.

### Step 4. Candidate/Variant Evaluation Scripts

Targets:

- `scripts/evaluate_saved_ensemble_variants.py`
- `scripts/run_candidate_stability.py`
- `scripts/run_all6_candidate_tuning.py`

Allowed changes:

- Extract CLI parsing helpers.
- Improve output naming comments.
- Add dry-run/print-only options if behavior defaults remain unchanged.

Validation:

- Compare saved ensemble candidates and summary CSVs for a small saved-output run, not broad tuning.

### Step 5. Main Comparison Pipeline

Target:

- `scripts/run_drop_mode_comparison.py`

Allowed changes only after Steps 1-4:

- Split pure helper sections.
- Add docstrings.
- Reduce duplication.
- Preserve defaults and call order.

Validation:

- Run an agreed small or saved-output comparison.
- Compare selected channels, selected bands, config, ensemble candidates, thresholds, predictions, and summary metrics.

#### Step 5 Detailed Extraction Plan

`scripts/run_drop_mode_comparison.py` should be split only in small, reversible batches. Each batch must preserve imports/defaults/call order and pass the saved-output refactor comparison target when applicable.

Batch 5A. Pure naming and parsing helpers:

- Candidate functions:
  - `format_seconds_for_key`
  - `make_config_key`
  - `parse_list`
  - `parse_manual_band_k`
  - `parse_config_overrides`
  - `parse_int_list`
  - `experiment_tag`
- Proposed destination: `scripts/pipeline_tagging.py` or `src/eeg_pd_hjorth/experiment_tags.py`.
- Risk: low, but tag formatting changes would alter filenames and reproducibility. Add direct unit/smoke tests before moving.

Batch 5B. File IO and feature layout helpers:

- Candidate functions:
  - `load_pickle`
  - `save_pickle`
  - `infer_layout`
  - `band_names`
  - `channel_names`
- Proposed destination: `scripts/pipeline_io.py` or existing `src/eeg_pd_hjorth/feature_layout.py` if behavior is exactly preserved.
- Risk: low-to-medium; layout inference changes can alter reshape assumptions, so compare selected bands/channels and candidate outputs.

Batch 5C. Feature-subset filtering helpers:

- Candidate functions:
  - `drop_channels_from_feature_db`
  - `filter_by_channels`
  - `filter_feature_subset`
  - `make_subject_table`
- Proposed destination: `src/eeg_pd_hjorth/feature_selection.py` or `src/eeg_pd_hjorth/feature_layout.py`.
- Risk: medium; indexing and reshape order are scientifically important. Require shape checks and downstream output comparison.

Batch 5D. Selection-curve helpers:

- Candidate functions:
  - `select_channel_count`
  - `curve_elbow_count`
  - `second_derivative_elbow_count`
  - `band_elbow_count`
- Proposed destination: `src/eeg_pd_hjorth/selection_rules.py`.
- Risk: medium; tie-breaking and min-count behavior must remain exact.

Batch 5E. Model factory and parameter sampling:

- Candidate functions:
  - `set_enabled_models`
  - `model_templates_for_importance`
  - `param_distributions`
  - `sample_params`
  - `fit_boosting_model`
- Proposed destination: `scripts/model_config.py` first, before considering `src/`.
- Risk: high; random sampler order and model defaults must not change. Require candidate table equality.

Batch 5F. Candidate and ensemble evaluation:

- Candidate functions:
  - `subject_vote`
  - `evaluate_candidates`
  - `select_diverse_ensemble_candidates`
  - `ensemble_cv`
  - `final_test`
- Proposed destination: split only after Batch 5E is stable.
- Risk: high; threshold, voting, subject aggregation, and metrics must remain exact. Require per-subject prediction equality.

Batch 5G. Orchestration:

- Candidate functions:
  - `step1_window_search`
  - `channel_importance`
  - `band_importance`
  - `run_one_drop_mode`
  - `parse_args`
  - `main`
- Proposed approach: keep orchestration in `run_drop_mode_comparison.py` until all pure helpers are stable.
- Risk: highest; this should be the final cleanup stage.

Recommended first actual extraction from this file:

1. Move only Batch 5A parsing/tag helpers.
2. Add a smoke test that known inputs produce identical tags/parses.
3. Run `py_compile`, sanity check, and the saved-output refactor comparison target.
4. Stop if any output differs.

### Step 6. Notebooks

Targets:

- `tune2.ipynb`
- `tune3.ipynb`
- `preprocess.ipynb`
- `Adversarial_Validatio.ipynb`

Allowed changes:

- Add markdown notes.
- Mark dead/exploratory cells.
- Do not reorder or delete execution cells without explicit approval.

Validation:

- Notebook metadata/output changes should be reviewed carefully.

## Stop Conditions

Stop and report if:

- Any validation artifact changes unexpectedly.
- A helper extraction would alter random-seed ordering.
- A default argument changes.
- A DataFrame sort key or tie-breaker changes.
- A reshape/layout assumption changes.
- A train/test alias becomes ambiguous.
- A script would overwrite existing result files.
- A notebook cleanup requires deleting or reordering executable cells.

## First Safe Refactor Batch

The first batch should be limited to:

1. Add `scripts/compare_refactor_outputs.py`.
2. Add a self-comparison check using existing saved outputs.
3. Add comments/docstrings to read-only scripts only if needed.

No core pipeline code should be modified in this first batch.

## Initial Before/After Comparison Target

Use the saved-output ensemble variant evaluator as the first executable refactor target.

Why this target is appropriate:

- It reads saved candidate scores instead of running broad hyperparameter search.
- The feature DB, selected channels, selected bands, config, parameter table, and raw payload are already fixed by file tags.
- It exercises ensemble candidate selection, threshold CV, final subject prediction, and summary CSV writing.
- It can write to a separate `--output-tag`, so existing baseline result files are not overwritten.

Baseline input:

```text
tag: 0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42
feature_tag: 0p3_30hz_0_30hz_drop7_all6_auto
config: w60_s30
early: 45
```

Baseline output to compare:

```text
data/processed/ensemble_variant_summary_0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42.csv
```

Refactor validation output tag:

```text
0p3_30hz_0_30hz_drop7_all6_tuned_n25_seed42_refactorcheck
```

Expected result:

- Summary CSV should match the baseline summary CSV.
- Per-variant ensemble candidates, threshold CV, test predictions, and threshold sensitivity files should match corresponding baseline files when compared after replacing only the filename tag.
