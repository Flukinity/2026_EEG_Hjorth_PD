# Working Memory

## Current Phase

Formal expanded-dataset GB3 train-CV grid is running. Held-out final test must remain skipped until model selection is frozen.

## Current Task

Resume the partial formal grid from `reports/formal_expanded_gb3_grid_handoff.md` and complete the remaining train-CV batches.

## Active Files / Modules

- `scripts/run_formal_expanded_gb3_grid.py`
- `scripts/run_drop_mode_comparison.py`
- `data/processed/drop_compare_summary_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_formal_balacc_*.csv`
- `reports/formal_expanded_gb3_grid_handoff.md`

## Open Questions

- Final formal GB3 winner is not frozen until the remaining grid summaries are complete and aggregated.
- EPS figure copies are in `reports/report_figures_eps/` but are not yet tracked.
- Markdown cleanup is only at candidate-classification stage while batches are running.

## Next Actions

1. Finish `w40_s20/chcum80` batches.
2. Run `w60_s60` formal batches.
3. Aggregate all formal grid summaries without using held-out test results.

## Constraints To Remember

- Do not use final test for tuning, selection, feature engineering, threshold choice, or debugging.
- Do not delete, move, rename, or merge markdown/result files while a batch is running.
- Treat `codex_prompt_eeg_gsp_extension.md` and `eeg_gsp_ad_pd_literature_pack.md` as future-use GSP extension references.
