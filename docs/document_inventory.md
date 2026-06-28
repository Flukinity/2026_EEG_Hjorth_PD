# Document Inventory

Last updated: 2026-06-28

Purpose: identify which markdown files are active/tracked versus historical,
reference, library, or future-use material. This prevents stale documents from
silently influencing formal runs.

## Rule

Only documents listed as **active/tracked** below must be kept aligned with the
current project state. Other markdown files may be preserved for provenance,
reporting, or future work, but they are not authoritative unless explicitly
promoted into the active/tracked list.

If a future session uses a non-active document as the basis for a formal
decision, first either:

1. promote it here and update `docs/repository_index.md`, or
2. treat it as historical/reference only and verify against active documents.

## Active / Tracked

These must stay aligned when project phase, final artifact paths, policy, or
formal execution state changes. For the closed 2026-06-28 report package, these
identify the final state rather than an active training plan.

- `AGENTS.md`
- `docs/project_status.md`
- `docs/working_memory.md`
- `docs/experiment_state.md`
- `docs/decisions.md`
- `docs/decision_log.md`
- `docs/status_update_protocol.md`
- `docs/repository_index.md`
- `docs/script_map.md`
- `reports/model_wise_execution_plan.md`
- `reports/reference_paper_alignment_audit.md`
- `reports/professor_report_final_results_methods.md`
- `reports/final_test_results_table.csv`
- `reports/preprocessing_audit/script_alignment_checklist.md`
- `reports/preprocessing_audit/artifact_threshold_family_decision.md`
- `reports/preprocessing_audit/invalidated_runs_before_script_alignment.md`
- `reports/preprocessing_audit/qc_ladder_stop_rule_summary.md`
- `reports/preprocessing_audit/qc_ladder_stop_rule_with_qcfail_exclusion_summary.md`
- `reports/preprocessing_audit/formal_artifact_alignment_check.json`
- `reports/hpo_ensemble_search_space_policy.md`
- `reports/literature_basis_for_experiment_design.md`
- `reports/pipeline_literature_alignment_check.md`
- `reports/publication_sanity_check.md`

## Active When Relevant

These are tracked only when working in their area. They do not need routine
alignment during model-training execution unless that area is active.

- `docs/closing_routine.md`
- `docs/experiment_sequence.md`
- `docs/experiment_template.md`
- `docs/handoff.md`
- `docs/julia_workflow_memory.md`
- `docs/leakage_checklist.md`
- `docs/refactoring_policy.md`
- `reports/julia_python_bilingual_preprocessing_plan.md`
- `reports/methods_hjorth_qc_rationale.md`
- `reports/preprocessing_audit/hjorth_qc_citation_map.md`
- `reports/preprocessing_audit/leakage_audit_checklist.md`
- `reports/preprocessing_audit/qc_reporting_template.md`
- `reports/report_figures/figure_captions.md`
- `reports/document_editing_handoff.md`

## Historical / Provenance

These preserve past analyses, refactors, exploratory runs, or reporting drafts.
Do not use them as current policy without checking against active/tracked docs.

- `reports/formal_*`
- `reports/primary_nodrop_*`
- `reports/expanded_gb3_*`
- `reports/formal_stage_*`
- `reports/four_track_train_cv_freeze_summary.md`
- `reports/gate_search_space_diagnostic.md`
- `reports/gbdt_search_space_reference_check.md`
- `reports/search_budget_sensitivity_n50.md`
- `reports/tuning_*`
- `reports/refactor_*`
- `reports/overnight_refactor_*`
- `reports/payload_*`
- `reports/scaling_diagnostics*/decision_memo.md`
- `reports/md_policy_alignment_check_*.md`
- `reports/current_project_map.md`
- `reports/method_notes.md`
- `reports/revised_figure_plan.md`
- `reports/leakage_checklist.md`
- `reports/qc/`
- `reports/*.log`

## Library / Archived Memory

Useful for reconstruction, but not active state.

- `docs/working_memory_library_2026_06_14.md`
- `reports/external_literature_audit_pipeline_parameters.md`
- `reports/literature_search_expansion_policy.md`
- `reports/literature_search_logs/*.md`
- `reports/evidence_graded_pipeline_decision_table.md`
- `reports/model_pool_and_heuristic_audit.md`

## Future Use / Do Not Delete Without Approval

- `codex_prompt_eeg_gsp_extension.md`
- `eeg_gsp_ad_pd_literature_pack.md`

## Cleanup Candidates

No markdown file should be deleted only because it is stale. Delete or archive
only after the user approves and after confirming it is not referenced by active
docs, scripts, reports, or the manuscript workflow.
