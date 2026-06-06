# Experiment State

Use this as the compact experiment ledger. Record only verified state; use `TBD` when output has not been checked.

| Experiment | Status | Dataset | Features | Model Set | Split / Metric | Key Result | Notes |
|---|---|---|---|---|---|---|---|
| formal expanded GB3 grid: `w30_s15/chcum60/bandk3` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | summary file exists | Held-out final test skipped |
| formal expanded GB3 grid: `w30_s15/chcum60/bandk4` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | summary file exists | Held-out final test skipped |
| formal expanded GB3 grid: `w30_s15/chcum80/bandk3` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | summary file exists | Held-out final test skipped |
| formal expanded GB3 grid: `w30_s15/chcum80/bandk4` | partial / needs aggregation check | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | `recdrop7` rerun summary exists | Earlier recdrop4/5 artifacts exist; aggregate JSON/result files carefully |
| formal expanded GB3 grid: `w40_s20/chcum60/bandk3` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | best in batch: `recdrop5` CV BA 0.8167 | Held-out final test skipped |
| formal expanded GB3 grid: `w40_s20/chcum60/bandk4` | complete | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | best in batch: `recdrop5` CV BA 0.7967 | Held-out final test skipped |
| formal expanded GB3 grid: `w40_s20/chcum80/bandk3` | running / restarted | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | TBD | Battery shutdown interrupted earlier attempt before summary |
| formal expanded GB3 grid: `w40_s20/chcum80/bandk4` | pending | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | TBD | Run after `bandk3` |
| formal expanded GB3 grid: `w60_s60/*` | pending | expanded Iowa-train / Jim-test payload | Hjorth, 0.3-30 Hz, 0-30 Hz | GB3 | subject-wise train-CV, balanced accuracy | TBD | Four batches remain |

## Running Batch Caution

Do not delete, move, rename, merge, or clean markdown/result files while the formal grid process is running.
