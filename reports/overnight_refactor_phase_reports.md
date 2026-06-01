# Overnight Refactor Phase Reports

## Phase 0 Report

### Branch

- Started on `main`.
- Created and switched to `refactor/project-cleanup`.

### Git Status

- Pre-existing untracked files before refactor work:
  - `Codex Refactoring Overnight Instructio.md`
  - `reports/eeg_pd_figures.docx`
  - `reports/figures/`
- `REFRACTOR_OVERNIGHT.md` was created from the instruction file as requested.

### Pre-refactor Checkpoint

- Existing pre-refactor checkpoint: `82c0ad6 Add EEG PD report handoff and tuning scripts`.
- No destructive commands were run.

### Risks

- The instruction source filename is missing the final `n` in `Instruction`; it was copied as-is into the requested `REFRACTOR_OVERNIGHT.md`.
- The remaining untracked report files appear to be extra/intermediate outputs and were not deleted or moved.

## Phase 1 Report

### Completed

- Created `reports/current_project_map.md`.
- Mapped entry points, data loading, preprocessing, feature extraction, models, evaluation, figures, dataset groups, config/seeds, and risks.

### Checks

- Confirmed original/paper-like Figures 1-5 and expanded Figures 6-10 are distinguishable.
- No code behavior was modified.

### Risks

- Some exact metric provenance still depends on saved CSV tags in `data/processed/`.

## Phase 2 Report

### Completed

- Created `reports/refactor_baseline.md`.
- Recorded saved-output baseline, figure mapping, known current metrics, and reproducibility cautions.

### Checks

- Baseline is explicitly marked as saved-output based; expensive reruns were not performed.
- No result files were overwritten.

### Risks

- Some train score/gap/AUC fields are unknown from the current summarized artifacts and require exact CSV reconciliation before final publication.

## Phase 3 Report

### Completed

- Created `reports/leakage_checklist.md`.
- Added current leakage findings without changing logic.

### Checks

- No leakage fixes or preprocessing changes were applied.

### Risks

- Site-wise scaling protocol must still be described precisely in final Methods.

## Phase 4 Report

### Completed

- Updated `README.md` with project overview, dataset distinction, pipeline, reproducibility commands, results structure, and reproducibility notes.
- Updated `AGENTS.md` with additional refactor/reproducibility rules.
- Created `reports/method_notes.md`.

### Checks

- Documentation describes current behavior and marks uncertain details as uncertain.

### Risks

- README contains both older baseline assumptions and newer report-pass notes; future cleanup may consolidate them.

## Phase 5 Report

### Completed

- Created config templates only:
  - `configs/baseline.yaml`
  - `configs/dataset_original.yaml`
  - `configs/dataset_expanded.yaml`
  - `configs/model_grid.yaml`

### Checks

- Templates are not wired into active execution code.
- Unknown values are marked `unknown`.

### Risks

- The templates are documentation scaffolds, not authoritative runtime configs yet.

## Phase 6 Report

### Completed

- Created `scripts/check_pipeline_sanity.py`.

### Checks

- The script only inspects imports, expected files, expected config templates, and expected figures.
- It does not modify data or results.

### Risks

- It is a structural sanity check, not a scientific reproducibility test.

## Phase 7 Report

### Completed

- Created low-risk result subdirectories with `.gitkeep` files:
  - `results/experiments/`
  - `results/figures/`
  - `results/tables/`

### Checks

- No existing core source files were moved.
- No result files were deleted or overwritten.

### Risks

- Existing `reports/figures/` remains separate from the new `results/figures/`; do not merge without user confirmation.

