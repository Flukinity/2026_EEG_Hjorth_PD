# Method Notes

## Dataset Distinction

- Revised figures should be model-wise and dataset-specific. See
  `reports/revised_figure_plan.md`.
- Do not compare these groups without stating that the cohort composition and train/test direction differ.

## PD/HC Class Ratio Adjustment

- The expanded dataset has a different PD/HC ratio than the original/paper-like dataset.
- Class ratio adjustment is mentioned in the overnight instruction, but the exact implementation should be verified in the active notebooks/scripts before final reporting.
- Do not modify ratio adjustment behavior during refactors without explicit user approval.

## Hjorth Parameter Extraction

- Hjorth Activity, Mobility, and Complexity are extracted from EEG windows across selected channel and frequency-band subsets.
- Current frequency scope is 0-30 Hz 2-Hz bands after 0.3-30 Hz filtering.
- The 0-30 Hz / 2-Hz-bin representation is retained because it is
  paper-faithful to the motivating EEG-Hjorth PD study. Canonical EEG bands
  should be added as a comparator/sensitivity representation before final
  reporting.
- Segment windows are not independent; validation and voting should remain subject-level.

## Scaling / Harmonization

- Existing site-wise robust scaling artifacts should be described as
  transductive/retrospective harmonized sensitivity if they use held-out-site
  distribution statistics.
- The preferred deployment-style primary direction is train-fitted robust
  scaling, with model-internal train-fitted scaling for scale-sensitive
  classifiers, pending scaling diagnostics after microvolt unit alignment.
- Held-out-site distribution plots are allowed as pre-specified descriptive
  dataset-shift diagnostics, but they should not be used to revise the primary
  preprocessing protocol after freeze.

## Model Training

- Candidate classifiers: Logistic Regression, shrinkage LDA, GaussianNB, KNN,
  SVM, Random Forest, ExtraTrees, LGBM, XGBoost, and CatBoost.
- Each classifier should select its own window/step, channel subset, band
  subset, hyperparameters, and optional within-model ensemble inside
  subject-wise train-CV.
- Legacy GB3/all6 outputs are intermediate group-based exploration and should
  not be used as final model-comparison evidence without rerunning or mapping
  under the model-wise policy.

## Evaluation Metrics

- Reported metrics: subject-level accuracy, HC recall/specificity, PD recall/sensitivity, and class-wise F1.
- Final test performance should be reported separately from CV/model-selection performance.
- Final metric priority remains an open user decision.
- For the current expanded all-model provisional freeze, the final ensemble
  threshold was set to 3 PD votes based on train-CV threshold analysis before
  held-out test use.

## Figure Structure

The report figure structure should be model-wise rather than group-wise:

- For each dataset condition, summarize model-wise selected window/step,
  channel count, band count, and train-CV performance.
- Add final held-out evaluation tables only after freeze approval.
- Captions should make the dataset condition, model name, and whether a result
  is single-model, within-model ensemble, or cross-model ensemble explicit.

## Notes Useful for Advisor-Facing Report

- Emphasize subject-wise validation to avoid segment-level leakage.
- Explain that short/overlapping windows can inflate apparent sample size and increase overfitting risk.
- Frame adversarial/site classification as a domain-shift diagnostic.
  Recursive adversarial channel removal is exploratory sensitivity only, not
  the primary harmonization strategy.
- Avoid claiming exact replication of the reference paper unless dataset direction, cohort size, preprocessing, and selected EEG condition are fully matched.
- Present legacy grouped `GB3`/`all6` results as exploratory/intermediate
  unless they are rerun or mapped under the revised model-wise policy.
- Mention that a publication-oriented sanity check was performed against common
  medical ML/reporting principles: no held-out-test tuning, subject-level
  validation, frozen threshold before final test, seed-stability check, and
  explicit leakage-risk reporting.
- Do not frame the current results as a clinically validated diagnostic model;
  use cautious wording such as exploratory cross-site EEG classification.
