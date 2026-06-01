# Overnight Refactor Summary

## Completed Phases

- Phase 0: Git safety check, copied `REFRACTOR_OVERNIGHT.md`, created `refactor/project-cleanup` branch.
- Phase 1: Project map.
- Phase 2: Baseline lock from saved outputs.
- Phase 3: Leakage checklist.
- Phase 4: Documentation and agent-rule updates.
- Phase 5: Config template setup.
- Phase 6: Low-risk sanity-check script.
- Phase 7: Low-risk directory scaffolding.

## Files Created

- `REFRACTOR_OVERNIGHT.md`
- `reports/current_project_map.md`
- `reports/refactor_baseline.md`
- `reports/leakage_checklist.md`
- `reports/method_notes.md`
- `reports/overnight_refactor_phase_reports.md`
- `reports/overnight_refactor_summary.md`
- `configs/baseline.yaml`
- `configs/dataset_original.yaml`
- `configs/dataset_expanded.yaml`
- `configs/model_grid.yaml`
- `scripts/check_pipeline_sanity.py`
- `results/experiments/.gitkeep`
- `results/figures/.gitkeep`
- `results/tables/.gitkeep`

## Files Modified

- `README.md`
- `AGENTS.md`

## Files Not Modified Intentionally

- Preprocessing notebooks and scripts.
- Feature extraction code.
- Split logic.
- Class balancing or ratio adjustment logic.
- Model definitions, hyperparameter ranges, early stopping, thresholds, ensemble voting, or metrics.
- Existing result files and figures.
- Existing data files under `data/`.

## Baseline Status

- Baseline is locked from saved outputs and report artifacts.
- No expensive training, feature extraction, adversarial ranking, or model search was rerun.
- A pre-refactor checkpoint commit exists: `82c0ad6 Add EEG PD report handoff and tuning scripts`.

## Reproducibility Improvements

- Added project map, baseline summary, method notes, and leakage checklist.
- Added config templates without wiring them into active code.
- Added a structural sanity-check script.
- Added result subdirectories for future organized outputs.
- Updated README and AGENTS with dataset-distinction and no-overwrite/no-test-tuning rules.

## Leakage-Related Findings

- Subject-wise validation and held-out institution testing remain core requirements.
- Adversarial channel removal should be described as a pre-frozen site-dependence reduction step.
- Site-wise scaling protocol still needs precise wording in final Methods.
- No leakage-related behavior was changed.

## Dataset Distinction Status

- Original/paper-like Figures 1-5 and expanded Figures 6-10 are clearly documented as separate result groups.
- The expanded split should not be described as direct paper reproduction unless train/test direction and cohort differences are stated.

## Sanity Checks Run

- `.venv/bin/python -m py_compile ...`: passed for new/active scripts.
- `.venv/bin/python scripts/check_pipeline_sanity.py`: passed.
- `.venv/bin/python -m pytest`: not run because `pytest` is not installed in the current `.venv`.

## Stopped Items / Requires User Review

- No core logic changes were attempted.
- Exact class-ratio adjustment implementation should be verified before final report wording.
- Exact metric provenance should be reconciled from saved CSVs if final percentages need publication-grade precision.
- Decide whether to keep or ignore untracked `reports/eeg_pd_figures.docx` and `reports/figures/`.

## Recommended Next Step

- Review and commit the documentation/scaffolding changes with:

```text
chore: add refactor baseline documentation and safety checks
```

