# Handoff

Current work is the formal expanded GB3 train-CV grid from `reports/formal_expanded_gb3_grid_handoff.md`.

Completed recently:

- Added EPS export support and generated EPS report figures.
- Added resume filters to `scripts/run_formal_expanded_gb3_grid.py`.
- Completed `w40_s20/chcum60/bandk3` and `w40_s20/chcum60/bandk4`.
- Completed `w40_s20/chcum80/bandk3` and `w40_s20/chcum80/bandk4`.
- Completed all `w60_s60` formal batches.
- Filled missing `w30_s15/chcum80/bandk4` `recdrop4/5` rows with a separate non-overwriting summary file.

In progress:

- Formal expanded GB3 grid is complete at 36 train-CV rows.
- Current top train-CV candidate is `w40_s20/chcum60min10/bandk3/recdrop5`, CV balanced accuracy 0.8167, CV std 0.0861.

Next session should:

1. Check for a running Python/formal grid process.
2. Read `reports/formal_expanded_gb3_grid_summary.md`.
3. Ask whether to freeze the top train-CV candidate or run an approved sensitivity check.

Do not:

- Use held-out test results for tuning or debugging.
- Delete/move markdown or result files while a batch is running.
- Treat the formal GB3 winner as frozen until all planned train-CV summaries are aggregated.
