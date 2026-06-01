# Codex Refactoring Overnight Instruction

You are working on an EEG-based PD vs HC classification research project.

The goal of this task is **project-wide refactoring for reproducibility, safety, maintainability, and reporting**, not aggressive performance improvement.

This project already has working experiments involving Hjorth parameter extraction, GDBM3-based modeling, classical ML classifiers, evaluation metrics, and report/figure generation. Existing results must be preserved unless a change is explicitly identified and justified.

---

# 0. Core Rules

Follow these rules throughout the entire refactoring process.

1. **Do not silently change scientific results.**

   * Refactoring should not change model outputs, metrics, data split, preprocessing behavior, or feature values unless explicitly required.
   * If a change may affect results, stop before applying it and report the risk.

2. **Preserve a rollback point.**

   * Before modifying files, check `git status`.
   * If there are uncommitted changes, summarize them.
   * If no safe pre-refactor commit exists, create or request a pre-refactor checkpoint before major changes.
   * Prefer using a dedicated branch such as `refactor/project-cleanup`.

3. **One purpose per change.**

   * Do not mix preprocessing changes, feature extraction changes, model changes, metric changes, and visualization changes in the same step.

4. **Data leakage safety is higher priority than performance.**

   * Scaling, balancing, feature selection, ratio adjustment, and any fitted preprocessing must not use test set information.
   * If leakage risk is found, document it clearly before fixing it.

5. **Keep original and expanded dataset results separate.**

   * Figure 1–5 correspond to the original/prior dataset.
   * Figure 6–10 correspond to the expanded same-institution dataset.
   * The expanded dataset has a different PD/HC ratio, and class ratio adjustment was applied.
   * Do not mix results, paths, filenames, captions, or metrics between these two dataset groups.

6. **Do not do broad hyperparameter tuning in this refactor.**

   * This is a structure/reproducibility refactor, not a performance chase.
   * Selection score cleanup is allowed.
   * New model search or aggressive tuning is out of scope.

---

# 1. Work Mode

You may proceed automatically through low-risk phases overnight.

However, you must stop and report if any of the following occurs:

* A change may alter model performance or scientific conclusions.
* A preprocessing, split, balancing, or feature extraction behavior is ambiguous.
* Current results cannot be reproduced.
* Dataset identity or label mapping is unclear.
* A file appears to contain hard-coded paths or parameters but changing them may alter behavior.
* Tests or sanity checks fail after a change.
* You need to delete or overwrite result files.
* You are about to modify core model logic.
* You are about to change metric formulas.
* You are about to change train/test split logic.
* You are about to change class ratio adjustment logic.

If one of these occurs, do not guess. Stop and write a clear report.

---

# 2. Allowed Overnight Scope

You may automatically perform the following low-risk tasks:

## Allowed

* Map the project structure.
* Create documentation files.
* Create baseline summary files.
* Add config templates without forcing current code to use them yet.
* Add utility wrappers if they do not change behavior.
* Organize result metadata.
* Add sanity-check scripts.
* Add leakage checklist.
* Add README / AGENTS / method notes.
* Rename newly created documentation files.
* Add comments/docstrings where behavior is unchanged.
* Create scripts that inspect the project without changing outputs.

## Not allowed without stopping

* Changing preprocessing behavior.
* Changing feature extraction behavior.
* Changing split logic.
* Changing balancing or ratio adjustment logic.
* Changing model architecture or model hyperparameters.
* Changing metric formulas.
* Changing figure contents in a way that changes interpretation.
* Deleting old results.
* Replacing old results.
* Running broad tuning.
* Combining original and expanded dataset outputs.

---

# 3. Phase-by-Phase Task Plan

Proceed in the following phases.

After each phase, run the relevant checks and write a short phase report.

---

## Phase 0. Git Safety Check

Tasks:

1. Run `git status`.
2. Identify current branch.
3. Summarize uncommitted changes.
4. If possible, create a pre-refactor commit:

   * Suggested message: `chore: snapshot before project-wide refactor`
5. If appropriate, create a refactor branch:

   * Suggested branch: `refactor/project-cleanup`

Do not discard any changes.

Phase report format:

```md
# Phase 0 Report

## Branch
...

## Git status
...

## Pre-refactor checkpoint
...

## Risks
...
```

---

## Phase 1. Project Map

Do not modify code in this phase except for creating a report file.

Analyze the project and create:

```text
reports/current_project_map.md
```

Include:

```md
# Current Project Map

## Entry points
- ...

## Data files and data loading
- ...

## Preprocessing
- ...

## Feature extraction
- ...

## Models
- ...

## Evaluation
- ...

## Results and figures
- ...

## Original dataset vs expanded dataset
- ...

## Config / parameters / seeds
- ...

## Potential risks
- ...
```

Checks:

* Confirm that major scripts and result locations are identified.
* Confirm whether original and expanded dataset paths/results are distinguishable.

Stop if dataset distinction is unclear.

---

## Phase 2. Baseline Lock

Create or update:

```text
reports/refactor_baseline.md
```

Record the current reproducible state.

Include:

```md
# Refactor Baseline

## Date
...

## Git state
...

## Dataset distinction
...

## Current runnable commands
...

## Existing outputs
...

## Metrics table
| Experiment | Dataset | Model | Train score | Test score | Gap | Sensitivity | Specificity | F1 | AUC | Notes |
|---|---|---|---|---|---|---|---|---|---|---|

## Figure mapping
| Figure | Dataset | Method | Source file | Notes |
|---|---|---|---|---|

## Reproducibility notes
...

## Risks
...
```

If current major experiments are too expensive to rerun, use saved result files and clearly state that the baseline is based on saved outputs.

Checks:

* Identify whether current metrics can be reproduced.
* Identify whether saved results contain enough metadata.

Stop if running a script would overwrite existing results.

---

## Phase 3. Leakage Checklist

Create:

```text
reports/leakage_checklist.md
```

Include:

```md
# Data Leakage Checklist

## Split
- [ ] Subject-wise split requirement checked
- [ ] No subject overlap between train and test
- [ ] Stratification uses only allowed labels

## Preprocessing
- [ ] Scaling fitted on train only
- [ ] Feature selection fitted on train only
- [ ] Class balancing applied to train only
- [ ] Ratio adjustment does not use test distribution

## Feature extraction
- [ ] Hjorth parameters computed independently per sample/subject
- [ ] No global dataset statistics leak into features

## Model training
- [ ] Hyperparameter tuning does not use test set
- [ ] Validation structure is explicit

## Reporting
- [ ] Final test result and tuning result are separated
- [ ] Figure source files are traceable
```

Also add a section:

```md
## Current findings
- ...
```

Checks:

* Do not fix leakage yet unless the fix is purely documentation.
* If actual leakage is found, stop and report before changing logic.

---

## Phase 4. Documentation and Agent Rules

Create or update:

```text
README.md
AGENTS.md
reports/method_notes.md
```

README.md should include:

```md
# EEG PD Classification using Hjorth Parameters and GDBM-based Models

## Project Overview
## Dataset Description
## Original Dataset vs Expanded Dataset
## Pipeline
## Reproducing Experiments
## Results Structure
## Notes on Reproducibility
```

AGENTS.md should include:

```md
# AGENTS.md

## Project Rules

1. Do not change preprocessing, feature extraction, model, and evaluation logic in one commit.
2. Always record config path and random seed for each experiment.
3. Do not use test set during preprocessing, feature selection, balancing, or tuning.
4. Before performance tuning, confirm the baseline result is reproducible.
5. If a user request may break leakage safety or reproducibility, warn once and stop unless explicitly confirmed.
6. Keep reports free of meta-comments such as "needs professor confirmation" or "should be done next".
7. Distinguish original dataset results from expanded dataset results in all outputs.
8. Do not overwrite existing result files without explicit confirmation.
```

reports/method_notes.md should include:

```md
# Method Notes

## Dataset distinction
## PD/HC class ratio adjustment
## Hjorth parameter extraction
## Model training
## Evaluation metrics
## Figure 1–5 vs Figure 6–10 distinction
## Notes useful for advisor-facing report
```

Checks:

* Documentation must describe current project behavior, not imaginary future behavior.
* Mark uncertain details as uncertain.

---

## Phase 5. Config Template Setup

Create config templates only. Do not force the whole pipeline to use them unless doing so is behavior-preserving and low-risk.

Suggested files:

```text
configs/baseline.yaml
configs/dataset_original.yaml
configs/dataset_expanded.yaml
configs/model_grid.yaml
```

Minimum config content:

```yaml
project:
  name: eeg_pd_hjorth_gdbm
  random_seed: 42

dataset:
  name: unknown
  source: unknown
  label_column: unknown
  subject_id_column: unknown
  class_names:
    - HC
    - PD
  class_ratio_adjustment: unknown
  notes: ""

preprocessing:
  steps: []
  leakage_safe: unknown

features:
  type: hjorth
  parameters:
    activity: true
    mobility: true
    complexity: true

split:
  method: unknown
  test_size: unknown
  stratify: unknown
  seed: 42

model:
  name: unknown
  hyperparameters: {}

evaluation:
  metrics:
    - accuracy
    - sensitivity
    - specificity
    - precision
    - f1
    - roc_auc
  selection_score:
    use: unknown
    formula: unknown
```

Checks:

* Do not replace hard-coded values in execution code yet unless safe.
* Do not invent unknown values. Use `unknown` where uncertain.

Stop before changing active pipeline behavior.

---

## Phase 6. Sanity Check Scripts

Create low-risk inspection scripts if useful.

Suggested file:

```text
scripts/check_pipeline_sanity.py
```

This script may check:

* Python imports
* config files load
* expected directories exist
* result directories exist
* label distribution can be read if safe
* metric files can be parsed
* figure files exist
* no accidental overwrite behavior

Do not make it modify data or results.

Checks:

* Run the script if possible.
* If it fails, report whether the failure is due to real project issues or missing assumptions.

---

## Phase 7. Low-Risk Structural Cleanup

Only proceed if previous phases are clean.

Allowed examples:

* Create missing directories:

  * `reports/`
  * `configs/`
  * `scripts/`
  * `results/experiments/`
  * `results/figures/`
  * `results/tables/`
* Add `.gitkeep` files if needed.
* Add non-invasive utility files.
* Add comments/docstrings.
* Move only newly created files.

Do not move existing core source files overnight unless absolutely safe.

Checks:

* Run `git diff`.
* Run available sanity checks.
* Confirm no result files were overwritten.
* Confirm no core logic changed.

---

# 4. Final Overnight Summary

At the end, write:

```md
# Overnight Refactor Summary

## Completed phases
- ...

## Files created
- ...

## Files modified
- ...

## Files not modified intentionally
- ...

## Baseline status
- ...

## Reproducibility improvements
- ...

## Leakage-related findings
- ...

## Dataset distinction status
- ...

## Sanity checks run
- ...

## Stopped items / requires user review
- ...

## Recommended next step
- ...
```

Also provide:

```bash
git status
git diff --stat
```

If changes were made, suggest a commit message but do not force-push or delete anything.

Suggested commit message:

```text
chore: add refactor baseline documentation and safety checks
```

---

# 5. Important Stop Rule

If uncertain whether a change is safe, do not apply it.

Document the uncertainty and leave the project in a runnable state.
