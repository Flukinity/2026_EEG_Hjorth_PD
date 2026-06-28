# Standard vs mild QC retention comparison

This comparison uses retained-window counts from feature DBs only. It must not be interpreted as classifier performance. The purpose is to decide whether a QC branch is feasible before model training.

| dataset | scaler | qc_mode | split | configs | min_zero_subjects | median_zero_subjects | max_zero_subjects | max_min_windows | median_total_windows |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| expanded | channel | mild | test | 20 | 0 | 1.000 | 1 | 8 | 482.000 |
| expanded | channel | standard | test | 20 | 1 | 2.000 | 3 | 0 | 414.000 |
| expanded | channel | mild | train | 20 | 1 | 2.000 | 4 | 0 | 610.500 |
| expanded | channel | standard | train | 20 | 3 | 8.500 | 12 | 0 | 531.000 |
| expanded | global | mild | test | 20 | 0 | 1.000 | 1 | 8 | 481.500 |
| expanded | global | standard | test | 20 | 1 | 2.000 | 3 | 0 | 413.000 |
| expanded | global | mild | train | 20 | 1 | 2.000 | 4 | 0 | 610.500 |
| expanded | global | standard | train | 20 | 3 | 8.500 | 12 | 0 | 531.500 |
| paper | channel | mild | test | 20 | 0 | 1.000 | 1 | 4 | 192.000 |
| paper | channel | standard | test | 20 | 2 | 3.000 | 4 | 0 | 164.000 |
| paper | channel | mild | train | 20 | 0 | 0.000 | 0 | 6 | 451.000 |
| paper | channel | standard | train | 20 | 1 | 1.000 | 2 | 0 | 404.000 |
| paper | global | mild | test | 20 | 0 | 1.000 | 1 | 4 | 192.000 |
| paper | global | standard | test | 20 | 2 | 3.000 | 4 | 0 | 164.000 |
| paper | global | mild | train | 20 | 0 | 0.000 | 0 | 6 | 451.000 |
| paper | global | standard | train | 20 | 1 | 1.000 | 2 | 0 | 404.500 |


## Interpretation

- `robust_window_qc_standard` was the initial primary QC branch, but it is not retention-feasible for the formal feature DBs because every checked condition leaves at least one subject with zero retained windows.
- `robust_window_qc_mild` improves retention, but full train/test subject retention appears only for the original/paper dataset under `w20_s5`, `w20_s10`, and `w20_s15` with global or channel train-fitted scaling.
- In the expanded dataset, mild QC still leaves at least one zero-retained training subject, so expanded formal modeling should not proceed until QC-failed subject handling or another pre-specified QC branch is approved.
- These conclusions use retained-window counts only and do not use held-out classification performance.
