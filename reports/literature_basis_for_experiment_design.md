# Literature Basis For Experiment Design

Last updated: 2026-06-10

This file collects references used to justify the experiment design. It is a
working bibliography for Methods, Limitations, and response-to-reviewer writing.
Use it as a source index, not as a substitute for reading the papers before
formal manuscript submission.

## Clinical / Diagnostic ML Reporting

### TRIPOD+AI

- Link: https://www.bmj.com/content/385/bmj-2023-078378
- Used for:
  - transparent reporting of prediction-model development and validation;
  - clear reporting of predictors/features, preprocessing, analysis choices,
    and model-selection procedure;
  - separating development/tuning from final validation.
- Project implication:
  - report subject-wise CV, held-out-site evaluation, selected features,
    hyperparameters, thresholds, and limitations explicitly.

### PROBAST+AI

- Link: https://www.bmj.com/content/388/bmj-2024-082505
- Used for:
  - risk-of-bias framing in prediction models;
  - avoiding optimistic performance from analysis choices, leakage, or
    post-hoc model selection.
- Project implication:
  - do not use held-out test performance for tuning, feature selection,
    threshold choice, or debugging.

### STARD-AI

- Link: https://www.nature.com/articles/s41591-025-03953-8
- Used for:
  - diagnostic accuracy reporting when the project is framed as PD-vs-HC
    diagnosis/classification;
  - sensitivity/specificity and threshold transparency.
- Project implication:
  - report PD sensitivity/recall and HC specificity/recall in addition to
    balanced accuracy.

### CLAIM 2024 Update

- Link: https://pubs.rsna.org/doi/10.1148/ryai.240300
- Used for:
  - AI reporting structure around data, partitioning, preprocessing, model
    development, evaluation, and reproducibility.
- Project implication:
  - useful as a reporting checklist even though the project is EEG rather than
    imaging.

## EEG Validation And Leakage

### Data Leakage In Translational EEG

- Link: https://pmc.ncbi.nlm.nih.gov/articles/PMC11099244/
- Used for:
  - leakage risks from segment/window-level splitting;
  - need for subject-aware validation in EEG decoding.
- Project implication:
  - all windows/segments from a subject must remain in the same fold;
  - subject-level voting/metrics are required.

### EEGDash Leakage And Evaluation Notes

- Link: https://eegdash.org/concepts/leakage_and_evaluation.html
- Used for:
  - practical explanation of EEG leakage and evaluation pitfalls.
- Project implication:
  - supports subject-wise CV and cautions around overlapping windows.

## Multi-Site Harmonization / Domain Shift

### Multi-Site MEG Spectral-Power Harmonization

- Link: https://pmc.ncbi.nlm.nih.gov/articles/PMC12820802/
- Used for:
  - nearby neurophysiology evidence that site/study effects can be evaluated
    and reduced while preserving biological signal.
- Project implication:
  - supports treating site-discriminability as a domain-shift diagnostic.

### Multi-Site MRI Harmonization And Site-Prediction Evaluation

- Link: https://www.nature.com/articles/s41597-023-02421-7
- Used for:
  - broader neuroimaging precedent for evaluating unwanted site predictability
    before/after harmonization.
- Project implication:
  - adversarial/site classification is acceptable as a diagnostic, but channel
    removal should not be the primary harmonization strategy without strong
    justification.

### Neuroimaging ComBat / Site Heterogeneity Discussion

- Link: https://www.frontiersin.org/journals/neuroscience/articles/10.3389/fnins.2023.1146175/full
- Used for:
  - broader harmonization rationale for multi-site biomedical/neuro data.
- Project implication:
  - robust site-wise harmonization should be described precisely as the chosen
    research protocol, especially if held-out-site distributional information
    is used.

## Channel / Feature Selection

### EEG Channel Selection Algorithm Review

- Link: https://asp-eurasipjournals.springeropen.com/articles/10.1186/s13634-015-0251-9
- Used for:
  - channel selection as task-, classifier-, and paradigm-dependent.
- Project implication:
  - no universal channel-count threshold should be claimed.

### EEG Channel Selection Survey

- Link: https://link.springer.com/article/10.1007/s10462-019-09694-8
- Used for:
  - broad survey context for EEG channel-selection methods.
- Project implication:
  - supports treating channel-count choices as model/data-specific and
    train-CV-selected.

### EEG Channel Selection Review / New Perspectives

- Link: https://pmc.ncbi.nlm.nih.gov/articles/PMC9774545/
- Used for:
  - modern perspective on channel selection and the risk of overclaiming
    universal channel sets.
- Project implication:
  - extreme low-channel solutions should be flagged for biological-signal-loss
    risk unless independently justified.

### Feature-Selection Stability In High-Dimensional Small-Sample Data

- Link: https://www.sciencedirect.com/science/article/pii/S0167947313002570
- Used for:
  - feature-selection stability concerns in small-n/high-p settings.
- Project implication:
  - selected channels/bands should be checked for stability where feasible.

### Feature Selection Stability Review

- Link: https://www.jmlr.org/papers/v18/17-514.html
- Used for:
  - broader evidence that feature-selection results can be unstable across
    resampling, especially in small-sample/high-dimensional settings.
- Project implication:
  - channel-selection rules should include stability checks rather than relying
    on a single fitted importance ranking.

### Elbow / Knee Point Detection

- Citation cue: Satopaa et al., "Finding a 'Kneedle' in a Haystack", 2011.
- Link: https://ieeexplore.ieee.org/document/5961514
- Used for:
  - general support for knee/elbow detection as a way to identify diminishing
    returns in ranked curves.
- Project implication:
  - elbow-derived channel or band counts are defensible as diagnostic
    candidates, but not as universal EEG thresholds.

## Hyperparameter Optimization / Search Space

### Random Search For Hyper-Parameter Optimization

- Citation cue: Bergstra and Bengio, JMLR 2012.
- Link: https://www.jmlr.org/papers/v13/bergstra12a.html
- Used for:
  - random search as a defensible baseline when only some hyperparameters are
    influential.
- Project implication:
  - finite randomized candidate budgets can be justified, but must be recorded
    and not treated as exhaustive optimization.

### Tunability: Importance Of Hyperparameters

- Citation cue: Probst, Boulesteix, and Bischl, JMLR 2019.
- Link: https://jmlr.csail.mit.edu/papers/v20/18-444.html
- Used for:
  - algorithm-specific tunability and search-space adequacy;
  - warning that equal nominal search budgets are not equal effective coverage.
- Project implication:
  - model-specific search spaces and budget limitations must be documented.

### Multi-Objective HPO Survey

- Link: https://link.springer.com/article/10.1007/s10462-022-10359-2
- Used for:
  - context that model selection can balance multiple objectives.
- Project implication:
  - validation performance, overfit gap, variance, and simplicity can be
    reported as explicit selection criteria rather than hidden heuristics.

### scikit-learn Randomized Search Documentation

- Link: https://scikit-learn.org/stable/modules/grid_search.html
- Used for:
  - implementation-level support for randomized search with a user-specified
    number of sampled settings.
- Project implication:
  - `n_candidates` should be reported as a pre-specified computational budget,
    not as a field-standard or exhaustive search count.

### HPO Budget Practicality Note

- Status:
  - No reliable universal minimum number of random-search candidates was found
    for this exact EEG small-sample, multi-model, high-dimensional feature
    setting. Published studies and software examples vary by model cost,
    search-space dimensionality, and available compute.
- Project implication:
  - `n_candidates=25` is acceptable only as an initial bounded budget when
    paired with:
    - a freeze-ready larger budget such as `n_candidates=60` when feasible;
    - `n_candidates=50` reduced-budget sensitivity if compute is constrained;
    - model-family pass/fail diagnostics;
    - top-candidate boundary checks;
    - explicit reporting that the search was not exhaustive.
  - If many winning candidates sit at parameter-range boundaries or if a model
    family fails mostly because of gate/search-space behavior, freeze should
    pause for a pre-specified range/budget revision.

## Classifier List / Model-Wise Comparison

### Comparison Of Classifier Families Across Binary Datasets

- Citation cue: Wainer, "Comparison of 14 different families of classification
  algorithms on 115 binary datasets", 2016.
- Link: https://arxiv.org/abs/1606.00930
- Used for:
  - broad classifier-family comparison including tree ensembles, SVM, nearest
    neighbors, naive Bayes, logistic-style models, and discriminant methods.
- Project implication:
  - supports pre-specifying a broad conventional classifier list rather than
    only testing the referenced gradient-boosting models.

### ExtraTrees / Extremely Randomized Trees

- Citation cue: Geurts, Ernst, and Wehenkel, "Extremely randomized trees",
  Machine Learning, 2006.
- Link: https://link.springer.com/article/10.1007/s10994-006-6226-1
- Used for:
  - ExtraTrees as a recognized randomized tree-ensemble method.
- Project implication:
  - ExtraTrees can be included as a primary model-wise candidate but should be
    interpreted with RF as a bagged/randomized tree family, not as boosting.

## EEG Frequency-Band Feature Rationale

### Reference PD / EEG Frequency-Band Pipeline

- Project source: `1-s2.0-S1353802022000190.pdf`
- Used for:
  - paper-faithful 0.3-30 Hz primary preprocessing;
  - banded EEG feature extraction for PD-vs-HC classification.
- Project implication:
  - banded EEG features are aligned with the reference paper, but exact top-k
    band count remains a train-CV feature-selection choice.

### Parkinson Disease EEG Spectral Biomarker Literature

- Status:
  - Needs manuscript-phase re-check and final citation selection.
- Used for:
  - clinical plausibility of conventional EEG frequency-band features such as
    delta/theta/alpha/beta ranges in PD.
- Project implication:
  - `band_k=3/4` should be described as a bounded train-CV top-k candidate over
    clinically interpretable EEG bands, not as a universal PD band-count rule.

### Filter-Bank / Subband Feature Selection In EEG

- Citation cue: Ang et al., "Filter Bank Common Spatial Pattern (FBCSP) in
  brain-computer interface", IJCNN 2008.
- Link: https://ieeexplore.ieee.org/document/4634130
- Used for:
  - EEG/DSP precedent for decomposing EEG into multiple frequency subbands and
    selecting discriminative subband-derived features.
- Project implication:
  - model-wise band selection can be framed as subband feature selection over
    interpretable EEG frequency bins. This supports comparing elbow/top-k/all
    band rules, but does not make an exact `band_k=3` or `band_k=4` universal.

### EEG Filter-Bank Feature Selection / BCI Literature

- Status:
  - Broader EEG literature uses filter banks and feature selection frequently,
    especially in BCI. Final manuscript citations should be re-checked for the
    target clinical EEG framing.
- Project implication:
  - A stronger rule than "manual top-k only" is to include:
    - no band selection (`bandall`) as a baseline;
    - elbow/knee-based subband selection with a minimum retained count;
    - compact top-k candidates as bounded alternatives.

## Ensemble Size / Ensemble Reporting

### Ensemble Selection From Libraries Of Models

- Citation cue: Caruana et al., "Ensemble Selection from Libraries of Models",
  ICML 2004.
- Link: https://www.cs.cornell.edu/~caruana/ctp/ct.papers/caruana.icml04.icdm06long.pdf
- Used for:
  - ensemble selection / pruning rationale and the idea that not every
    available model must be included.
- Project implication:
  - small or pruned ensembles can be justified, but there is no universal
    EEG-specific rule that the ensemble must contain exactly 2-3 models.

### Ensemble Pruning / Classifier-Selection Reviews

- Status:
  - Useful for general rationale; final manuscript citation should be checked
    during writing.
- Project implication:
  - report per-model results as primary; if ensembling is used, compare
    pre-specified small ensemble sizes against the best single candidate inside
    train-CV and prefer simpler near-tied choices.

### scikit-learn ExtraTreesClassifier

- Link: https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.ExtraTreesClassifier.html
- Used for:
  - implementation details and parameter naming.
- Project implication:
  - implementation reference only; cite the original ExtraTrees paper in the
    manuscript when possible.

## Model Documentation For Implementation

These are implementation references, not necessarily manuscript citations.

- XGBoost parameters: https://xgboost.readthedocs.io/en/stable/parameter.html
- LightGBM tuning: https://lightgbm.readthedocs.io/en/stable/Parameters-Tuning.html
- LightGBM parameters: https://lightgbm.readthedocs.io/en/stable/Parameters.html
- CatBoost training parameters: https://catboost.ai/docs/en/references/training-parameters/
- CatBoost common parameters: https://catboost.ai/docs/en/references/training-parameters/common

## Current Design Decisions Supported By These Sources

- Use subject-wise CV and subject-level metrics for EEG windows.
- Keep held-out-site test data out of tuning, feature selection, threshold
  selection, debugging, and model selection.
- Treat adversarial/site classification as domain-shift diagnostic; keep
  channel drop exploratory, not primary.
- Use model-wise pipeline selection rather than grouped GB3/all6 selection.
- Include ten model-wise candidates: LogReg, shrinkage LDA, GaussianNB, KNN,
  SVM, RF, ExtraTrees, LGBM, XGBoost, and CatBoost.
- Use bounded train-CV grids for KNN/GaussianNB feature-setting selection
  instead of native feature importance.
- Treat cross-model ensemble as secondary/sensitivity after per-model
  candidates are frozen.
- Treat `n_candidates=25` as an initial finite search budget. Use
  `n_candidates=60` as the preferred freeze-ready formal budget when feasible,
  with `n_candidates=50` as a reduced-budget sensitivity if compute is
  constrained. None of these are universal minimums.
- Treat ensemble size as a train-CV-only design choice; no source identified so
  far supports a universal 2-3 model ensemble rule for this EEG task.
- Use `reports/hpo_ensemble_search_space_policy.md` as the current detailed
  policy for candidate budget, ensemble size, and parameter ranges.
