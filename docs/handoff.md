# Handoff

Current work is the formal expanded GB3 train-CV grid from `reports/formal_expanded_gb3_grid_handoff.md`.

Completed recently:

- Added EPS export support and generated EPS report figures.
- Added resume filters to `scripts/run_formal_expanded_gb3_grid.py`.
- Completed `w40_s20/chcum60/bandk3` and `w40_s20/chcum60/bandk4`.

In progress:

- `w40_s20/chcum80/bandk3` was restarted after laptop power loss.

Next session should:

1. Check for a running Python/formal grid process.
2. Verify latest `data/processed/drop_compare_summary_*formal_balacc_*.csv` files.
3. Continue only missing formal GB3 batches, keeping `--skip-final-test`.

Do not:

- Use held-out test results for tuning or debugging.
- Delete/move markdown or result files while a batch is running.
- Treat the formal GB3 winner as frozen until all planned train-CV summaries are aggregated.
