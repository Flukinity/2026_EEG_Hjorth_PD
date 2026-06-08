# Decisions

This file is a compact index of confirmed design decisions. The formal human-controlled decision log remains `docs/decision_log.md`.

## Confirmed

- Use subject-wise validation/splitting unless the user explicitly approves a different protocol.
- Treat held-out institution test results as final evaluation only, not as a tuning or debugging signal.
- For the current formal expanded GB3 search, use train-CV balanced accuracy as the primary selection metric.
- Use `gate_additive` as the primary candidate policy and multiplicative scoring as sensitivity/diagnostic context, not the primary policy.
- Keep 0.3-30 Hz / 0-30 Hz as the primary frequency condition; 0.3-40 Hz is a train-CV-only sensitivity candidate that requires a separate artifact before comparison.
- Treat GSP extension files as phase-2/future-use references rather than a replacement for the current Hjorth/GDBM pipeline.

## Open / Needs User Input

- Final formal GB3 model/config claim strength after full grid aggregation.
- Whether to track `reports/report_figures_eps/` in git.
- Whether to delete or archive duplicate refactoring instruction files after all running batches finish.

## Conflict Notes

- None currently recorded.
