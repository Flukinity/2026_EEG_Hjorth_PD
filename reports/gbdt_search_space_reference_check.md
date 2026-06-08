# GBDT Search-Space Reference Check

## Status

Paused before running GBDT search-space sensitivity. The earlier n=50 analysis only increased the number of sampled hyperparameter candidates within the existing search space. It did not verify whether the search space itself was too restrictive for GBDT models.

No held-out final test data should be used for this decision.

## Reference Basis

- XGBoost official documentation defines `learning_rate`, `max_depth`, `min_child_weight`, `gamma`, `subsample`, `colsample_bytree`, `alpha`, and `lambda` as core controls over learning rate, tree complexity, split conservativeness, sampling, and regularization.
- LightGBM official tuning guidance emphasizes `num_leaves`, `min_data_in_leaf` / `min_child_samples`, `max_depth`, sampling fractions, and L1/L2 regularization for controlling overfitting, especially when data are small.
- CatBoost official documentation identifies `depth`, `learning_rate`, `l2_leaf_reg`, `random_strength`, bootstrap/subsampling, and related regularization controls as major tuning axes.
- Bergstra and Bengio support random search as an efficient baseline for hyperparameter optimization when only some dimensions are influential.
- Probst, Boulesteix, and Bischl emphasize algorithm-specific tunability, focusing search on important hyperparameters, and choosing adequate hyperparameter spaces rather than treating equal nominal search budgets as automatically fair.
- General HPO reviews describe search-space definition and computational budget as part of the optimization design, especially when model families differ in conditional parameters and training cost.

Sources:

- XGBoost parameters: https://xgboost.readthedocs.io/en/stable/parameter.html
- LightGBM parameter tuning: https://lightgbm.readthedocs.io/en/stable/Parameters-Tuning.html
- LightGBM parameters: https://lightgbm.readthedocs.io/en/stable/Parameters.html
- CatBoost training parameters: https://catboost.ai/docs/en/references/training-parameters/
- CatBoost common parameters: https://catboost.ai/docs/en/references/training-parameters/common
- Bergstra and Bengio, Random Search for Hyper-Parameter Optimization, JMLR 2012: https://www.jmlr.org/papers/v13/bergstra12a.html
- Probst, Boulesteix, and Bischl, Tunability: Importance of Hyperparameters of Machine Learning Algorithms, JMLR 2019: https://jmlr.csail.mit.edu/papers/v20/18-444.html
- Survey on multi-objective hyperparameter optimization algorithms for machine learning, Artificial Intelligence Review 2022: https://link.springer.com/article/10.1007/s10462-022-10359-2

## Current Search-Space Concern

The existing `current` profile is intentionally regularized. That is defensible for small, noisy EEG datasets, but it can also bias GBDT models toward underfitting.

For example, current XGB ranges include shallow trees and strong regularization:

| Parameter | Current range |
|---|---:|
| `learning_rate` | 0.01-0.06 |
| `max_depth` | 2-4 |
| `min_child_weight` | 3-14 |
| `subsample` | 0.60-0.95 |
| `colsample_bytree` | 0.50-0.90 |
| `gamma` | 0.1-1.3 |
| `alpha` | 2-19 |
| `lambda` | 2-19 |

The earlier n=50 sensitivity only showed that results were stable within this regularized space. It does not rule out the possibility that the space itself was too restrictive.

## Reference-Defensible Sensitivity Direction

The proposed sensitivity should not be framed as score chasing. It should be framed as a bounded check of whether GBDT performance was suppressed by an overly conservative regularization space.

The broader HPO literature supports checking both budget and search-space design. Therefore, the previous n=50 run should be interpreted only as a budget sensitivity within the existing space. A separate search-space sensitivity is justified, but only if its ranges are pre-specified and documented before reviewing its results.

Recommended adjustment principle:

- Keep tree depth shallow-to-moderate, not deep.
- Keep learning rate low-to-moderate with early stopping.
- Relax explicit regularization from very strong to moderate.
- Allow slightly lower split penalties.
- Keep row/column subsampling in a regularized range.
- Keep all split, metric, feature, and final-test rules unchanged.

## Proposed Bounded Mild Search Space

This is a candidate range proposal, not yet approved as final.

| Model | Parameter | Proposed mild range | Rationale |
|---|---|---:|---|
| XGB | `learning_rate` | 0.01-0.07 | Low-to-moderate learning rate with early stopping. |
| XGB | `max_depth` | 2-5 | Still shallow/moderate; avoids high-depth small-sample overfit. |
| XGB | `min_child_weight` | 2-12 | Less restrictive than current, still conservative. |
| XGB | `subsample` | 0.60-0.95 | Preserves sampling regularization. |
| XGB | `colsample_bytree` | 0.50-0.95 | Preserves feature sampling while allowing slightly wider coverage. |
| XGB | `gamma` | 0.0-1.0 | Allows no split penalty in some samples while retaining conservative candidates. |
| XGB | `alpha` | 0.5-12 | Reduces very strong L1 pressure but keeps regularization. |
| XGB | `lambda` | 0.5-12 | Reduces very strong L2 pressure but keeps regularization. |
| LGBM | `learning_rate` | 0.01-0.075 | Low-to-moderate learning rate with early stopping. |
| LGBM | `max_depth` | 2-5 | Still shallow/moderate. |
| LGBM | `num_leaves` | 8-56 | Allows more leaves but remains bounded for shallow trees. |
| LGBM | `min_child_samples` | 8-50 | Less restrictive than current while avoiding tiny leaves. |
| LGBM | `subsample` | 0.60-0.95 | Preserves row sampling. |
| LGBM | `colsample_bytree` | 0.50-0.95 | Preserves feature sampling. |
| LGBM | `reg_alpha` | 0.5-12 | Moderate L1 regularization. |
| LGBM | `reg_lambda` | 0.5-12 | Moderate L2 regularization. |
| CatBoost | `learning_rate` | 0.01-0.065 | Low-to-moderate learning rate. |
| CatBoost | `depth` | 2-5 | Still shallow/moderate. |
| CatBoost | `l2_leaf_reg` | 3-20 | Moderate regularization. |
| CatBoost | `random_strength` | 0.4-5.0 | Keeps stochastic regularization. |
| CatBoost | `subsample` | 0.60-0.95 | Preserves row sampling. |

## Decision Needed

Before running search-space sensitivity, user should approve whether this bounded mild space is acceptable.

Do not run:

- Full-grid reruns.
- Final held-out test evaluation.
- Any search-space sensitivity using undocumented or unapproved ranges.

## Proposed Next Experiment If Approved

Run GBDT-only search-space sensitivity for the primary no-channel-drop pipeline, after rebuilding or identifying matching no-drop feature artifacts:

- Expanded GB3: no channel drop, current primary window/channel/band candidate to be selected from train-CV diagnostics.
- Original GB3: no channel drop, current primary window/channel/band candidate to be selected from train-CV diagnostics.
- `n_candidates=25`.
- `param_profile`: reference-approved bounded mild space.
- Same subject-wise train-CV balanced accuracy, gates, ensemble rules, and final-test skip.

Recursive channel-drop variants should be treated as exploratory domain-shift sensitivity, not as the primary setting for this search-space check.
