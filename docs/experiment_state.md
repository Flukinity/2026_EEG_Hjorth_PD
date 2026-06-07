# Experiment State

Use this as the compact experiment ledger. Record only verified state; use `TBD` when output has not been checked.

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

## Running Batch Caution

No formal grid batch is currently running. Do not use held-out final test results until the train-CV selection is explicitly frozen.
