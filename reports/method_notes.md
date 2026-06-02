# Method Notes

## Dataset Distinction

- Figures 1-5: original/paper-like split.
- Figures 6-10: expanded Iowa/UI-train and Jim/UNM-test split.
- Do not compare these groups without stating that the cohort composition and train/test direction differ.

## PD/HC Class Ratio Adjustment

- The expanded dataset has a different PD/HC ratio than the original/paper-like dataset.
- Class ratio adjustment is mentioned in the overnight instruction, but the exact implementation should be verified in the active notebooks/scripts before final reporting.
- Do not modify ratio adjustment behavior during refactors without explicit user approval.

## Hjorth Parameter Extraction

- Hjorth Activity, Mobility, and Complexity are extracted from EEG windows across selected channel and frequency-band subsets.
- Current frequency scope is 0-30 Hz 2-Hz bands after 0.3-30 Hz filtering.
- Segment windows are not independent; validation and voting should remain subject-level.

## Model Training

- GB3: LGBM, XGBoost, CatBoost.
- All-model pool: LGBM, XGBoost, CatBoost, Random Forest, SVM, Logistic Regression.
- Original all-model-pool tentative candidate is `ens6_nocap_majority`, selected without forcing one model from each family.
- Expanded all-model candidate is `all6_regularized ens6`, described as a stability-selected comparator.

## Evaluation Metrics

- Reported metrics: subject-level accuracy, HC recall/specificity, PD recall/sensitivity, and class-wise F1.
- Final test performance should be reported separately from CV/model-selection performance.
- Final metric priority remains an open user decision.
- For the current expanded all-model provisional freeze, the final ensemble
  threshold was set to 3 PD votes based on train-CV threshold analysis before
  held-out test use.

## Figure 1-5 vs Figure 6-10 Distinction

- Figures 1-5 are original/paper-like and include GB3/all-model comparison.
- Figures 6-10 are expanded split and include GB3/all-model comparison.
- Figure captions should make this distinction explicit.

## Notes Useful for Advisor-Facing Report

- Emphasize subject-wise validation to avoid segment-level leakage.
- Explain that short/overlapping windows can inflate apparent sample size and increase overfitting risk.
- Frame adversarial channel removal as a method to reduce site-specific dependence.
- Avoid claiming exact replication of the reference paper unless dataset direction, cohort size, preprocessing, and selected EEG condition are fully matched.
- Present all-model results as a comparator/tradeoff analysis unless the final metric priority is explicitly decided.
- Mention that a publication-oriented sanity check was performed against common
  medical ML/reporting principles: no held-out-test tuning, subject-level
  validation, frozen threshold before final test, seed-stability check, and
  explicit leakage-risk reporting.
- Do not frame the current results as a clinically validated diagnostic model;
  use cautious wording such as exploratory cross-site EEG classification.
