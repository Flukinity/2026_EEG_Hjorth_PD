# Near-Tie Seed-Stability Summary

Generated from the approved near-tie target list and seed-stability progress file.
Held-out final-test results were not used.

## Status Counts

| condition        | job_status           | n  |
| ---------------- | -------------------- | -- |
| expanded_channel | base_complete        | 19 |
| expanded_channel | complete             | 38 |
| expanded_global  | base_complete        | 16 |
| expanded_global  | complete             | 30 |
| expanded_global  | quarantined_skipped  | 2  |
| expanded_global  | stuck_timeout_killed | 1  |
| paper_channel    | base_complete        | 4  |
| paper_channel    | complete             | 8  |
| paper_global     | base_complete        | 4  |
| paper_global     | complete             | 8  |

## Best Non-Quarantined Target Per Condition

| condition        | model      | channel_rule | band_rule | n_completed_seed_rows | mean_cv_balanced_accuracy | seed_sd_cv_balanced_accuracy | range_cv_balanced_accuracy | mean_best_candidate_gap | has_timeout_or_quarantine |
| ---------------- | ---------- | ------------ | --------- | --------------------- | ------------------------- | ---------------------------- | -------------------------- | ----------------------- | ------------------------- |
| expanded_channel | ExtraTrees | chcum80min10 | bandk3    | 3                     | 0.8255555555555555        | 1.3597399555105182e-16       | 0.0                        | 0.05908269605638026     | False                     |
| expanded_global  | ExtraTrees | chcum80min10 | bandk3    | 3                     | 0.8322222222222223        | 0.005773502691896262         | 0.010000000000000009       | 0.054916029389713496    | False                     |
| paper_channel    | LDA        | chelbowmin10 | bandk4    | 3                     | 0.89                      | 0.0                          | 0.0                        | 0.10402597402597398     | False                     |
| paper_global     | LDA        | chelbowmin10 | bandk4    | 3                     | 0.89                      | 0.0                          | 0.0                        | 0.10402597402597398     | False                     |

## Top Stability Summaries

| condition        | model      | channel_rule | band_rule     | n_completed_seed_rows | mean_cv_balanced_accuracy | seed_sd_cv_balanced_accuracy | range_cv_balanced_accuracy | mean_best_candidate_gap | has_timeout_or_quarantine |
| ---------------- | ---------- | ------------ | ------------- | --------------------- | ------------------------- | ---------------------------- | -------------------------- | ----------------------- | ------------------------- |
| expanded_channel | ExtraTrees | chcum80min10 | bandk3        | 3                     | 0.8255555555555555        | 1.3597399555105182e-16       | 0.0                        | 0.05908269605638026     | False                     |
| expanded_channel | ExtraTrees | chelbowmin10 | bandk3        | 3                     | 0.8225925925925927        | 0.006119522830317853         | 0.011111111111111072       | 0.05292810016494213     | False                     |
| expanded_channel | ExtraTrees | chcum60min10 | bandk3        | 3                     | 0.8222222222222223        | 0.005773502691896327         | 0.01000000000000012        | 0.07745501574448939     | False                     |
| expanded_channel | CatBoost   | chcum60min10 | bandelbowmin3 | 2                     | 0.8216666666666668        | 0.00707106781186556          | 0.01000000000000012        | 0.1006612685560054      | False                     |
| expanded_channel | CatBoost   | chcum60min10 | bandk3        | 2                     | 0.8216666666666668        | 0.00707106781186556          | 0.01000000000000012        | 0.1006612685560054      | False                     |
| expanded_channel | ExtraTrees | chcum60min10 | bandelbowmin3 | 3                     | 0.8214814814814814        | 0.005132002392796707         | 0.008888888888889057       | 0.05369470685260156     | False                     |
| expanded_channel | ExtraTrees | chcum60min10 | bandk4        | 3                     | 0.8214814814814814        | 0.005132002392796707         | 0.008888888888889057       | 0.05369470685260156     | False                     |
| expanded_channel | RF         | chcum60min10 | bandelbowmin3 | 3                     | 0.8188888888888889        | 0.005773502691896327         | 0.01000000000000012        | 0.08897098515519557     | False                     |
| expanded_channel | RF         | chcum60min10 | bandk3        | 3                     | 0.8188888888888889        | 0.005773502691896327         | 0.01000000000000012        | 0.08897098515519557     | False                     |
| expanded_channel | ExtraTrees | chcum80min10 | bandelbowmin3 | 3                     | 0.8151851851851853        | 0.0006415002990996203        | 0.0011111111111111738      | 0.04069313240365866     | False                     |
| expanded_channel | ExtraTrees | chcum80min10 | bandk4        | 3                     | 0.8151851851851853        | 0.0006415002990996203        | 0.0011111111111111738      | 0.04069313240365866     | False                     |
| expanded_channel | ExtraTrees | chelbowmin10 | bandelbowmin3 | 3                     | 0.8151851851851853        | 0.009449889497906015         | 0.018888888888888955       | 0.045867446393762036    | False                     |
| expanded_channel | ExtraTrees | chelbowmin10 | bandk4        | 3                     | 0.8151851851851853        | 0.009449889497906015         | 0.018888888888888955       | 0.045867446393762036    | False                     |
| expanded_channel | RF         | chelbowmin10 | bandelbowmin3 | 3                     | 0.8088888888888889        | 0.005773502691896135         | 0.009999999999999787       | 0.0818938371569949      | False                     |
| expanded_channel | RF         | chelbowmin10 | bandk3        | 3                     | 0.8088888888888889        | 0.005773502691896135         | 0.009999999999999787       | 0.0818938371569949      | False                     |
| expanded_channel | RF         | chcum60min10 | bandk4        | 3                     | 0.8055555555555557        | 1.3597399555105182e-16       | 0.0                        | 0.07801506972559591     | False                     |
| expanded_channel | SVM        | chcum60min10 | bandk3        | 3                     | 0.7999999999999999        | 0.005773502691896262         | 0.010000000000000009       | 0.0694039586144849      | False                     |
| expanded_channel | ExtraTrees | chcum80min10 | bandall       | 3                     | 0.7918518518518519        | 0.015882801216586393         | 0.0311111111111112         | 0.07476945569050823     | False                     |
| expanded_channel | ExtraTrees | chcum60min10 | bandall       | 3                     | 0.7844444444444445        | 0.018291197370171514         | 0.03222222222222226        | 0.07458914379967001     | False                     |
| expanded_global  | ExtraTrees | chcum80min10 | bandk3        | 3                     | 0.8322222222222223        | 0.005773502691896262         | 0.010000000000000009       | 0.054916029389713496    | False                     |
| expanded_global  | ExtraTrees | chcum60min10 | bandk3        | 3                     | 0.8288888888888888        | 0.005773502691896135         | 0.009999999999999787       | 0.077347053531264       | False                     |
| expanded_global  | ExtraTrees | chelbowmin10 | bandk3        | 3                     | 0.8225925925925927        | 0.006119522830317853         | 0.011111111111111072       | 0.0638487779277252      | False                     |
| expanded_global  | CatBoost   | chcum60min10 | bandk4        | 2                     | 0.8216666666666665        | 0.007071067811865403         | 0.009999999999999898       | 0.1060526315789475      | False                     |
| expanded_global  | ExtraTrees | chcum80min10 | bandelbowmin3 | 3                     | 0.8185185185185185        | 0.011239993263328554         | 0.020000000000000018       | 0.03409694107062527     | False                     |
| expanded_global  | ExtraTrees | chcum80min10 | bandk4        | 3                     | 0.8185185185185185        | 0.011239993263328554         | 0.020000000000000018       | 0.03409694107062527     | False                     |
| expanded_global  | CatBoost   | chelbowmin10 | bandelbowmin3 | 2                     | 0.8166666666666667        | 0.0                          | 0.0                        | 0.10947537112010805     | False                     |
| expanded_global  | CatBoost   | chelbowmin10 | bandk3        | 2                     | 0.8166666666666667        | 0.0                          | 0.0                        | 0.10947537112010805     | False                     |
| expanded_global  | RF         | chelbowmin10 | bandk3        | 1                     | 0.8155555555555555        | 0.0                          | 0.0                        | 0.0759997750787224      | True                      |
| expanded_global  | ExtraTrees | chcum60min10 | bandelbowmin3 | 3                     | 0.8148148148148149        | 0.0006415002990994922        | 0.0011111111111109517      | 0.06083745689008844     | False                     |
| expanded_global  | ExtraTrees | chcum60min10 | bandk4        | 3                     | 0.8148148148148149        | 0.0006415002990994922        | 0.0011111111111109517      | 0.06083745689008844     | False                     |

## Notes

- Seed 42 is the original formal aggregate row; seeds 123 and 2026 are added stability checks.
- The quarantined RF target is retained as an execution-feasibility risk, not as performance evidence.
- Rows with timeout/quarantine should not be used as frozen primary candidates without a separate user-approved RF-specific plan.
