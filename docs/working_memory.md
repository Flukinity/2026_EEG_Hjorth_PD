# Working Memory

## Current Phase

Formal expanded-dataset GB3 train-CV grid has completed. Held-out final test must remain skipped until model selection is explicitly frozen.

## Current Task

Review the completed formal grid and completed multiplicative sensitivity check, then decide whether to freeze the primary train-CV candidate without using held-out test results.

## Active Files / Modules

- `scripts/run_formal_expanded_gb3_grid.py`
- `scripts/run_drop_mode_comparison.py`
- `data/processed/drop_compare_summary_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_formal_balacc_*.csv`
- `reports/formal_expanded_gb3_grid_handoff.md`
- `reports/formal_expanded_gb3_sensitivity_check.md`

## Open Questions

- Formal grid has 36 train-CV rows across the planned window/channel/band/drop combinations.
- Current top train-CV candidate: `w40_s20/chcum60min10/bandk3/recdrop5`, CV balanced accuracy 0.8167, CV std 0.0861.
- Multiplicative sensitivity favors the same broad upstream family (`w40_s20/chcum60min10`) but ranks `bandk4/recdrop7` first and the primary winner fourth.
- No 0.3-40 Hz processed artifact is currently present; cutoff sensitivity would require a separate artifact-building stage.
- EPS figure copies are in `reports/report_figures_eps/` but are not yet tracked.
- Markdown cleanup is only at candidate-classification stage until the user approves deletion/move/merge.

## Next Actions

1. Ask the user whether to freeze the primary gate-additive winner despite mild multiplicative sensitivity in exact band/drop choice.
2. If frozen, proceed to the next approved reporting/figure step without retroactive tuning.
3. If not frozen, request explicit approval for the next sensitivity stage, likely 0.3-40 Hz artifact generation.

## Constraints To Remember

- Do not use final test for tuning, selection, feature engineering, threshold choice, or debugging.
- Do not delete, move, rename, or merge markdown/result files without explicit user approval.
- Treat `codex_prompt_eeg_gsp_extension.md` and `eeg_gsp_ad_pd_literature_pack.md` as future-use GSP extension references.
