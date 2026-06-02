# Formal Expanded GB3 Grid Handoff

Last updated: 2026-06-03

This handoff records where the formal 0.3-30 Hz `expanded_gb3` train-CV-only
grid was stopped. The running Python processes were killed intentionally during
wrap-up. No held-out Jim/UNM final test was run.

## Fixed Grid

- Track: `expanded_gb3`
- Primary metric: subject-level balanced accuracy.
- Frequency condition: 0.3-30 Hz / 0-30 Hz.
- Model set: GB3 (`LGBM`, `XGB`, `CatBoost`).
- Window candidates: `w30_s15`, `w40_s20`, `w60_s60`.
- Drop candidates: `recdrop4`, `recdrop5`, `recdrop7`.
- Channel rules: `chcum60min10`, `chcum80min10`.
- Band rules: `bandk3`, `bandk4`.
- Final test: skipped for every grid run.

## Completed Full Batches

These batch summary files exist and include all three drop modes:

1. `formal_balacc_w30_s15_chcum60min10_bandk3`
2. `formal_balacc_w30_s15_chcum60min10_bandk4`
3. `formal_balacc_w30_s15_chcum80min10_bandk3`

Best completed full-batch result so far:

| Experiment | Drop | Channels | Bands | Ensemble CV balanced acc | CV std |
| --- | --- | ---: | ---: | ---: | ---: |
| `formal_balacc_w30_s15_chcum80min10_bandk3` | `recdrop7` | 29 | 3 | 0.8056 | 0.0924 |

This is not a final model-selection result because the full 36-combination grid
is incomplete.

## Partially Completed Batch

Batch in progress when stopped:

- `formal_balacc_w30_s15_chcum80min10_bandk4`

Completed within this partial batch:

| Drop | Channels | Bands | Ensemble CV balanced acc | CV std | Final test skipped |
| --- | ---: | ---: | ---: | ---: | --- |
| `recdrop4` | 29 | 4 | 0.7956 | 0.0839 | yes |
| `recdrop5` | 30 | 4 | 0.7956 | 0.0839 | yes |

Missing within this partial batch:

- `recdrop7` for `w30_s15`, `chcum80min10`, `bandk4`.
- The combined `drop_compare_summary_...formal_balacc_w30_s15_chcum80min10_bandk4.csv`
  summary file is not complete because `recdrop7` was not finished.

## Remaining Work

Remaining full grid cells:

1. Finish `w30_s15`, `chcum80min10`, `bandk4` for `recdrop7`.
2. Run all four `w40_s20` channel/band batches.
3. Run all four `w60_s60` channel/band batches.

Total remaining disease-model cells:

- 1 partial drop cell + 8 full batches * 3 drops = 25 drop-level runs.

## Resume Commands

First finish the partial batch with only the missing drop:

```bash
MPLCONFIGDIR=/private/tmp .venv/bin/python -W ignore scripts/run_drop_mode_comparison.py \
  --raw-payload data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl \
  --base-features data/processed/unified_features_cut_bands_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz.pkl \
  --base-tag expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz \
  --run-tag formal_balacc_w30_s15_chcum80min10_bandk4 \
  --model-set gb3 \
  --primary-metric balanced_accuracy \
  --drop-modes recdrop7 \
  --precomputed-drop-features recdrop7:data/processed/unified_features_cut_bands_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_formal_recdrop7.pkl \
  --config-overrides recdrop7:w30_s15 \
  --channel-select-mode cumulative \
  --channel-cumulative 0.80 \
  --channel-min-n 10 \
  --manual-band-k recdrop7:4 \
  --n-candidates 25 \
  --base-seed 42 \
  --param-profile current \
  --boosting-rounds 500 \
  --early 45 \
  --ens-num 3 \
  --overfit-penalty-weight 0.58 \
  --candidate-selection-rule gate_additive \
  --candidate-min-val-acc 0.76 \
  --candidate-max-gap 0.12 \
  --candidate-min-train-acc 0.84 \
  --candidate-gap-scale 0.30 \
  --candidate-val-std-scale 0.20 \
  --skip-final-test \
  --ensemble-min-val-delta 0.08 \
  --ensemble-max-gap 0.12 \
  --ensemble-max-per-model-type 2
```

Then continue with the remaining window batches. The current wrapper
`scripts/run_formal_expanded_gb3_grid.py` starts from the beginning, so either
add a resume option before using it again or run the remaining commands in
batches. Do not rerun held-out final test.

## Checks Before Resuming

1. Confirm no formal grid Python process is already running.
2. Confirm `--skip-final-test` is present.
3. Confirm `--primary-metric balanced_accuracy` is present.
4. Confirm formal `recdropN` names are used, not historical `dropN`.
5. Do not use held-out Jim/UNM test performance for any choice.
