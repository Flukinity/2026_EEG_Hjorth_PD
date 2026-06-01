# Data Leakage Checklist

## Split

- [ ] Subject-wise split requirement checked
- [ ] No subject overlap between train and test
- [ ] Stratification uses only allowed labels

## Preprocessing

- [ ] Scaling fitted on train only, or transductive/site-wise harmonization explicitly documented as the chosen research protocol
- [ ] Feature selection fitted on train only
- [ ] Class balancing applied to train only
- [ ] Ratio adjustment does not use test distribution

## Feature Extraction

- [ ] Hjorth parameters computed independently per sample/subject
- [ ] No global dataset statistics leak into features
- [ ] Window overlap handled only within subject-aware validation

## Model Training

- [ ] Hyperparameter tuning does not use test set
- [ ] Validation structure is explicit
- [ ] Ensemble size and model-family selection use training CV only
- [ ] Threshold selection does not use held-out test set

## Reporting

- [ ] Final test result and tuning result are separated
- [ ] Figure source files are traceable
- [ ] Original Figures 1-5 are not mixed with expanded Figures 6-10
- [ ] Any test-set-informed exploratory observation is labeled exploratory

## Current Findings

- The project rules and docs correctly emphasize subject-level validation and held-out institution testing.
- The current report wording should continue to avoid using held-out test performance as the reason for selecting channels, bands, thresholds, hyperparameters, or ensemble membership.
- Adversarial channel removal uses site labels; it should be reported as a pre-frozen domain-harmonization step, not as disease-label feature selection.
- The site-wise scaling protocol remains a point that must be described precisely. If it uses held-out test-site statistics, the report should call it site-wise/transductive harmonization rather than train-only preprocessing.
- No leakage-fixing code changes were made during this refactor pass.

