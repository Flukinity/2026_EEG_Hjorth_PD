# Refactor Backlog

This backlog records cleanup candidates discovered during the behavior-preserving refactor. Items here are not approval to change experiment behavior.

## Safe / Documentation-Only

- Keep `docs/script_map.md` synchronized when script responsibilities move.
- Add a lightweight `--help` snapshot check for CLI scripts whose arguments are refactored.
- Add a short note in notebook markdown cells pointing users to the script equivalents, without deleting or reordering notebook cells.
- Add an output/warning cleanup pass after structural refactors are complete.

## Safe / Low-Risk Code Cleanup

- Centralize warning filters used by CLI scripts after output behavior is intentionally cleaned up.
- Move long `parse_args()` definitions into CLI argument helper modules if `--help` output can be proven unchanged.
- Add import-level smoke checks for all active `scripts/pipeline_*.py` modules.
- Add `scripts/check_pipeline_sanity.py` required paths for newly split pipeline helper modules.

## Needs Behavior-Preservation Checks

- Refactor `rerun_manual_band_k_from_auto.py` orchestration into smaller helpers.
- Refactor `evaluate_saved_ensemble_variants.py` parsing/output helpers.
- Refactor `make_report_figures.py` only with figure-output snapshot checks.
- Refactor payload rebuild scripts only with before/after payload schema and subject-count checks.

## Requires User Approval Before Changing

- Preprocessing order or scaling protocol.
- EEG unit conversion assumptions.
- Frequency filter cutoffs or band definitions.
- Hjorth feature definitions.
- Train/test split direction or subject inclusion.
- Label definitions or PD/HC mapping.
- Channel-drop strategy or adversarial validation target.
- Channel/band selection rules used for final reported experiments.
- Hyperparameter ranges, early stopping, model family, ensemble cap, ensemble size, threshold, or metric priority.

## Known Cleanup Candidates

- `scripts/rerun_manual_band_k_from_auto.py` still duplicates some high-level training/evaluation flow now available in `pipeline_drop_runner.py`; refactor only after confirming saved-output equivalence.
- `scripts/evaluate_saved_ensemble_variants.py` may emit more sklearn feature-name warnings after imports were decoupled from `run_drop_mode_comparison.py`; leave until final output cleanup.
- `reports/current_project_map.md` is a broad overview, while `docs/script_map.md` is the current script-specific map. Keep both or merge later.
- Generated/report artifacts under `reports/figures/` and Word documents should be reviewed before any file cleanup.
- Legacy notebook references remain in README and project docs because notebooks are still part of the manual workflow.

## Current Untracked Files To Review Later

- `Codex Refactoring Overnight Instructio.md`
- `reports/eeg_pd_figures.docx`
- `reports/figures/`
