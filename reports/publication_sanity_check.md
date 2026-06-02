# Publication Sanity Check

Last updated: 2026-06-02

## Scope

This note checks the current EEG PD classification workflow against common
medical ML, diagnostic AI, and EEG-decoding reporting expectations. It is a
project sanity check, not a claim that the model is clinically validated.

## Current Expanded All6 Freeze Candidate

Dataset:

- Expanded Iowa/UI train, Jim/UNM held-out test.
- Raw data unit-aligned to microvolts before 0.3-30 Hz filtering and site-wise
  robust scaling.

Frozen train-CV policy:

- Recursive adversarial `drop6`.
- Window/step: `w40_s10`.
- Channel selection: cumulative importance threshold 0.60, producing 23
  channels.
- Band selection: manual top 4 bands: `6-8Hz`, `8-10Hz`, `2-4Hz`, `4-6Hz`.
- Model set: all6 (`LGBM`, `XGB`, `CatBoost`, `RF`, `SVM`, `LogReg`).
- Parameter profile: `all6_regularized`.
- Candidate rule: `gate_additive`.
- Gates: validation >= 0.79, gap <= 0.12, train >= 0.84.
- Ensemble size: 6, no model-family cap.
- Final threshold: 3 PD votes, selected from train-CV threshold table before
  held-out test use.
- Held-out final test: skipped during freeze/stability runs.

Seed stability:

| Seed | Config | Channels | Bands | Best model | Best val | Best gap | Ensemble | CV acc | CV std | CV threshold | Final threshold |
| ---: | --- | ---: | ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 42 | `w40_s10` | 23 | 4 | RF | 0.8374 | 0.1193 | RF/RF/XGB/CatBoost/RF/XGB | 0.8163 | 0.0928 | 3 | 3 |
| 123 | `w40_s10` | 23 | 4 | RF | 0.7963 | 0.0481 | RF/CatBoost/RF/XGB/LGBM/CatBoost | 0.8063 | 0.0857 | 3 | 3 |

Summary:

- Mean ensemble CV accuracy across the two checked seeds: 0.8113.
- Minimum ensemble CV accuracy: 0.8063.
- Max-min spread: 0.0100.
- Both seeds selected the same upstream feature settings and the same
  CV-suggested threshold.
- Ensemble family composition is RF/XGB/CatBoost dominant. This should be
  reported as an unconstrained all-model-pool ensemble, not as one model from
  each family.

## What The Current Pipeline Does Well

- Uses subject-level validation rather than random segment/window splits.
- Keeps institution-held-out final test separate from tuning and freeze runs.
- Freezes threshold from train-CV, not from held-out test performance.
- Uses an external held-out site for final generalization reporting.
- Records train-validation gaps and gate-passed status.
- Uses a simpler hand-crafted EEG feature family instead of fitting a deep
  network to a small number of subjects.
- Rebuilds mixed-source raw data after unit alignment, reducing an obvious
  preprocessing confound.
- Documents adversarial/domain channel removal as a harmonization step that must
  be frozen before final model evaluation.

## Remaining Risks To Disclose

- Sample size is still small at the subject level despite many EEG windows.
- Windowed segments are correlated; subject-wise aggregation and voting reduce
  but do not remove the need for cautious interpretation.
- Adversarial channel removal uses train/test site labels. It should be framed
  as a predefined domain-harmonization analysis, not as disease-feature
  discovery.
- Threshold was selected by CV. This is acceptable if frozen before final test,
  but it must be stated explicitly.
- Only two seeds have been checked for the current all6 candidate. This is
  reasonable for a time-constrained report but not strong enough for a robust
  clinical deployment claim.
- External held-out test is one site, not a broad multi-center prospective
  validation.

## Reporting Rules To Follow

Use these as manuscript rules:

1. Do not report segment-level accuracy as the main performance metric.
2. Report subject-level CV and held-out-site test separately.
3. State that all model selection, feature selection, channel/band selection,
   hyperparameter tuning, ensemble membership, and threshold selection were
   performed without using the held-out final test.
4. Report train-validation gap or an overfitting diagnostic table.
5. Report seed stability or state that seed stability is limited.
6. Report cohort size by subject, not only number of windows.
7. Report window size, step size, overlap, and subject-level grouping.
8. Report raw unit handling, filter range, scaling policy, and whether scaling
   statistics were fitted per training/site protocol.
9. Avoid claims such as "clinical diagnostic model" unless externally validated
   on a larger independent cohort.
10. Prefer wording such as "cross-site feasibility", "exploratory classifier",
    or "external-site generalization estimate" unless stronger validation is
    added.

## Why Some EEG Papers Report 99 Percent Accuracy

High reported accuracy in small EEG studies is often publishable because review
quality is uneven across domains and because methodological flaws can be subtle:

- Many papers count windows/segments as samples, so a study with 50 subjects can
  appear to have thousands of examples.
- Random segment splitting can place windows from the same subject in both train
  and test folds.
- EEG contains subject-identifying structure; a model can learn a subject
  fingerprint instead of disease physiology.
- Hyperparameters, feature selection, or thresholds are sometimes repeatedly
  adjusted using the nominal test set.
- Reviewers may focus on clinical plausibility or algorithm novelty and miss
  validation leakage.
- Some journals accept internal CV results as if they were external
  generalization.

This does not mean all high EEG results are invalid, but a 95-99 percent result
from a small subject count should be treated as suspicious unless it uses
subject-independent validation and preferably external-site testing.

## Guideline Anchors

- TRIPOD+AI recommends transparent reporting of prediction-model development
  and validation, including enough detail to appraise bias, reproducibility, and
  interpretation.
- PROBAST+AI focuses on risk of bias and applicability in prediction models,
  including whether analysis choices create optimistic performance estimates.
- STARD-AI is relevant when the model is framed as a diagnostic accuracy study.
- CLAIM is imaging-focused, but its AI reporting expectations are still useful:
  data sources, partitioning, preprocessing, model development, evaluation, and
  reproducibility should be explicit.
- EEG leakage literature specifically warns that segment-based validation can
  dramatically overestimate performance when subject identity crosses folds.

Key sources:

- TRIPOD+AI statement: https://www.bmj.com/content/385/bmj-2023-078378
- PROBAST+AI: https://www.bmj.com/content/388/bmj-2024-082505
- STARD-AI: https://www.nature.com/articles/s41591-025-03953-8
- CLAIM 2024 update: https://pubs.rsna.org/doi/10.1148/ryai.240300
- Data leakage in translational EEG: https://pmc.ncbi.nlm.nih.gov/articles/PMC11099244/
- EEG leakage/evaluation explainer: https://eegdash.org/concepts/leakage_and_evaluation.html

