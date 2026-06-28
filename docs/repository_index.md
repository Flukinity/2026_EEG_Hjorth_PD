# Repository Index

Purpose: quick navigation map for future sessions. This file is descriptive
only and does not define experiment behavior.

## Highest-Priority Project Instructions

- `AGENTS.md`: operating rules, lifecycle commands, leakage guardrails.
- `docs/decisions.md`: compact active decisions.
- `docs/decision_log.md`: formal human-controlled decision log.
- `docs/handoff.md`: one-screen continuation handoff.
- `docs/working_memory.md`: short current-session memory.
- `docs/working_memory_library_2026_06_14.md`: archived long working-memory
  history. Treat as a library/reference file, not active task state.
- `docs/status_update_protocol.md`: when to update memory, status, decision,
  experiment, and handoff files.
- `docs/document_inventory.md`: classifies markdown files as active/tracked,
  active-when-relevant, historical/provenance, library, or future-use.

## Current Final Package Documents

- `reports/professor_report_final_results_methods.docx`: final Word report.
- `reports/professor_report_final_results_methods.md`: Markdown report source.
- `reports/final_report_eps/`: EPS files collected for reporting/submission.
- `reports/final_test_results_table.csv`: consolidated held-out final-test
  result table for the approved 16 per-model targets.
- `reports/reference_paper_alignment_audit.md`: confirms the direct
  Hjorth-PD-GBDT reference paper and citation alignment.
- `reports/model_wise_execution_plan.md`: formal execution plan used during
  the current project phase; keep for provenance, not as an instruction to
  keep training.
- `reports/pipeline_literature_alignment_check.md`: literature/policy alignment.
- `reports/hpo_ensemble_search_space_policy.md`: HPO and ensemble policy.
- `reports/preprocessing_audit/artifact_threshold_family_decision.md`:
  artifact-QC threshold rationale and candidate set.
- `configs/preprocessing_hjorth_qc.yaml`: current preprocessing/QC config.
- `docs/julia_workflow_memory.md`: project-local Julia/Python workflow memory
  for future Hjorth/GSP artifact-builder work.

## Current Active Code Entry Points

The current report package is closed. Do not run these entry points as part of
the closed phase unless the user opens a new study phase.

- `scripts/rebuild_trainfit_scaling_payload.py`: train-fitted robust-scaling
  payload builder.
- `scripts/build_unified_features_from_payload.py`: feature DB builder; use
  `--artifact-qc-mode robust_window_qc_standard` for primary artifact-QC builds.
  It also supports experimental `--hjorth-backend julia` after Python/Julia
  parity checks.
- `scripts/run_model_wise_no_drop_grid.py`: model-wise native-importance path.
- `scripts/run_model_wise_feature_grid.py`: all-feature path for KNN/GNB.
- `scripts/diagnose_scaling_protocols.py`: scaling diagnostics.
- `scripts/audit_payload_outliers.py`: payload outlier audit.
- `scripts/check_julia_hjorth_parity.py`: synthetic Julia/Python Hjorth parity
  check; skips if Julia is not installed.
- `scripts/check_julia_real_recording_smoke.py`: one-recording Julia/Python
  Hjorth smoke check using the existing raw reader.
- `julia/hjorth_features.jl`: minimal standard-library Julia Hjorth prototype.

## Core Library Areas

- `src/eeg_pd_hjorth/features.py`: bandpass and Hjorth feature formulas.
- `src/eeg_pd_hjorth/payload.py`: payload schema normalization.
- `src/eeg_pd_hjorth/feature_layout.py`: flattened band/channel/Hjorth layout.
- `src/eeg_pd_hjorth/preprocessing/`: leakage-safe preprocessing components.
- `src/eeg_pd_hjorth/pipelines/`: QC/Hjorth pipeline scaffolding.
- `src/eeg_pd_hjorth/reports/`: QC report helpers.

## Tests And Smoke Checks

- `tests/test_artifact_qc.py`
- `tests/test_no_leakage_preprocessing.py`
- `tests/test_hjorth_derivative_boundaries.py`

`pytest` may not be installed in the local venv. Use `py_compile` and explicit
smoke commands when pytest is unavailable.

## Historical Or Exploratory Areas

- `tune2.ipynb`, `tune3.ipynb`, `Adversarial_Validatio.ipynb`: exploratory
  notebook history; do not assume top-to-bottom reproducibility.
- `reports/formal_*`, `reports/primary_nodrop_*`, and older figure captions:
  preserve provenance, but may not reflect the current active policy.
- `scripts/run_drop_mode_comparison.py` and drop/recdrop scripts: exploratory
  sensitivity only unless explicitly re-approved.
- See `docs/document_inventory.md` before using an older markdown report as
  current evidence. Documents not classified as active/tracked are not
  authoritative for formal runs unless promoted first.
- Large logs and `reports/qc/` are provenance artifacts and are intentionally
  ignored by git in the closed package.

## Future / Do Not Delete Without Approval

- `codex_prompt_eeg_gsp_extension.md`
- `eeg_gsp_ad_pd_literature_pack.md`

These are future GSP-extension references.
