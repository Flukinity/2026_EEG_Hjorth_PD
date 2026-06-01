# Refactor Backlog

This backlog records cleanup candidates discovered during the behavior-preserving refactor. Items here are not approval to change experiment behavior.

## Safe / Documentation-Only

- Keep `docs/script_map.md` synchronized when script responsibilities move.
- Add a short note in notebook markdown cells pointing users to the script equivalents, without deleting or reordering notebook cells.
- Add a short final refactor summary after file cleanup is complete.

## Safe / Low-Risk Code Cleanup

- Extend centralized warning filters only for output noise. Do not set environment variables that alter model parallelism or algorithm behavior without approval.
- Keep `scripts/check_cli_help.py` synchronized when new CLI entry points are added.
- Keep `scripts/check_pipeline_sanity.py` synchronized when new `pipeline_*.py` helper modules are added.

## Needs Behavior-Preservation Checks

- Refactor payload rebuild internals only with before/after payload schema and subject-count checks.

## Completed Behavior-Preserving Refactor Targets

- `scripts/run_drop_mode_comparison.py`: split parameter sampling, model training, candidate evaluation, ensemble evaluation, final test evaluation, drop-mode runner, comparison runner, and CLI args.
- `scripts/rerun_manual_band_k_from_auto.py`: split manual band-k rerun execution and CLI args; compared `manualk_refactor_baseline` vs `manualk_refactor_check`.
- `scripts/evaluate_saved_ensemble_variants.py`: split saved-ensemble parsing/evaluation and CLI args; compared `savedensemble_refactor_baseline` vs `savedensemble_refactor_check`.
- `scripts/make_report_figures.py`: split report plotting helpers and caption text; verified 10 figure PNGs and `figure_captions.md` by SHA-256 snapshot.
- Runtime output cleanup: added `scripts/pipeline_runtime.py` for matplotlib cache/backend setup and common warning filters. This intentionally does not change joblib worker counts or model settings.
- CLI parser cleanup: moved active script argument parsing into `scripts/pipeline_cli_args.py` and verified before/after `--help` output.
- Lightweight guard checks: expanded `scripts/check_cli_help.py` and `scripts/check_pipeline_sanity.py` to cover active CLI scripts and pipeline helper imports.

## Manual Band-K Refactor Baseline Archive

Baseline outputs were generated before refactoring with:

```bash
MPLCONFIGDIR=/private/tmp/matplotlib PYTHONWARNINGS=ignore \
  .venv/bin/python scripts/rerun_manual_band_k_from_auto.py \
  --output-run-tag manualk_refactor_baseline \
  > reports/run_logs/manualk_refactor_baseline.log 2>&1
```

Baseline summary:

- Summary CSV: `data/processed/drop_compare_summary_0p3_30hz_0_30hz_manualk_refactor_baseline.csv`
- Baseline output glob: `data/processed/*manualk_refactor_baseline*`
- Output count observed after completion: 25 files
- Run log: `reports/run_logs/manualk_refactor_baseline.log`
- drop4: `w50_s37.5`, 26 channels, 4 bands, CV 0.8145, test 0.7143, PD recall 0.5714
- drop7: `w20_s5`, 25 channels, 3 bands, CV 0.7436, test 0.7857, PD recall 0.6429
- drop6: `w40_s40`, 33 channels, 3 bands, CV 0.7055, test 0.7857, PD recall 0.5714

The corresponding refactor-check tag is `manualk_refactor_check`, and the comparison passed.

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

- `reports/current_project_map.md` is a broad overview, while `docs/script_map.md` is the current script-specific map. Keep both or merge later.
- Generated/report artifacts under `reports/figures/` and Word documents should be reviewed before any file cleanup.
- Legacy notebook references remain in README and project docs because notebooks are still part of the manual workflow.

## Current Untracked Files To Review Later

- Duplicate/generated artifacts are now ignored by `.gitignore` rather than deleted:
  - `Codex Refactoring Overnight Instructio.md` is byte-identical to tracked `REFRACTOR_OVERNIGHT.md`.
  - `reports/eeg_pd_figures.docx` is a generated Word artifact; tracked `reports/eeg_pd_figures_methods.docx` remains the report draft.
  - `reports/figures/` contains generated review figures.
  - `reports/run_logs/` contains refactor check logs.
