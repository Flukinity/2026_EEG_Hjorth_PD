# Pipeline Policy Alignment Check

Date: 2026-06-09

## Purpose

Prevent accidental use of held-out test results or exploratory channel-drop
settings during primary model selection.

## Current Primary Policy

- Primary model selection must use train-CV only.
- Held-out institution test evaluation must remain skipped until a track is
  frozen.
- Primary domain-shift handling is no-channel-drop plus documented
  standardization/harmonization and site-aware validation.
- Adversarial validation is diagnostic only.
- Recursive channel drop (`drop*`, `recdrop*`) is exploratory sensitivity only.

## Code Alignment Checked

| Area | Status | Note |
|---|---|---|
| `pipeline_drop_runner.py` | aligned | `DROP_CHANNEL_PRESETS` includes `none: []`; empty drop returns a deep copy of the base feature DB. |
| `pipeline_drop_comparison.py` | guarded | Non-empty channel-drop modes now require `--allow-channel-drop-sensitivity`. |
| `run_gbdt_search_space_sensitivity.py` | guarded | Existing cases are explicitly marked exploratory and fail unless `--allow-exploratory-drop` is provided. |
| Existing formal grid scripts | blocked by guard | They call non-empty drop modes and should fail unless intentionally converted to exploratory sensitivity. |
| `rerun_manual_band_k_from_auto.py` | guarded | Legacy manual-band rerun calls held-out final test; now fails unless `--allow-final-test` is provided. |
| `evaluate_saved_ensemble_variants.py` | guarded | Legacy saved-ensemble evaluator calls held-out final test; now fails unless `--allow-final-test` is provided. |
| `run_candidate_stability.py` | guarded | Legacy wrapper calls the manual-band final-test path; now fails unless `--allow-final-test` is provided. |
| `run_all6_candidate_tuning.py` | guarded | Legacy wrapper calls the manual-band final-test path; now fails unless `--allow-final-test` is provided. |
| `run_formal_*_grid.py` wrappers | guarded | Legacy formal drop/recdrop grids now fail unless `--allow-exploratory-drop` is provided; allowed dry-runs pass downstream `--allow-channel-drop-sensitivity`. |
| `run_search_budget_sensitivity.py` | guarded | Legacy drop/recdrop search-budget sensitivity now fails unless `--allow-exploratory-drop` is provided. |
| `reports/tuning_experiment_todo.md` | updated | Drop-based provisional settings are labeled superseded/exploratory. |
| `docs/experiment_state.md` | updated | Saved drop/recdrop results are labeled exploratory diagnostics, not primary freeze evidence. |

## Checks Run

- `python3 -m py_compile scripts/run_gbdt_search_space_sensitivity.py scripts/pipeline_cli_args.py scripts/pipeline_drop_comparison.py`
- `python3 scripts/run_gbdt_search_space_sensitivity.py --dry-run --cases expanded_gb3 --profiles bounded_mild --n-candidates 25`
  - Expected failure: blocked because recursive channel-drop candidates need explicit exploratory approval.
- `python3 scripts/run_gbdt_search_space_sensitivity.py --dry-run --cases expanded_gb3 --profiles bounded_mild --n-candidates 25 --allow-exploratory-drop`
  - Expected success: dry-run command includes downstream `--allow-channel-drop-sensitivity`.
- Direct guard check for `run_drop_mode_comparison` with `drop4` and no
  exploratory flag.
  - Expected failure: primary no-channel-drop policy blocks non-empty drop mode.
- Direct guard check for `rerun_manual_band_k_from_auto.py`.
  - Expected failure: legacy script would evaluate held-out final test.
- Direct guard check for `evaluate_saved_ensemble_variants.py`.
  - Expected failure: legacy script would evaluate held-out final test.
- Direct guard check for `run_candidate_stability.py` and
  `run_all6_candidate_tuning.py`.
  - Expected failure: legacy wrappers would evaluate held-out final test.
- Dry-run guard check for `run_formal_expanded_gb3_grid.py` without
  `--allow-exploratory-drop`.
  - Expected failure: legacy recdrop formal grid is not primary.
- Dry-run check for `run_formal_expanded_gb3_grid.py`,
  `run_search_budget_sensitivity.py`, and
  `run_gbdt_search_space_sensitivity.py` with `--allow-exploratory-drop`.
  - Expected success: dry-run commands include downstream
    `--allow-channel-drop-sensitivity` and `--skip-final-test`.

## Remaining Alignment Work Before Training

1. Identify or rebuild no-channel-drop feature artifacts for the active primary
   track.
2. Add or use a runner command with `--drop-modes none`, `--skip-final-test`,
   and the approved train-CV-only selection policy.
3. Re-run pipeline-order checks from artifact audit through window/step,
   channel/band selection, hyperparameter search, ensemble selection, and seed
   stability before any held-out final test.

## Do Not Do

- Do not run old drop/recdrop formal grid scripts as primary evidence.
- Do not use partial `bounded_mild` recdrop artifacts as primary results.
- Do not inspect held-out final test metrics while choosing preprocessing,
  features, windows, hyperparameters, ensemble size, or thresholds.
