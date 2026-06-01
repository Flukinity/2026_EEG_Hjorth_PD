# Refactor Summary

## Completed

- Split `run_drop_mode_comparison.py` into pipeline helpers for parameter sampling, model fitting, candidate evaluation, ensemble evaluation, final test evaluation, drop-mode execution, comparison orchestration, and CLI args.
- Split `rerun_manual_band_k_from_auto.py` into manual-band rerun execution helpers and CLI args.
- Split `evaluate_saved_ensemble_variants.py` into saved-ensemble evaluation helpers and CLI args.
- Split `make_report_figures.py` into plotting helpers and caption text.
- Centralized common runtime warning/output setup in `scripts/pipeline_runtime.py`.
- Centralized active script CLI argument parsing in `scripts/pipeline_cli_args.py`, with before/after `--help` checks.
- Added `docs/script_map.md`, `reports/refactor_backlog.md`, and `scripts/check_cli_help.py`.
- Expanded lightweight sanity checks for active CLI scripts and pipeline helper imports.
- Ignored generated refactor logs, review figures, duplicate overnight instruction markdown, and generated Word artifact variants.

## Behavior Checks

- Saved-ensemble comparison passed repeatedly for 41 CSV outputs.
- Manual band-k rerun comparison passed for summary CSV, per-drop JSON, selected channel/band pickles, sampled parameter pickles, candidate score CSVs, ensemble candidate CSVs, threshold CV CSVs, and subject prediction CSVs.
- Report figure refactor checks passed by SHA-256 snapshot for 10 PNG files and `figure_captions.md`.
- CLI parser moves were checked with before/after `--help` diffs.
- `scripts/check_pipeline_sanity.py` and `scripts/check_cli_help.py` pass.

## Not Changed

- Preprocessing behavior.
- Feature definitions.
- Label definitions.
- Train/test split logic.
- Channel/band selection logic.
- Hyperparameter ranges.
- Model fitting logic.
- Ensemble voting or threshold rules.
- Metric definitions.
- Clinical assumptions.

## Remaining

- Payload rebuild internals are still behavior-sensitive and should be changed only with user approval and payload schema/count checks.
- Notebooks still contain historical exploratory cells; prefer markdown guidance over deletion/reordering.
- Report artifacts may need final manual review/regeneration depending on the writing workflow.
