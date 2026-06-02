# Document Editing Handoff

This handoff is for continuing report/document editing in ChatGPT or another writing environment. It summarizes what the attached Word file and figure captions contain, and what should or should not be changed during writing.

## Files to hand over

- `reports/eeg_pd_figures_methods.docx`
  - Main Word draft containing Figures 1-10, embedded captions, and two Methods drafts.
- `reports/report_figures/figure_captions.md`
  - Markdown caption/rationale source text used for the figures.
- `reports/document_editing_handoff.md`
  - This handoff file.
- `reports/publication_sanity_check.md`
  - Publication-oriented checklist covering leakage, subject-wise validation,
    threshold freezing, seed stability, and cautious claim wording.

## Project context

The project builds a Parkinson's disease (PD) vs healthy control (HC) classifier from resting-state EEG. The pipeline is based on Hjorth parameters extracted from band-filtered EEG.

Core pipeline:

1. Raw EEG harmonization, including unit alignment to microvolts where needed.
2. 0.3-30 Hz filtering.
3. Site-wise robust scaling.
4. 2-Hz band features from 0-30 Hz.
5. Hjorth Activity, Mobility, and Complexity extraction.
6. Window/step selection.
7. Adversarial validation to identify site-discriminative channels.
8. Channel and band selection.
9. Subject-level classifier training and evaluation.

Important reporting rule:

- The institution-held-out test set must be described as final evaluation only.
- Do not write that the test set was used for tuning, feature selection, threshold selection, model selection, or debugging.

## Figure map

### Figures 1-5: original/paper-like split

Figure 1:

- GB3 window/step heatmap.
- GB3 means LGBM, XGBoost, and CatBoost.
- Final selected setting: `w40_s20`.
- Rationale: `w20_s5` had high score but too many correlated segments and greater overfitting risk; `w40_s20` was more conservative.

Figure 2:

- GB3 band importance.
- Final selected bands: `8-10 Hz`, `6-8 Hz`, `22-24 Hz`.
- Rationale: elbow-style band selection with minimum 3 bands.

Figure 3:

- All-model-pool window/step heatmap.
- Model pool: LGBM, XGBoost, CatBoost, Random Forest, SVM, Logistic Regression.
- Final selected setting: `w60_s30`.
- Rationale: all-model analysis was recomputed rather than reusing the GB3 optimum.

Figure 4:

- All-model-pool band importance.
- Final selected bands: `8-10 Hz`, `2-4 Hz`, `4-6 Hz`.

Figure 5:

- Performance table comparing:
  - GB3 stability-selected ensemble.
  - All-model-pool tentative final ensemble.
- All-model-pool candidate currently used: `ens6_nocap_majority`.
- `ens6_nocap_majority` means ensemble size 6, no model-family cap, selected by candidate score rather than forcing one model from each family.
- This is tentative because it was checked over saved candidates with seeds 42 and 123; more seeds would strengthen the stability claim.

### Figures 6-10: expanded Iowa/UI-train and Jim/UNM-test split

Figure 6:

- Expanded split GB3 window/step heatmap.
- Final selected setting: `w60_s45`.

Figure 7:

- Expanded split GB3 band importance.
- Final selected bands: `6-8 Hz`, `8-10 Hz`, `2-4 Hz`, `14-16 Hz`.

Figure 8:

- Expanded split all-model window/step heatmap.
- Final selected setting: `w40_s10`.

Figure 9:

- Expanded split all-model band importance.
- Final selected bands: `6-8 Hz`, `8-10 Hz`, `2-4 Hz`, `4-6 Hz`.

Figure 10:

- Expanded split performance table comparing:
  - Frozen GB3 ensemble.
  - All-model stability-selected ensemble.
- Expanded all-model provisional candidate: recursive `drop6`, `w40_s10`, 23
  channels, 4 bands, `all6_regularized`, `ens6`, no model-family cap.
- The all-model ensemble threshold was frozen as 3 PD votes from train-CV before
  held-out final test use.
- Seed stability was checked with seeds 42 and 123:
  - seed 42 CV accuracy: about 81.6%;
  - seed 123 CV accuracy: about 80.6%.
- This should be described as an unconstrained all-model-pool comparator with an
  RF/XGB/CatBoost-dominant selected ensemble, not as a forced one-model-per-family
  ensemble.

## Current key results to preserve

Original/paper-like split:

- GB3 Figure 5 row:
  - Window/step: `w40_s20`
  - Channels: 29
  - Bands: 3
  - CV accuracy: about 72.4%
  - Test accuracy: about 82.1%
  - HC specificity/recall: about 85.7%
  - PD sensitivity/recall: about 78.6%
- All-model-pool `ens6_nocap_majority` Figure 5 row:
  - Window/step: `w60_s30`
  - Channels: 37
  - Bands: 3
  - Mean CV accuracy: about 82.2%
  - Mean test accuracy: about 75.0%
  - HC specificity/recall: about 71.4%
  - PD sensitivity/recall: about 78.6%

Expanded split:

- Provisional GB3 train-CV freeze:
  - recursive `drop6`, top 10 channels, `band_k=3`, `w60_s45`
  - ensemble CV accuracy: about 79.6%
  - held-out final test intentionally skipped during this freeze pass
- Provisional all-model train-CV freeze:
  - recursive `drop6`, `w40_s10`, 23 channels, `band_k=4`
  - threshold: 3 PD votes, selected from train-CV before held-out test use
  - seed 42 CV accuracy: about 81.6%
  - seed 123 CV accuracy: about 80.6%
  - held-out final test intentionally skipped during this freeze pass

## Methods text in the Word file

The Word file contains two Methods versions:

1. Simple Version
   - Shorter, report-ready overview.
   - Covers preprocessing, feature extraction, subject-wise CV, adversarial channel removal, model families, ensemble selection, and held-out testing.

2. Detailed Version with Step-by-Step Rationale
   - Longer version explaining why each step was chosen.
   - Includes:
     - Data harmonization and preprocessing.
     - Hjorth feature extraction.
     - Window/step selection.
     - Adversarial channel removal.
     - Channel and band selection.
     - Model tuning and ensemble selection.
     - Evaluation and reporting.

Suggested editing approach:

- Keep both versions for now.
- Polish the Simple Version into the main report Methods if space is limited.
- Use the Detailed Version as supplementary methods, appendix material, or as source text for explaining decisions in the Results/Discussion.

## Important wording cautions

Avoid saying:

- “The model achieved the same performance as the paper.”
- “The test set was used to select the final model.”
- “Segment-level samples were independent.”
- “All-model ensemble is superior” unless the metric context is specified.
- “The channel removal definitely removes artifacts” without qualification.

Prefer saying:

- “Subject-wise cross-validation was used for model selection.”
- “The held-out institution cohort was reserved for final evaluation.”
- “The held-out test set was not used for tuning, feature selection, threshold
  selection, model selection, ensemble selection, or debugging.”
- “Overlapping EEG windows may be correlated; therefore, validation and voting were performed at the subject level.”
- “Adversarial validation was used to reduce site-discriminative channel dependence.”
- “All-model results are reported as a comparator to the GB3 ensemble.”
- “The expanded split showed a tradeoff between internal CV performance and held-out-site generalization.”
- “The current model should be interpreted as an exploratory cross-site EEG
  classifier rather than a clinically validated diagnostic model.”

## Remaining uncertainty / risks

- Subject count is small, so reported test accuracy may have high variance.
- The all-model `ens6_nocap_majority` candidate is currently tentative; more seeds or candidate counts would improve confidence.
- The exact clinical claim strength still needs user/professor decision.
- The final metric priority is not frozen: accuracy, PD sensitivity, and specificity can favor different model choices.
- If the final report emphasizes clinical screening, PD sensitivity may deserve more discussion than overall accuracy.
- If the final report emphasizes robust diagnosis, balanced sensitivity/specificity and external-site generalization should be emphasized.

## Editing task recommendation

For the next writing/editing session:

1. Polish figure captions into formal academic prose.
2. Choose either Simple Methods as the main Methods section or merge it with selected details from the Detailed Version.
3. Add a short limitations paragraph emphasizing small sample size, cross-site shift, overlapping-window correlation, and the need for external validation.
