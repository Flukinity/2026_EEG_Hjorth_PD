# Model-Wise Pipeline Implementation Plan

Last updated: 2026-06-10

This plan lists code changes needed before running the revised model-wise
experiments. Do not run expensive training until these items are implemented
and smoke-tested.

## Current Code Assumptions

The current script-first pipeline still assumes grouped model sets:

- CLI choices are mostly `gb3` and `all6`.
- `pipeline_model_registry.py` defines `GB3_MODEL_TYPES` and `ALL6_MODEL_TYPES`.
- `model_templates_for_importance()` is used for window/step, channel
  importance, and band importance.
- `pipeline_importance.py` requires models to expose `feature_importances_` or
  `coef_`.
- Report figure scripts assume legacy GB3/all6 paths and figure numbers.

## Required Before Training

## Implemented Scaffold

The initial scaffold now supports:

- single-model `--model-set` aliases for LogReg, LDA, GNB, KNN, SVM, RF,
  ExtraTrees, LGBM, XGB, and CatBoost;
- training and parameter sampling support for LDA, GNB, KNN, and ExtraTrees;
- `scripts/run_model_wise_no_drop_grid.py` for native-importance-compatible
  single-model no-drop dry-runs and batches;
- a guard that blocks GNB/KNN from the native-importance path;
- `scripts/run_model_wise_feature_grid.py` for explicitly provided
  feature-setting grids, intended for GNB/KNN and other model-wise settings
  where native importance should not drive channel/band selection;
- `scripts/write_all_feature_settings.py` for generating primary GNB/KNN
  all-channel/all-band feature-setting CSVs from a feature DB;
- `scripts/check_model_wise_support.py` synthetic smoke checks.

Still required before full training:

- model-wise figure/report generation after results exist.

### 1. Model Registry

Add support for single-model runs:

- `logreg`
- `lda`
- `gnb`
- `knn`
- `svm`
- `rf`
- `extratrees`
- `lgbm`
- `xgb`
- `catboost`

Keep legacy `gb3`/`all6` available only for reading old artifacts or explicitly
labeled sensitivity.

### 2. Training Support

Add model training support for:

- shrinkage LDA;
- GaussianNB;
- KNN.
- ExtraTrees.

Resolved issue before full training:

- Earlier `fit_boosting_model()` stripped `n_estimators` before dispatching to
  every model. This preserved historical behavior but means previous RF runs
  likely ignored sampled `n_estimators`.
- Resolution: formal model-wise reruns now preserve sampled `n_estimators` for
  RF and ExtraTrees while keeping LGBM/XGB/CatBoost on the existing
  `rounds`/early-stopping path.

Do not change existing behavior for LogReg, SVM, RF, LGBM, XGB, or CatBoost
unless explicitly required by the new model.

### 3. Parameter Search Spaces

Document and implement bounded search spaces for:

- Logistic Regression;
- shrinkage LDA;
- GaussianNB;
- KNN;
- SVM;
- RF;
- ExtraTrees;
- LGBM;
- XGB;
- CatBoost.

Keep `n_candidates` finite and recorded. Do not revise ranges after seeing
held-out test results.

### 4. Feature Selection Path

The current native-importance path is not enough for KNN/GaussianNB.

Preferred initial implementation:

- for GNB/KNN primary runs, use all channels and all bands for every
  window/step config in the feature DB;
- select only window/step and model hyperparameters inside subject-wise
  train-CV;
- reserve feature-reduced GNB/KNN variants for sensitivity/ablation only;
- keep native importance plots as descriptive diagnostics only for compatible
  models.

This avoids mixing feature-importance methods across classifiers and avoids
using other models' feature-selection results to constrain GNB/KNN.

### 5. Ensemble Policy

Primary output should be per-model frozen candidates.

Optional after per-model candidates are frozen:

- within-model ensemble of top configurations;
- cross-model ensemble of frozen per-model candidates.

Do not force model-family caps.

### 6. Figure/Report Support

Update figure generation after model-wise results exist:

- model-wise selected config matrix;
- selected channel/band counts by model;
- train-CV ranking table;
- final held-out table only after freeze approval.

## Minimal Smoke-Test Sequence

Before full runs:

1. Parser help check.
2. Single-model registry check for all nine model names.
3. Single-model registry check for all ten model names.
4. Representative dry-runs for:
   - native-compatible `--windows auto` path;
   - GNB/KNN explicit all-feature CSV path.
5. Tiny dry-run or one cheap `LogReg` train-CV run with `--skip-final-test`.
6. Verify no `test_subject_predictions_*` files are created.
