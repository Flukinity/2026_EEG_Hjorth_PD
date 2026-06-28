# Reference Paper Alignment Audit

Date: 2026-06-25

Purpose: clarify which PDF should be treated as the methodological reference
for each part of the EEG-Hjorth project. This audit was triggered because the
term "original paper" had been used ambiguously across the project.

## Local PDF Classification

| Local PDF | Title / topic | Hjorth | PD | GBDT | Proper role in this project |
|---|---:|---:|---:|---:|---|
| `papers/1-s2.0-S1353802022000190.pdf` | Predicting Parkinson's disease using gradient boosting decision tree models with EEG signals | Yes | Yes | Yes | Direct Hjorth-PD-GBDT reference. Use for PD/Hjorth/GBDT feature-family and paper-faithful 0-30 Hz / 2-Hz-bin decisions. |
| `papers/Lee 그리고 Lee - 2025 - Diagnosis of Alzheimer’s Disease and Frontotempora.pdf` | Diagnosis of Alzheimer's Disease and Frontotemporal Dementia from EEG signals | Yes | No | No | Broader Hjorth-neurodegeneration context only. Do not use as direct PD/GBDT evidence or as the reporting-style target for this PD report. |
| `papers/1-s2.0-S1353802020306672.pdf` | Linear predictive coding distinguishes spectral EEG features of Parkinson's disease | No | Yes | No | PD EEG external context/data-split context. Do not use as direct Hjorth/GBDT evidence. |

## Main Conclusion

The direct `Hjorth + PD + GBDT` paper is
`papers/1-s2.0-S1353802022000190.pdf`.

Therefore, previous experiment-design decisions that used this PDF as the
paper-faithful Hjorth-PD-GBDT source are not automatically invalidated.
However, all project documents should stop using the ambiguous phrase
"original paper" without qualification.

Recommended terminology:

- `Hjorth-PD-GBDT reference paper`: `1-s2.0-S1353802022000190.pdf`
- `Lee & Lee 2025 AD/FTD Hjorth paper`: the IEEE AD/FTD paper; context only,
  not the style or design reference for this PD report
- `Anjum et al. 2020 LEAPD paper`: the PD LPC/LEAPD paper
- `paper-like split`: the local train/test split that was built to compare
  against the Hjorth-PD-GBDT reference paper, not necessarily a complete
  replication.

## Potentially Affected Areas

### Not affected / still aligned

- Using Hjorth Activity, Mobility, and Complexity as the feature family for PD
  classification remains aligned with the direct Hjorth-PD-GBDT reference.
- Comparing GBDT-family models remains aligned with the direct Hjorth-PD-GBDT
  reference.
- The 0-30 Hz / 2-Hz-bin feature representation remains aligned with the direct
  Hjorth-PD-GBDT reference.
- Held-out-site evaluation against a second institution remains aligned with
  the broader PD EEG validation setup.
- The stricter subject-wise CV, train-fitted preprocessing, balanced accuracy,
  and leakage safeguards are methodological additions and do not depend on the
  Lee & Lee 2025 AD/FTD paper.

### Needs wording correction

- Any phrase such as "original paper", "motivating paper", "reference paper",
  or "paper-faithful" must specify whether it refers to the Hjorth-PD-GBDT
  reference paper or the Lee & Lee 2025 AD/FTD paper.
- The professor-facing report should not imply that Lee & Lee 2025 is the
  direct PD/GBDT source.
- Figure and reference style for the current professor-facing PD report should
  follow the direct Hjorth-PD-GBDT reference paper unless the user explicitly
  requests a different journal/style target later.

### Needs document/script audit

- `reports/professor_report_final_results_methods.md`
- `reports/report_figures/figure_captions.md`
- `reports/literature_basis_for_experiment_design.md`
- `reports/pipeline_literature_alignment_check.md`
- `docs/decisions.md`
- `docs/decision_log.md`
- Any report that says "original paper" or "paper-faithful" without naming the
  PDF or citation.

## Immediate Safety Rule

Until this terminology audit is complete:

- Do not run new training based on "original paper" assumptions.
- Do not finalize professor/manuscript wording using the ambiguous phrase
  "original paper".
- Do not change already generated final-test results; this is a documentation
  and rationale-alignment issue unless a concrete design mismatch is found.
