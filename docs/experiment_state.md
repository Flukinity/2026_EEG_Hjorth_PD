# Experiment State

Use this as the compact experiment ledger. Record only verified state; use `TBD` when output has not been checked.

## Current Policy Note

Primary pipeline selection now requires no-channel-drop artifacts. Saved
drop/recdrop rows below are retained as exploratory sensitivity diagnostics and
must not be used as primary freeze evidence unless the user explicitly changes
the study policy.

| Experiment | Status | Dataset | Features | Model Set | Split / Metric | Key Result | Notes |
|---|---|---|---|---|---|---|---|
| formal expanded GB3 grid: `w30_s15/chcum60/bandk3` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | summary file exists | Held-out final test skipped |
| formal expanded GB3 grid: `w30_s15/chcum60/bandk4` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | summary file exists | Held-out final test skipped |
| formal expanded GB3 grid: `w30_s15/chcum80/bandk3` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | summary file exists | Held-out final test skipped |
| formal expanded GB3 grid: `w30_s15/chcum80/bandk4` | complete via split summaries | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | all three drops available; best CV BA 0.7956 | `recdrop7` in original summary; `recdrop4/5` in `*_missing_recdrop45.csv` |
| formal expanded GB3 grid: `w40_s20/chcum60/bandk3` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | best in batch: `recdrop5` CV BA 0.8167 | Held-out final test skipped |
| formal expanded GB3 grid: `w40_s20/chcum60/bandk4` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | best in batch: `recdrop5` CV BA 0.7967 | Held-out final test skipped |
| formal expanded GB3 grid: `w40_s20/chcum80/bandk3` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | best in batch: `recdrop5` CV BA 0.8056 | Held-out final test skipped |
| formal expanded GB3 grid: `w40_s20/chcum80/bandk4` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | best in batch: `recdrop4` CV BA 0.8056 | Held-out final test skipped |
| formal expanded GB3 grid: `w60_s60/chcum60/bandk3` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | best in batch: `recdrop7` CV BA 0.7856 | Held-out final test skipped |
| formal expanded GB3 grid: `w60_s60/chcum60/bandk4` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | best in batch: `recdrop4` CV BA 0.7844 | Held-out final test skipped |
| formal expanded GB3 grid: `w60_s60/chcum80/bandk3` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | best in batch: `recdrop7` CV BA 0.7933 | Held-out final test skipped |
| formal expanded GB3 grid: `w60_s60/chcum80/bandk4` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | best in batch: `recdrop7` CV BA 0.7933 | Held-out final test skipped |
| formal expanded GB3 multiplicative sensitivity | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | no-retraining rescore of saved train-CV candidate tables | primary winner rank 4 under multiplicative; top remains `w40_s20/chcum60min10` family | Held-out final test skipped |
| formal expanded all6 grid | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | all6 | subject-wise train-CV, balanced accuracy | 36 rows; top tie CV BA 0.8256; lower std favors `w40_s20/chcum60min10/bandk3/recdrop5` | 23 eligible, 13 ineligible; held-out final test skipped |
| formal original GB3 grid | complete | original/paper-like payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | 36 rows; top CV BA 0.8767 at `w60_s60/chcum60min10/bandk4/drop4` | 22 eligible, 14 ineligible; held-out final test skipped |
| formal original all6 grid | complete | original/paper-like payload | Hjorth, 0.3-30 Hz, 0-30 Hz | all6 | subject-wise train-CV, balanced accuracy | 36 rows; top CV BA 0.8633 at `w60_s60/chcum60min10/bandk3/drop4` | 19 eligible, 17 ineligible; held-out final test skipped |
| search-budget sensitivity n=50 | complete | expanded and original tracks | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3/all6 | subject-wise train-CV, balanced accuracy | Expanded GB3/all6 and original GB3 winners stable; original all6 CV BA decreased from 0.8633 to 0.8467 | Targeted winner-setting sensitivity only; held-out final test skipped |
| primary no-drop expanded GB3 grid | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz, no channel drop | GB3 | subject-wise train-CV, balanced accuracy | 12 rows; best completed CV BA 0.7956; one row ineligible | `reports/primary_nodrop_expanded_gb3_grid_summary.md`; held-out final test skipped |

## Running Batch Caution

No formal grid batch is currently running. Do not use held-out final test results until the train-CV selection is explicitly frozen.
