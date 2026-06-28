# Working Memory

Short external working memory for the current session. Long historical notes
were archived to `docs/working_memory_library_2026_06_14.md`.

## Current Phase

The current EEG-Hjorth-PD report package is closed as of 2026-06-28. No
training or final-test batch is running. Future work should begin as a new
approved phase rather than continuing to tune the closed report package.

## Final Outputs

- Final professor-facing Word report:
  `reports/professor_report_final_results_methods.docx`
- Markdown source for the report:
  `reports/professor_report_final_results_methods.md`
- EPS figures collected for submission/reporting:
  `reports/final_report_eps/`
- Final held-out result table:
  `reports/final_test_results_table.csv`
- Figure captions and figure assets:
  `reports/report_figures/figure_captions.md`,
  `reports/report_figures/`
- Reference-paper alignment audit:
  `reports/reference_paper_alignment_audit.md`

## Current Validated State

- Direct project reference paper:
  `papers/1-s2.0-S1353802022000190.pdf`.
- Citation [1] in the final report is aligned to the direct Hjorth + PD +
  GBDT paper: Lee et al., Parkinsonism and Related Disorders 95 (2022)
  77-85, DOI `10.1016/j.parkreldis.2022.01.011`.
- Formal pipeline summary: no-channel-drop primary policy, train-fitted
  robust scaling candidates, model-wise train-CV selection, balanced accuracy
  gates with parsimony, and no cross-model ensemble in the final-test target
  set.
- Approved held-out final-test set: 16 per-model best-single candidates.
- Final held-out test completed and consolidated into
  `reports/final_test_results_table.csv`.

## If Resuming Later

1. Read `AGENTS.md`, `docs/project_status.md`, and `docs/handoff.md`.
2. Treat the current report as a closed artifact unless the user explicitly
   opens a new study phase.
3. Do not rerun training, alter final-test targets, or revise model-selection
   policy without a new Plan -> Diff -> Test -> Review approval.
4. Large logs and QC raw reports are provenance artifacts only; do not commit
   them unless explicitly requested.

