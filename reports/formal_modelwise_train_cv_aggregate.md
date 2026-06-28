# Formal Model-Wise Train-CV Aggregation

Generated from current formal `w20_s5`, no-channel-drop, train-CV summary CSVs.
Held-out final test outputs were not used for aggregation.

## Scope

- Total rows aggregated: 392
- Sources: native-importance summaries for LogReg/LDA/SVM/RF/ExtraTrees/LGBM/XGB/CatBoost; all-feature summaries for GNB/KNN.
- Metric: subject-level CV balanced accuracy when a row is `completed`.

## Status Counts

| dataset  | scaler_scope | model_group          | model      | result_status | n  |
| -------- | ------------ | -------------------- | ---------- | ------------- | -- |
| expanded | channel      | all_feature_baseline | GNB        | ineligible    | 1  |
| expanded | channel      | all_feature_baseline | KNN        | ineligible    | 1  |
| expanded | channel      | boosted              | CatBoost   | completed     | 2  |
| expanded | channel      | boosted              | CatBoost   | ineligible    | 10 |
| expanded | channel      | boosted              | LGBM       | ineligible    | 12 |
| expanded | channel      | boosted              | XGB        | ineligible    | 12 |
| expanded | channel      | classical            | ExtraTrees | completed     | 12 |
| expanded | channel      | classical            | LDA        | ineligible    | 12 |
| expanded | channel      | classical            | LogReg     | ineligible    | 12 |
| expanded | channel      | classical            | RF         | completed     | 10 |
| expanded | channel      | classical            | RF         | ineligible    | 2  |
| expanded | channel      | classical            | SVM        | completed     | 2  |
| expanded | channel      | classical            | SVM        | ineligible    | 10 |
| expanded | global       | all_feature_baseline | GNB        | ineligible    | 1  |
| expanded | global       | all_feature_baseline | KNN        | ineligible    | 1  |
| expanded | global       | boosted              | CatBoost   | completed     | 5  |
| expanded | global       | boosted              | CatBoost   | ineligible    | 7  |
| expanded | global       | boosted              | LGBM       | ineligible    | 12 |
| expanded | global       | boosted              | XGB        | ineligible    | 12 |
| expanded | global       | classical            | ExtraTrees | completed     | 12 |
| expanded | global       | classical            | LDA        | ineligible    | 12 |
| expanded | global       | classical            | LogReg     | ineligible    | 12 |
| expanded | global       | classical            | RF         | completed     | 10 |
| expanded | global       | classical            | RF         | ineligible    | 2  |
| expanded | global       | classical            | SVM        | completed     | 2  |
| expanded | global       | classical            | SVM        | ineligible    | 10 |
| paper    | channel      | all_feature_baseline | GNB        | ineligible    | 1  |
| paper    | channel      | all_feature_baseline | KNN        | ineligible    | 1  |
| paper    | channel      | boosted              | CatBoost   | ineligible    | 12 |
| paper    | channel      | boosted              | LGBM       | ineligible    | 12 |
| paper    | channel      | boosted              | XGB        | ineligible    | 12 |
| paper    | channel      | classical            | ExtraTrees | completed     | 7  |
| paper    | channel      | classical            | ExtraTrees | ineligible    | 5  |
| paper    | channel      | classical            | LDA        | completed     | 4  |
| paper    | channel      | classical            | LDA        | ineligible    | 8  |
| paper    | channel      | classical            | LogReg     | completed     | 2  |
| paper    | channel      | classical            | LogReg     | ineligible    | 10 |
| paper    | channel      | classical            | RF         | completed     | 4  |
| paper    | channel      | classical            | RF         | ineligible    | 8  |
| paper    | channel      | classical            | SVM        | ineligible    | 12 |
| paper    | global       | all_feature_baseline | GNB        | ineligible    | 1  |
| paper    | global       | all_feature_baseline | KNN        | ineligible    | 1  |
| paper    | global       | boosted              | CatBoost   | ineligible    | 12 |
| paper    | global       | boosted              | LGBM       | ineligible    | 12 |
| paper    | global       | boosted              | XGB        | ineligible    | 12 |
| paper    | global       | classical            | ExtraTrees | completed     | 7  |
| paper    | global       | classical            | ExtraTrees | ineligible    | 5  |
| paper    | global       | classical            | LDA        | completed     | 4  |
| paper    | global       | classical            | LDA        | ineligible    | 8  |
| paper    | global       | classical            | LogReg     | completed     | 2  |
| paper    | global       | classical            | LogReg     | ineligible    | 10 |
| paper    | global       | classical            | RF         | completed     | 4  |
| paper    | global       | classical            | RF         | ineligible    | 8  |
| paper    | global       | classical            | SVM        | ineligible    | 12 |

## Best Completed Row Per Dataset/Scaling Scope

| dataset  | scaler_scope | model      | model_group | channel_rule | band_rule | cv_balanced_accuracy | cv_std             | best_candidate_gap | final_test_skipped |
| -------- | ------------ | ---------- | ----------- | ------------ | --------- | -------------------- | ------------------ | ------------------ | ------------------ |
| expanded | channel      | ExtraTrees | classical   | chcum60min10 | bandk3    | 0.8255555555555556   | 0.0683672002796229 | 0.0262696806117856 | True               |
| expanded | global       | CatBoost   | boosted     | chcum60min10 | bandk4    | 0.8266666666666665   | 0.0426585640454499 | 0.1112483130904185 | True               |
| paper    | channel      | LDA        | classical   | chelbowmin10 | bandk4    | 0.89                 | 0.0454606056566195 | 0.104025974025974  | True               |
| paper    | global       | LDA        | classical   | chelbowmin10 | bandk4    | 0.89                 | 0.0454606056566195 | 0.104025974025974  | True               |

## Top Completed Rows Overall

| dataset  | scaler_scope | model      | model_group | channel_rule | band_rule     | cv_balanced_accuracy | cv_std             | best_candidate_gap | final_test_skipped | summary_file                                                                                                                                                                                                                                             |
| -------- | ------------ | ---------- | ----------- | ------------ | ------------- | -------------------- | ------------------ | ------------------ | ------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| paper    | channel      | LDA        | classical   | chelbowmin10 | bandk4        | 0.89                 | 0.0454606056566195 | 0.104025974025974  | True               | data/processed/drop_compare_summary_paper_trainfit_channel_0p3_30_0_30hz_mildqc_modelwise_nodrop_balacc_paper_channel_mildqc_lda_w20_s5_chelbowmin10_bandk4_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv           |
| paper    | global       | LDA        | classical   | chelbowmin10 | bandk4        | 0.89                 | 0.0454606056566195 | 0.104025974025974  | True               | data/processed/drop_compare_summary_paper_trainfit_global_0p3_30_0_30hz_mildqc_modelwise_nodrop_balacc_paper_global_mildqc_lda_w20_s5_chelbowmin10_bandk4_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv             |
| paper    | channel      | LogReg     | classical   | chcum60min10 | bandelbowmin3 | 0.89                 | 0.1348249894410445 | 0.1099999999999999 | True               | data/processed/drop_compare_summary_paper_trainfit_channel_0p3_30_0_30hz_mildqc_modelwise_nodrop_balacc_paper_channel_mildqc_logreg_w20_s5_chcum60min10_bandelbowmin3_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv |
| paper    | channel      | LogReg     | classical   | chcum60min10 | bandk3        | 0.89                 | 0.1348249894410445 | 0.1099999999999999 | True               | data/processed/drop_compare_summary_paper_trainfit_channel_0p3_30_0_30hz_mildqc_modelwise_nodrop_balacc_paper_channel_mildqc_logreg_w20_s5_chcum60min10_bandk3_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv        |
| paper    | global       | LogReg     | classical   | chcum60min10 | bandelbowmin3 | 0.89                 | 0.1348249894410445 | 0.1099999999999999 | True               | data/processed/drop_compare_summary_paper_trainfit_global_0p3_30_0_30hz_mildqc_modelwise_nodrop_balacc_paper_global_mildqc_logreg_w20_s5_chcum60min10_bandelbowmin3_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv   |
| paper    | global       | LogReg     | classical   | chcum60min10 | bandk3        | 0.89                 | 0.1348249894410445 | 0.1099999999999999 | True               | data/processed/drop_compare_summary_paper_trainfit_global_0p3_30_0_30hz_mildqc_modelwise_nodrop_balacc_paper_global_mildqc_logreg_w20_s5_chcum60min10_bandk3_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv          |
| paper    | channel      | LDA        | classical   | chelbowmin10 | bandelbowmin3 | 0.8699999999999999   | 0.1127435635019184 | 0.1021212121212121 | True               | data/processed/drop_compare_summary_paper_trainfit_channel_0p3_30_0_30hz_mildqc_modelwise_nodrop_balacc_paper_channel_mildqc_lda_w20_s5_chelbowmin10_bandelbowmin3_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv    |
| paper    | global       | LDA        | classical   | chelbowmin10 | bandelbowmin3 | 0.8699999999999999   | 0.1127435635019184 | 0.1021212121212121 | True               | data/processed/drop_compare_summary_paper_trainfit_global_0p3_30_0_30hz_mildqc_modelwise_nodrop_balacc_paper_global_mildqc_lda_w20_s5_chelbowmin10_bandelbowmin3_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv      |
| paper    | channel      | ExtraTrees | classical   | chelbowmin10 | bandk3        | 0.86                 | 0.0910433352249844 | 0.0905627705627702 | True               | data/processed/drop_compare_summary_paper_trainfit_channel_0p3_30_0_30hz_mildqc_modelwise_nodrop_balacc_paper_channel_mildqc_extratrees_w20_s5_chelbowmin10_bandk3_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv    |
| paper    | global       | ExtraTrees | classical   | chelbowmin10 | bandk3        | 0.86                 | 0.0910433352249844 | 0.0905627705627702 | True               | data/processed/drop_compare_summary_paper_trainfit_global_0p3_30_0_30hz_mildqc_modelwise_nodrop_balacc_paper_global_mildqc_extratrees_w20_s5_chelbowmin10_bandk3_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv      |
| paper    | channel      | ExtraTrees | classical   | chelbowmin10 | bandk4        | 0.8566666666666667   | 0.0891939210683976 | 0.0586147186147185 | True               | data/processed/drop_compare_summary_paper_trainfit_channel_0p3_30_0_30hz_mildqc_modelwise_nodrop_balacc_paper_channel_mildqc_extratrees_w20_s5_chelbowmin10_bandk4_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv    |
| paper    | global       | ExtraTrees | classical   | chelbowmin10 | bandk4        | 0.8566666666666667   | 0.0891939210683976 | 0.0586147186147185 | True               | data/processed/drop_compare_summary_paper_trainfit_global_0p3_30_0_30hz_mildqc_modelwise_nodrop_balacc_paper_global_mildqc_extratrees_w20_s5_chelbowmin10_bandk4_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv      |
| expanded | global       | CatBoost   | boosted     | chcum60min10 | bandk4        | 0.8266666666666665   | 0.0426585640454499 | 0.1112483130904185 | True               | data/processed/drop_compare_summary_expglob_rescue_qcfail_modelwise_nodrop_balacc_expglob_rescue_qcfail_catboost_w20_s5_chcum60min10_bandk4_literature_bounded_gate_ba_parsimony_n60_seed42_boosted_w20s5_lit_gateba_n60.csv                             |
| expanded | channel      | ExtraTrees | classical   | chcum60min10 | bandk3        | 0.8255555555555556   | 0.0683672002796229 | 0.0262696806117856 | True               | data/processed/drop_compare_summary_expchan_rescue_qcfail_modelwise_nodrop_balacc_expchan_rescue_qcfail_extratrees_w20_s5_chcum60min10_bandk3_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv                         |
| expanded | global       | ExtraTrees | classical   | chcum60min10 | bandk3        | 0.8255555555555556   | 0.0683672002796229 | 0.0262696806117856 | True               | data/processed/drop_compare_summary_expglob_rescue_qcfail_modelwise_nodrop_balacc_expglob_rescue_qcfail_extratrees_w20_s5_chcum60min10_bandk3_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv                         |
| expanded | global       | ExtraTrees | classical   | chcum80min10 | bandelbowmin3 | 0.8255555555555556   | 0.0683672002796229 | 0.0289687359424201 | True               | data/processed/drop_compare_summary_expglob_rescue_qcfail_modelwise_nodrop_balacc_expglob_rescue_qcfail_extratrees_w20_s5_chcum80min10_bandelbowmin3_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv                  |
| expanded | global       | ExtraTrees | classical   | chcum80min10 | bandk4        | 0.8255555555555556   | 0.0683672002796229 | 0.0289687359424201 | True               | data/processed/drop_compare_summary_expglob_rescue_qcfail_modelwise_nodrop_balacc_expglob_rescue_qcfail_extratrees_w20_s5_chcum80min10_bandk4_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv                         |
| expanded | global       | ExtraTrees | classical   | chcum80min10 | bandk3        | 0.8255555555555556   | 0.0683672002796229 | 0.0666419253261357 | True               | data/processed/drop_compare_summary_expglob_rescue_qcfail_modelwise_nodrop_balacc_expglob_rescue_qcfail_extratrees_w20_s5_chcum80min10_bandk3_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv                         |
| expanded | channel      | ExtraTrees | classical   | chcum80min10 | bandk3        | 0.8255555555555556   | 0.0767873446363155 | 0.0632264957264958 | True               | data/processed/drop_compare_summary_expchan_rescue_qcfail_modelwise_nodrop_balacc_expchan_rescue_qcfail_extratrees_w20_s5_chcum80min10_bandk3_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv                         |
| expanded | channel      | ExtraTrees | classical   | chcum60min10 | bandelbowmin3 | 0.8244444444444443   | 0.105736686696625  | 0.0601428250112461 | True               | data/processed/drop_compare_summary_expchan_rescue_qcfail_modelwise_nodrop_balacc_expchan_rescue_qcfail_extratrees_w20_s5_chcum60min10_bandelbowmin3_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv                  |
| expanded | channel      | ExtraTrees | classical   | chcum60min10 | bandk4        | 0.8244444444444443   | 0.105736686696625  | 0.0601428250112461 | True               | data/processed/drop_compare_summary_expchan_rescue_qcfail_modelwise_nodrop_balacc_expchan_rescue_qcfail_extratrees_w20_s5_chcum60min10_bandk4_literature_bounded_gate_ba_parsimony_n60_seed42_classical_w20s5_lit_gateba_n60.csv                         |
| expanded | global       | CatBoost   | boosted     | chelbowmin10 | bandelbowmin3 | 0.8166666666666667   | 0.0524698620138559 | 0.115921052631579  | True               | data/processed/drop_compare_summary_expglob_rescue_qcfail_modelwise_nodrop_balacc_expglob_rescue_qcfail_catboost_w20_s5_chelbowmin10_bandelbowmin3_literature_bounded_gate_ba_parsimony_n60_seed42_boosted_w20s5_lit_gateba_n60.csv                      |
| expanded | global       | CatBoost   | boosted     | chelbowmin10 | bandk3        | 0.8166666666666667   | 0.0524698620138559 | 0.115921052631579  | True               | data/processed/drop_compare_summary_expglob_rescue_qcfail_modelwise_nodrop_balacc_expglob_rescue_qcfail_catboost_w20_s5_chelbowmin10_bandk3_literature_bounded_gate_ba_parsimony_n60_seed42_boosted_w20s5_lit_gateba_n60.csv                             |
| expanded | global       | CatBoost   | boosted     | chcum60min10 | bandelbowmin3 | 0.8166666666666667   | 0.0524698620138559 | 0.1185526315789475 | True               | data/processed/drop_compare_summary_expglob_rescue_qcfail_modelwise_nodrop_balacc_expglob_rescue_qcfail_catboost_w20_s5_chcum60min10_bandelbowmin3_literature_bounded_gate_ba_parsimony_n60_seed42_boosted_w20s5_lit_gateba_n60.csv                      |
| expanded | global       | CatBoost   | boosted     | chcum60min10 | bandk3        | 0.8166666666666667   | 0.0524698620138559 | 0.1185526315789475 | True               | data/processed/drop_compare_summary_expglob_rescue_qcfail_modelwise_nodrop_balacc_expglob_rescue_qcfail_catboost_w20_s5_chcum60min10_bandk3_literature_bounded_gate_ba_parsimony_n60_seed42_boosted_w20s5_lit_gateba_n60.csv                             |

## Notes

- Rows marked `ineligible` failed the pre-specified gates and are retained for audit, not model freeze.
- `final_test_skipped` should remain `True` for every row before final model selection is frozen.
- Near-tie and seed-stability review should be planned from this aggregate before any held-out final-test run.
