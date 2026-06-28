# Invalidated Premature Final-Test Attempt

Date: 2026-06-24

## What Happened

A held-out final-test runner was started before the final test target set was
fully approved. The user interrupted the run immediately. The process was
killed during the first candidate:

- dataset: expanded
- scaler scope: channel
- model: CatBoost
- config: w20_s5
- channel rule: chcum60min10
- band rule: bandelbowmin3

## Files Checked

Only the runner log/progress files were found:

- `reports/frozen_per_model_final_tests.log`
- `reports/frozen_per_model_final_tests_progress.csv`

No `frozen_finaltest_per_model` summary CSV or test-subject prediction file was
found in `data/processed/` or `reports/` at the time of this note.

The progress CSV contains dry-run rows only. The log records command startup
for the first job and stops before selected channels, selected bands, final
test metrics, summary save, or test-subject prediction save.

## Status

This attempt is invalidated and must not be used for reporting, tuning,
model-selection, debugging, threshold choice, or any scientific claim.

The per-model train-CV freeze table remains valid because it was produced
before this attempted final-test run:

- `reports/formal_modelwise_best_per_model_freeze_candidates.csv`
- `reports/formal_modelwise_best_per_model_freeze_candidates.md`

## Correct Next Gate

Before any held-out final-test execution:

1. Keep one best eligible candidate per dataset/scaler/model and retain
   ineligible model rows as audit evidence.
2. Review and freeze the secondary ensemble/size-curve plan.
3. Decide exactly which per-model and ensemble candidates will receive held-out
   final-test evaluation.
4. Obtain explicit user approval for the final-test target set.
5. Run `scripts/run_frozen_per_model_final_tests.py` only with
   `--allow-final-test`.

## Guard Added

`scripts/run_frozen_per_model_final_tests.py` now refuses real final-test
execution unless `--allow-final-test` is explicitly supplied. Dry-runs remain
available without the flag.
