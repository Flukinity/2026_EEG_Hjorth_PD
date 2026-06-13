# Model-Wise Pipeline And Heuristic Audit

Last updated: 2026-06-10

This audit replaces the earlier model-pool grouping plan. It is a pre-training
planning document and is not approval to use the held-out test set.

Supporting references are collected in
`reports/literature_basis_for_experiment_design.md`.

## Current Finding

The previous `GB3` / `ClassicalML` / `FullConventional` grouping was cleaner
than the legacy `all6` pool, but it still imposed artificial groups before each
model had its own chance to select window/step, channel subset, band subset, and
hyperparameters.

For handcrafted Hjorth tabular features, the more defensible design is:

- define a pre-specified list of candidate classifiers;
- optimize the full pipeline for each classifier separately using subject-wise
  train-CV only;
- compare the frozen per-model candidates in a single ranking table;
- optionally evaluate a cross-model ensemble as secondary/sensitivity analysis.

## Revised Primary Design

Run a model-wise pipeline for each dataset condition:

1. Logistic Regression
2. Shrinkage LDA
3. Gaussian Naive Bayes
4. KNN
5. SVM
6. Random Forest
7. ExtraTrees
8. LGBM
9. XGBoost
10. CatBoost

ExtraTrees is included as a pre-specified randomized tree-ensemble comparator.
Interpret it with RF as the bagged/randomized tree family, not as a boosting
method.

## Per-Model Pipeline

For each model and dataset condition, select inside train-CV only:

1. window/step;
2. channel-selection rule/count from a bounded candidate set;
3. band count from a bounded candidate set;
4. model-specific hyperparameters;
5. optional within-model ensemble of top candidates;
6. seed stability;
7. final frozen candidate.

Do not reuse a GB3-selected or RF-selected feature subset for other model
families unless it is explicitly labeled as an ablation.

## KNN And GaussianNB

KNN and GaussianNB should be included as classifier baselines. They should not
drive the existing feature-importance pipeline unless a separate
train-CV-only, model-agnostic importance method is approved.

Approved implementation for the next pass:

- avoid native feature-importance extraction for KNN/GaussianNB;
- select channel/band candidates by bounded train-CV performance grids rather
  than model-native importance for these models;
- document that this is a model-wise performance-selection path, not an
  importance interpretation path.

Permutation importance remains possible, but it would add a new feature
selection method and should be treated as a separate sensitivity, not the
initial primary path.

## Ensemble Policy

Primary comparison should rank frozen single-model or within-model candidates.

Allowed secondary analyses:

- within-model ensemble of top candidate configurations for the same classifier;
- cross-model ensemble built from the final per-model candidates.

Cross-model ensemble should be run only after per-model candidates are frozen
and should be labeled secondary/sensitivity. Do not use model-family caps or
forced diversity unless explicitly re-approved.

## Heuristic Choices Still Requiring Explicit Handling

| Area | Current risk | Required action |
|---|---|---|
| Model list | Candidate classifiers still need implementation support | Use the ten-model list above unless user changes it |
| ExtraTrees | RF-like variant could be over-interpreted | Include in primary as randomized tree ensemble; interpret with RF family |
| Feature selection | Current code is importance-driven and model-set-based | Add/confirm model-wise bounded train-CV grid selection |
| Window/channel/band coupling | Stagewise selection can miss interactions | Use constrained per-model pipeline-level search when feasible |
| Hyperparameter ranges | Some models lack ranges in current code | Add documented ranges for LDA, GaussianNB, KNN |
| Ensemble size | Prior ens3/ens6 was group-based | Define per-model top-k or no ensemble before running |
| Figures | Prior figure plan assumes model groups | Replace with model-wise heatmaps/tables and family-colored summaries |
| Final test | Must remain unused | Run only after all per-model choices are frozen |

## Recommended Next Steps

1. Update the master experiment plan and figure plan to model-wise selection.
2. Audit scripts for assumptions that `model_set` is one of `gb3`/`all6`.
3. Add lightweight pipeline support for single-model runs before any expensive
   train-CV jobs.
4. Smoke-test one cheap model on one small grid with `--skip-final-test`.
