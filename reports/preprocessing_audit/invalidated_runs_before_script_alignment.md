# Invalidated Runs Before Script Alignment

Status: invalidated for formal reporting.

Reason: These train-CV runs were started before the script-level alignment
checklist was completed. They did not use held-out final test evaluation, but
they should not be treated as formal experiment results because the execution
entry points and artifact paths had not yet been aligned with the updated
QC-failed-subject exclusion protocol.

## Invalidated run family

Pattern:

`expanded_trainfit_*_0p3_30_0_30hz_rescueqc_qcfail_excluded_modelwise_nodrop_balacc_expanded_*_w20_s5_chcum60min10_bandk3_*_n25_seed42`

Known completed summaries:

- `data/processed/drop_compare_summary_expanded_trainfit_global_0p3_30_0_30hz_rescueqc_qcfail_excluded_modelwise_nodrop_balacc_expanded_gb3_w20_s5_chcum60min10_bandk3_current_n25_seed42.csv`
- `data/processed/drop_compare_summary_expanded_trainfit_channel_0p3_30_0_30hz_rescueqc_qcfail_excluded_modelwise_nodrop_balacc_expanded_gb3_w20_s5_chcum60min10_bandk3_current_n25_seed42.csv`
- `data/processed/drop_compare_summary_expanded_trainfit_global_0p3_30_0_30hz_rescueqc_qcfail_excluded_modelwise_nodrop_balacc_expanded_all6_w20_s5_chcum60min10_bandk3_all6reg_n25_seed42.csv`

Partial artifacts may also exist for the interrupted channel/all6 run.

## Handling rule

- Do not cite these rows in formal results.
- Do not use them for model, feature, threshold, or figure selection.
- They may be kept as an audit trail showing why the workflow was paused.
- Formal training should restart only after `reports/preprocessing_audit/script_alignment_checklist.md`
  is completed.
