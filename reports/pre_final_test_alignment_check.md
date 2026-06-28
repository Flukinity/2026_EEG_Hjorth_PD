# Pre-Final-Test Alignment Check

Date: 2026-06-24

Status: PASS

Held-out final test has not been run for the frozen target set. This report checks the full target-selection scope before any approved final-test execution.

## Checks

- **PASS** `per-model freeze table exists`: reports/formal_modelwise_best_per_model_freeze_candidates.csv
- **PASS** `per-model row count`: rows=40, expected=40
- **PASS** `eligible/ineligible counts`: eligible=16, ineligible=24
- **PASS** `eligible candidates per condition`: {('expanded', 'channel'): 4, ('expanded', 'global'): 4, ('paper', 'channel'): 4, ('paper', 'global'): 4}
- **PASS** `per-model candidates final test skipped`: all selected rows final_test_skipped=True
- **PASS** `ensemble freeze matches per-model selected set`: {'both': 16, 'left_only': 0, 'right_only': 0}
- **PASS** `within-model ensemble k frozen to 1`: k_values=[np.int64(1)], rows=16
- **PASS** `size-curve final test skipped`: curve_rows=69
- **PASS** `formal artifact alignment passed`: expanded_global_qc=passed train=97 test=56 zero_train=0; expanded_channel_qc=passed train=97 test=56 zero_train=0; paper_global_qc=passed train=54 test=28 zero_train=0; paper_channel_qc=passed train=54 test=28 zero_train=0
- **PASS** `no final-test output artifacts exist`: none
- **PASS** `premature final-test invalidation note exists`: reports/preprocessing_audit/invalidated_premature_final_test_attempt.md
- **PASS** `final-test runner guard blocks without approval flag`: Refusing to run held-out final test without --allow-final-test. Confirm per-model and ensemble freeze decisions before using this flag.
- **PASS** `proposed final-test target set generated`: reports/proposed_final_test_target_set_per_model.csv, rows=16

## Proposed Final-Test Target Set

- Target source: `reports/proposed_final_test_target_set_per_model.csv`
- Target count: 16 eligible per-model best-single candidates.
- Ineligible models remain in `reports/formal_modelwise_best_per_model_freeze_candidates.csv` as audit evidence.
- Within-model ensemble size-curve selected `k=1` for all eligible candidates, so no separate within-model ensemble target is promoted.
- Cross-model ensemble remains secondary/sensitivity and is not included unless explicitly approved before final test.

## Gate Before Final Test

Do not run held-out final test until the user explicitly approves the target set. The runner requires `--allow-final-test`.
