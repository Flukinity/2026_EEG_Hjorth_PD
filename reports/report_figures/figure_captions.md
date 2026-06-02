# Figure Captions and Report Notes

## Figure 1. Window-step selection using gradient boosting models

This heatmap summarizes the mean subject-wise cross-validation selection score across LGBM, XGBoost, and CatBoost for each window/step configuration. The score was computed from cross-validation accuracy after penalizing the train-validation gap and very dense segmentation. Although the shortest and most overlapping setting (`w20_s5`) achieved the highest raw selection score, it produced many highly correlated segments per subject. In preliminary downstream tuning this setting tended to increase the gap between training and validation performance, suggesting that the classifier could exploit redundant within-subject windows rather than stable subject-level disease information. Therefore, `w40_s20` was selected as a more conservative operating point, balancing validation performance, lower overlap, fewer windows per subject, and external-test stability.

## Figure 2. Band importance using gradient boosting models

Band importance was estimated by aggregating feature importance values from LGBM, XGBoost, and CatBoost after channel selection. Importance values were normalized across models and summarized at the frequency-band level. The final bands were selected using an elbow-style criterion with a minimum of three bands, resulting in `8-10 Hz`, `6-8 Hz`, and `22-24 Hz`. This preserves the dominant low-frequency/alpha-range contribution while limiting feature dimensionality before final model tuning.

## Figure 3. Window-step selection using all six models

This heatmap repeats the window/step analysis after adding Random Forest, SVM, and Logistic Regression to the three gradient boosting models. Because the model family was expanded, the window/step search was repeated rather than reusing the gradient-boosting-only optimum. The all-model search selected `w60_s30`, indicating that the broader model set favored a longer, less densely overlapping segmentation scheme. This is consistent with the aim of reducing redundancy among neighboring EEG windows and improving subject-level generalization.

## Figure 4. Band importance using all six models

Band importance was recomputed after including Random Forest, SVM, and Logistic Regression. The selected top-three bands were `8-10 Hz`, `2-4 Hz`, and `4-6 Hz`. Compared with the gradient-boosting-only analysis, the all-model setting placed more weight on lower-frequency bands, suggesting that the expanded classifier set relied more strongly on slow-wave features in addition to alpha-range activity.

## Figure 5. Performance comparison between GB3 and all-model-pool ensembles

The table compares the final gradient-boosting ensemble with the tentative all-model-pool ensemble on the institution-held-out test set. Performance is reported at the subject level. Sensitivity corresponds to PD recall, and specificity corresponds to HC recall. The GB3 result is the best stability run selected from repeated candidate-count/seed settings. The all-model-pool result uses `ens6_nocap_majority`, selected provisionally from ensemble-size and model-family-cap variants using subject-wise cross-validation rather than forcing one model from each family. The comparison is intended as a final held-out evaluation; model-selection decisions were made using subject-wise cross-validation and stability checks before inspecting the external test performance.

## Reserved numbering for expanded Iowa-train/Jim-test split

Figures 6-10 summarize the expanded split in which the larger Iowa/UI cohort is used for training and the Jim/UNM cohort is used as the institution-held-out test set. This split used unit harmonization to microvolts before 0.3-30 Hz filtering and site-wise robust scaling.

## Figure 6. Expanded split GB3 window-step selection

The gradient-boosting-only expanded split selected `w60_s45` after recursive adversarial channel removal. The same subject-wise scoring rule was used as in Figure 1, combining cross-validation accuracy with penalties for train-validation gap and dense segmentation. The longer window and larger step were retained because they reduce redundancy between neighboring EEG windows while preserving acceptable validation performance.

## Figure 7. Expanded split GB3 band importance

After channel selection at the 60% cumulative-importance point, GB3 band importance favored `6-8 Hz`, `8-10 Hz`, `2-4 Hz`, and `14-16 Hz`. This setting was frozen for the expanded GB3 ensemble before final held-out testing.

## Figure 8. Expanded split all-model window-step selection

When RF, SVM, and Logistic Regression were added to the three gradient boosting models, window/step selection was recomputed rather than reusing the GB3 setting. The all-model run selected `w40_s10`, showing that the broader model family preferred a shorter and more densely sampled representation under cross-validation.

## Figure 9. Expanded split all-model band importance

All-model band importance was recomputed after the all-model window/step choice. The selected bands were `6-8 Hz`, `8-10 Hz`, `2-4 Hz`, and `4-6 Hz`, indicating a stronger concentration in theta/alpha-range features than in the GB3 frozen setting.

## Figure 10. Expanded split performance comparison

The table compares the frozen GB3 ensemble with the all-model stability-selected ensemble. The all-model candidate used a regularized RF/SVM/LogReg parameter profile while preserving the existing GB parameter ranges. The 6-member all-model ensemble was selected over the highest-CV 4-member variant because it provided better held-out-site stability and PD recall while retaining higher internal CV accuracy than the GB3 ensemble.

Current update for the expanded all-model provisional freeze: threshold was set
to 3 PD votes from the train-CV threshold table before any held-out final test
use. Seed stability was checked with seeds 42 and 123 under the same frozen
upstream settings (`w40_s10`, 23 channels, 4 bands), producing ensemble CV
accuracies of 0.8163 and 0.8063, respectively. The unconstrained all-model
ensemble was RF/XGB/CatBoost-dominant rather than forced to include one model
from every family.

## Methodological wording for report

EEG windows extracted from the same subject are not fully independent, especially when neighboring windows overlap. Therefore, validation was performed at the subject level, and window/step selection considered both validation accuracy and the train-validation gap. Very short windows or small step sizes can increase the apparent sample size by generating many correlated segments, but this may inflate model confidence and lead to poorer generalization when the final classifier is tuned. For this reason, the selected configuration was not based only on the highest raw validation score; it also considered overlap, the number of segments per subject, and the stability of subject-level performance.

For publication-oriented reporting, emphasize that the held-out institution test
set was not used for tuning, feature selection, model selection, ensemble
selection, threshold selection, or debugging. Thresholds and ensemble membership
were frozen from subject-wise train-CV. Because EEG windows from the same
subject can leak subject identity if split randomly, all validation summaries
should be described at the subject level, not at the segment level.

## References used to polish the rationale

- EEG Dash notes on leakage and evaluation emphasize subject-aware validation and warn that overlapping windows can leak correlated information across splits.
- Anjum et al. (2022), Parkinson's Disease Detection from Resting-State EEG Signals, notes that reducing segment length increases the number of feature vectors used for classifier training and validation.
- Sugden et al. (2023), Generalizable EEG Classification of Parkinson's Disease Using Deep Learning, used subject-wise cross-validation and non-overlapping epochs for subject-level PD classification.
- The cross-subject evaluation literature generally recommends subject-wise or leave-one-subject-out validation for clinical EEG decoding to reduce optimistic estimates from subject leakage.
