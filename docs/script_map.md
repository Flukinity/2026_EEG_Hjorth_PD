# Script Map

This map documents the active script layout after the behavior-preserving refactor. It is descriptive only; it does not define experiment behavior.

## Main Entry Points

- `scripts/run_drop_mode_comparison.py`
  - CLI entry point for automated drop-mode experiments.
  - Parses arguments and delegates execution to `pipeline_drop_comparison.run_drop_mode_comparison`.
- `scripts/rerun_manual_band_k_from_auto.py`
  - Reruns model tuning and test evaluation using previously generated automatic analysis outputs, but with manual band top-k choices.
- `scripts/evaluate_saved_ensemble_variants.py`
  - Re-evaluates ensemble variants from saved candidate tables without rerunning candidate search.
- `scripts/run_adversarial_channel_ranking.py`
  - Runs adversarial/site channel ranking and recursive channel removal.
- `scripts/run_all6_candidate_tuning.py`
  - Runs candidate tuning for the all6 model set.
- `scripts/run_candidate_stability.py`
  - Runs candidate stability checks across seeds/candidate counts.
- `scripts/rescore_candidate_scores.py`
  - Re-ranks saved candidate score tables using train-CV-only selection rules without retraining.
- `scripts/build_gate_policy_shortlist.py`
  - Applies the approved gate-additive primary policy and multiplicative sensitivity score to saved candidate tables without retraining.
- `scripts/summarize_tuning_inventory.py`
  - Inventories saved candidate score tables by experiment track and compares top candidates under exploratory train-CV-only scoring rules.
- `scripts/build_unified_features_from_payload.py`
  - Active feature DB builder from saved train/test payloads.
  - Supports optional `--artifact-qc-mode` values for the pre-specified QC
    ladder: standard, mild, retention-rescue, strict, and minimal/no-extra-QC.
  - When QC is enabled, fits artifact thresholds on train windows only, applies
    the retained-window mask to train/test, and uses the same mask across all
    2-Hz bands for a given window/step config.
  - Refuses to overwrite an existing feature DB unless `--overwrite` is passed.
- `scripts/summarize_qc_ladder_stop_rule.py`
  - Applies the pre-specified artifact-QC retention stop rule to generated
    feature DBs and QC reports before model training.
  - Selects the first available QC ladder branch that passes the hard
    train-retention rule; held-out/test retention columns are descriptive only.
- `scripts/check_formal_artifact_alignment.py`
  - Smoke-checks formal raw payload and feature DB alignment before formal
    train-CV batches.
  - Verifies paired train/test subject counts and confirms the selected config
    has no zero-window training subjects. It does not fit models.
- `scripts/run_model_wise_no_drop_grid.py`
  - Current formal native-importance model-wise no-channel-drop train-CV entry
    point for models that support the existing feature-importance path.
  - Formal QC-aligned dataset cases include expanded global/channel
    QC-failed-excluded artifacts and paper global/channel mild-QC artifacts.
- `scripts/run_model_wise_feature_grid.py`
  - Current bounded feature-setting train-CV entry point for model families
    such as GNB/KNN that should not drive native feature importance.
- `scripts/run_primary_no_drop_grid.py`
  - Legacy group-based GB3/all6 no-channel-drop runner.
  - Blocked by default; use only as explicitly labeled sensitivity/legacy work
    with `--allow-legacy-group-runner`.

## Pipeline Helpers

- `scripts/pipeline_drop_comparison.py`
  - Loads payload/features, validates drop modes, loops over drop modes, and writes comparison summaries.
- `scripts/pipeline_cli_args.py`
  - CLI argument parser helpers for refactored entry-point scripts.
- `scripts/pipeline_drop_runner.py`
  - Runs one drop-mode experiment from dropped feature DB through final held-out test output.
- `scripts/pipeline_manual_band_rerun.py`
  - Runs one manual band-k rerun from saved automatic drop-mode outputs through final held-out test output.
- `scripts/pipeline_saved_ensemble_eval.py`
  - Parses saved candidate tables and evaluates saved ensemble variants through final held-out test output.
- `scripts/pipeline_report_plotting.py`
  - Shared report plotting helpers for tables, window/step heatmaps, and band-importance figures.
- `scripts/pipeline_report_captions.py`
  - Caption and method-note text emitted by the report figure script.
- `scripts/pipeline_runtime.py`
  - Shared runtime setup for matplotlib cache/backend and common warning filters.
- `scripts/pipeline_window_search.py`
  - Window/step search utilities.
- `scripts/pipeline_importance.py`
  - Channel and band importance/selection utilities.
- `scripts/pipeline_params.py`
  - Hyperparameter distributions and parameter sampling.
- `scripts/pipeline_training.py`
  - Model fitting helper for supported model families.
- `scripts/pipeline_candidate_eval.py`
  - Candidate evaluation with subject-level validation aggregation.
- `scripts/pipeline_ensemble.py`
  - Ensemble candidate selection and ensemble cross-validation.
- `scripts/pipeline_final_eval.py`
  - Held-out final test evaluation with subject-level voting.
- `scripts/pipeline_features.py`
  - Feature-subset filtering and channel-drop operations.
- `scripts/pipeline_io.py`
  - Pickle I/O, feature layout inference, channel/band naming.
- `scripts/pipeline_model_registry.py`
  - Active model-set registry for GB3 and all6 runs.
- `scripts/pipeline_model_helpers.py`
  - Model-family helper utilities.
- `scripts/pipeline_selection.py`
  - Selection/scoring helper utilities.
- `scripts/pipeline_tagging.py`
  - Experiment tag parsing and formatting helpers.

## Data / Payload Builders

- `scripts/rebuild_paper_payload.py`
  - Rebuilds paper-like payloads.
- `scripts/rebuild_expanded_iowa_train_payload.py`
  - Rebuilds expanded Iowa/UI-train payloads.
- `scripts/make_swapped_expanded_payload.py`
  - Creates swapped expanded payload variants.
- `scripts/upgrade_payload_schema.py`
  - Upgrades older payload schemas.
- `scripts/payload_rebuild_helpers.py`
  - Shared diagnostic summary helpers for payload rebuild scripts.
- `scripts/payload_paper_mat.py`
  - Paper-style MATLAB channel-name and subject extraction helpers.
- `scripts/payload_expanded_selection.py`
  - Expanded-payload subject balancing and common-channel selection helpers.
- `scripts/payload_signal_processing.py`
  - Explicit paper/expanded MNE filtering wrappers and site-wise scaling helpers.
- `scripts/build_unified_features_from_payload.py`
  - Builds unified feature DBs from saved raw payloads.
  - Current artifact-QC policy is an ordered retention ladder, not a fixed
    single branch: standard -> mild -> retention-rescue ->
    minimal/no-extra-QC. Use `scripts/summarize_qc_ladder_stop_rule.py` after
    each feature rebuild to decide whether the branch is retention-feasible
    before model training.
- `scripts/audit_raw_payload.py`
  - Audits saved payload structure and counts.
- `scripts/snapshot_raw_payload.py`
  - Writes read-only JSON snapshots of raw payload metadata, split counts, channel hashes, subject shapes, and summary stats.
- `scripts/inventory_raw_data.py`
  - Inventories local raw data files.

## Reporting

- `scripts/make_report_figures.py`
  - Builds report figures and caption sources from saved experiment outputs.
- `scripts/build_report_docx.py`
  - Builds the Word report draft.

## Safety / Refactor Checks

- `scripts/check_pipeline_sanity.py`
  - Lightweight repository/path/import sanity check.
- `scripts/compare_refactor_outputs.py`
  - Compares saved output files before and after refactors.
- `scripts/run_grid_helpers.py`
  - Small shared run/logging helpers.
- `scripts/script_bootstrap.py`
  - Adds project paths for script execution.

## Caution

- Do not infer clinical decisions from this map.
- Do not use held-out test results to choose channels, bands, model family, hyperparameters, ensemble size, threshold, or claims.
- Do not change preprocessing, feature definitions, label logic, split logic, metric logic, or clinical assumptions without explicit user approval.
- Do not rewrite the preprocessing builders in Julia or any other language until
  the Python output contract, validation target, and commit boundary are frozen.
