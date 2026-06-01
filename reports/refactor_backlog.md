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

## Next Refactor Target: `rerun_manual_band_k_from_auto.py`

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

Recommended split plan:

1. Move manual band-k config resolution into a helper, preserving `resolve_config_key` behavior.
2. Move source-tag/out-tag construction into a helper.
3. Move reused channel and manual band selection into a helper.
4. Move feature-subset preparation into a helper using the existing `filter_feature_subset` call unchanged.
5. Move candidate/ensemble/final-test block only after the smaller helpers pass checks.
6. Keep `parse_args` and `main` unchanged until the run logic is stable; split CLI args only after `--help` output can be compared.

Required checks after refactor:

1. `py_compile` for the touched scripts.
2. `scripts/check_pipeline_sanity.py`.
3. `scripts/check_cli_help.py` if CLI code moves.
4. Rerun with a different tag, for example `--output-run-tag manualk_refactor_check`.
5. Compare baseline vs refactor-check CSV/JSON outputs with exact or tight numeric tolerance.
6. Do not compare against the interrupted first attempt; use only the completed `manualk_refactor_baseline` run.

Do not change during this refactor:

- Manual band-k defaults.
- Config selection sorting.
- Selected channel reuse.
- Feature subset indexing.
- Candidate parameters, model registry, early stopping, ensemble selection, thresholding, final-test voting, or output schemas.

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
- `reports/run_logs/`
