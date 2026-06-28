# Handoff

## Project State

The current EEG-Hjorth-PD project phase is complete. The final report package
has been generated, the reference-paper citation alignment was checked, and no
training/final-test process is running.

## Key Files To Read First

1. `AGENTS.md`
2. `docs/project_status.md`
3. `docs/working_memory.md`
4. `reports/reference_paper_alignment_audit.md`
5. `reports/professor_report_final_results_methods.md`

## Final Artifacts

- `reports/professor_report_final_results_methods.docx`
- `reports/professor_report_final_results_methods.md`
- `reports/final_report_eps/`
- `reports/final_test_results_table.csv`
- `reports/report_figures/`
- `reports/report_figures/figure_captions.md`

## Confirmed Decisions

- Use `1-s2.0-S1353802022000190.pdf` as the direct Hjorth + PD + GBDT
  reference paper.
- Keep original and expanded dataset results distinct.
- Treat the closed report as the current final package.
- Do not add new held-out final-test targets, cross-model ensembles, or tuning
  runs to this package after seeing final-test results.

## Not Committed By Default

- Large execution logs such as `reports/frozen_per_model_final_tests.log`.
- Large QC report directories such as `reports/qc/`.
- Large generated data/model artifacts under `data/`.

## Possible Future Work

- Start a new, explicitly approved phase if the user wants canonical-band,
  0.3-40 Hz, GSP, or additional external-validation experiments.
- Rebuild figures/report only if wording or formatting changes are requested;
  do not change the reported row set without a new study-design approval.

