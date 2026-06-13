# HPO, Ensemble, And Search-Space Policy

Last updated: 2026-06-10

This file records the design policy for hyperparameter budget, ensemble size,
and model-family search spaces before additional formal train-CV runs. It is a
planning document, not a held-out test result.

## Evidence Hierarchy

Use the same evidence order as the main experiment-design audit:

1. EEG-PD literature.
2. EEG / clinical neurophysiology ML literature.
3. Biomedical / clinical ML literature.
4. Similar small-sample, high-dimensional tabular ML.
5. General HPO / ensemble / implementation documentation.

For these three topics, no EEG-PD-specific universal rule was found. The
defensible policy is therefore to use general HPO/ensemble principles,
pre-specify the policy, and run train-CV-only sensitivity / coverage checks.

## Hyperparameter Candidate Budget

### Sources Used

- Bergstra and Bengio, "Random Search for Hyper-Parameter Optimization",
  JMLR 2012: random search is a strong baseline because only a subset of
  hyperparameters tends to matter for a given dataset.
- Probst, Boulesteix, and Bischl, "Tunability", JMLR 2019: algorithms differ in
  tunability; adequate search spaces and important hyperparameters should be
  chosen deliberately.
- scikit-learn model-selection documentation: `RandomizedSearchCV` samples a
  user-specified number of candidates from a parameter space; the budget is a
  design choice, not a universal constant.
- General random-search coverage heuristic: if the top-performing region is
  assumed to occupy fraction `q` of the search space, the probability of at
  least one hit after `n` independent samples is `1 - (1 - q)^n`.

### Policy

- `n_candidates=25` is allowed only for pilot/smoke/provisional runs.
- Formal freeze-ready model-wise runs should use `n_candidates=60` when
  computationally feasible.
- Rationale for 60:
  - if the useful region is about 5% of the bounded search space, 60 random
    samples gives approximately 95% probability of sampling it at least once;
  - if the useful region is about 10%, roughly 29 samples is enough for 95%, so
    60 is a conservative but still finite budget.
- `n_candidates=50` remains acceptable as a reduced-budget sensitivity when
  compute is constrained, but should not be presented as fully exhaustive.

### Freeze Gate

Do not freeze a model from the candidate-budget run alone. Use this
pre-specified adequacy loop:

1. Run `n_candidates=25` only for dry-run, smoke, or pilot/provisional checks.
2. Run the freeze-ready candidate search with `n_candidates=60` when feasible.
3. If compute forces a reduced run, label `n_candidates=50` as reduced-budget
   sensitivity rather than the formal full budget.
4. Before freeze, check:
   - how many candidates passed validation/gap/train gates;
   - whether top candidates lie on search-space boundaries;
   - whether a model family failed mostly because of gate/search-space behavior;
   - whether a second seed materially changes the selected region.
5. If candidate-pool health is poor, pause before final comparison and revise
   the search-space plan using train-CV information only.
6. Stop expanding when:
   - the selected model family / candidate region is stable under the planned
     budget check;
   - top candidates do not concentrate at search-space boundaries;
   - enough candidates pass gates to support the planned single/ensemble
     comparison;
   - seed stability is acceptable or its instability is explicitly reported.

The held-out test set must not be used to decide whether to expand the search.

Minimum diagnostics before freeze:

- how many candidates passed validation/gap/train gates;
- whether top candidates lie on search-space boundaries;
- whether a model family failed mostly because of gate/search-space behavior;
- whether a second seed materially changes the selected region.

If boundary concentration or model-family-wide gate failure appears, pause and
revise the search-space plan before final comparison.

## Ensemble Size Policy

### Sources Used

- Ensemble-selection / pruning literature supports selecting a subset of models
  and comparing pruned ensembles with larger ensembles or single models.
- No EEG-PD-specific or general clinical-ML rule was found that says an
  ensemble must have exactly 2, 3, 5, or 7 members.

### Policy

- Primary reporting is per-model, not cross-model ensemble.
- The primary per-model result is the best single candidate unless an ensemble
  improves train-CV performance beyond the pre-specified near-tie margin.
- Within-model ensembling is treated as an ensemble-pruning sensitivity problem,
  not as a fixed `ens3`/`ens5` rule.
- For each frozen per-model candidate pool, evaluate an ensemble-size curve
  over feasible `k` values selected from gate-passing candidates:
  - include `k=1` as the best-single baseline;
  - prefer odd `k` for majority voting when possible;
  - if even `k` is evaluated, fix the vote threshold inside train-CV;
  - cap `Kmax` before running, based on the gate-passing candidate pool and
    computational feasibility.
- Choose the smallest `k` whose train-CV performance is near-tied with the best
  ensemble-size result.
- Cross-model ensemble is secondary/sensitivity only after per-model candidates
  are frozen.
- Do not force model-family caps or diversity constraints unless separately
  approved before running.

## Parameter Search-Space Policy

### Sources Used

- Official implementation documentation for scikit-learn, XGBoost, LightGBM,
  and CatBoost.
- Probst et al. on model-specific tunability and adequate search spaces.
- scikit-learn randomized-search documentation recommending distributions for
  continuous parameters, including log-uniform choices for scale parameters.

### Policy

Use a new `literature_bounded` profile before formal model-wise reruns. It
should replace hand-adjusted strict/relaxed profiles for the main rerun.

General rules:

- Use log-uniform sampling for scale parameters such as `C`, `gamma`,
  regularization strengths, learning rates, and Naive Bayes smoothing.
- Use shallow-to-moderate tree depths because the effective subject count is
  small even though segment count is larger.
- Include class weighting where supported because the class balance can differ
  by dataset condition.
- Keep model-specific ranges broad enough to avoid obvious underfit but bounded
  enough to avoid uncontrolled overfitting.
- After sampling, run boundary diagnostics before freeze.

### Proposed Model-Specific Ranges

These are proposed for implementation as `param_profile="literature_bounded"`.

| Model | Parameters |
|---|---|
| LogReg | `C=loguniform(1e-3, 1e2)`, L2 penalty, `liblinear`, `class_weight={None, balanced}` |
| LDA | `solver=lsqr`, `shrinkage={auto, 0.0, 0.1, ..., 1.0}` |
| GNB | `var_smoothing=loguniform(1e-12, 1e-6)` |
| KNN | `n_neighbors` odd 3-21, `weights={uniform, distance}`, `p={1,2}` |
| SVM | linear/RBF; `C=loguniform(1e-3, 1e2)`; for RBF, include `gamma={scale, auto}` and log-uniform gamma sensitivity if implementation supports conditional spaces |
| RF | `n_estimators=500-1500`, `max_depth={None, 3-20}`, `min_samples_leaf=1-10`, `min_samples_split=2-20`, `max_features={sqrt, log2, 0.2, 0.35, 0.5}`, class weighting |
| ExtraTrees | same family as RF, with `bootstrap={False, True}` |
| LGBM | `learning_rate=loguniform(0.01, 0.10)`, `max_depth=2-6`, `num_leaves` compatible with depth, `min_child_samples=5-60`, `subsample/colsample=0.5-1.0`, `reg_alpha/reg_lambda=loguniform(1e-3, 20)` |
| XGB | `learning_rate=loguniform(0.01, 0.10)`, `max_depth=2-6`, `min_child_weight=1-15`, `subsample/colsample=0.5-1.0`, `gamma=0-2`, `alpha/lambda=loguniform(1e-3, 20)` |
| CatBoost | `learning_rate=loguniform(0.01, 0.10)`, `depth=2-6`, `l2_leaf_reg=loguniform(1, 30)`, `random_strength=0-6`, Bernoulli subsample 0.5-1.0 |

## Implementation Decision

Before formal training:

1. Add `literature_bounded` to `scripts/pipeline_params.py`.
2. Change model-wise execution plan defaults:
   - pilot: `n_candidates=25`;
   - freeze-ready run: `n_candidates=60`;
   - `param_profile=literature_bounded`;
   - within-model ensemble-size curve / pruning sensitivity after per-model
     candidate pools are frozen.
3. Add or run a diagnostic summarizer for candidate pass/fail and boundary
   concentration.
4. Do not run held-out final test.
