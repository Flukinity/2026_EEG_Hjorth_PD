# External Literature Audit: EEG-PD Hjorth Pipeline Parameters

## Executive Summary

- Strong support exists for **subject-wise grouping**, **train-only preprocessing/feature selection**, **inner-CV-only model selection before held-out-site testing**, and **balanced accuracy with sensitivity/specificity reporting**. These are supported by EEG leakage literature, medical ML reporting guidance, and official ML documentation.
- Moderate EEG-PD support exists for **canonical frequency-band EEG features**, **classical EEG-ML classifiers**, and **multicenter harmonization as an analysis candidate**. The support does not imply that any exact channel count, band count, or HPO budget is standard.
- **0.3–30 Hz primary filtering** and **0.3–40 Hz sensitivity** are defensible EEG preprocessing choices, but they should be described as pre-specified analysis choices, not as universal PD standards.
- **2-Hz spectral bins** are defensible as a fixed high-resolution DSP representation, but canonical EEG bands are better supported for EEG-PD interpretability and cross-study comparability.
- **Cumulative importance 60%/80%, minimum 10 channels, elbow channel selection, bandelbowmin3, bandk3, and bandk4** lack direct EEG-PD standards. They can remain only as pre-specified bounded candidates or sensitivity analyses, with stability review.
- **n_candidates=25/50/60** and **ens3/ens5** lack direct literature support as exact numbers. n=25 should be pilot-only, n=50 should be reduced-budget sensitivity, and n=60 should be described as a compute-constrained formal budget, not a standard.
- **Log-uniform sampling for scale parameters** has strong general HPO support. The exact bounds for model-specific search spaces are defensible only as documentation-informed, conservative bounded ranges.
- **KNN and GaussianNB feature selection** should be revised: they should use all features or a CV-fitted model-agnostic feature set, not native feature importance.
- **Held-out-site harmonization** must be split into two protocols: a deployment-oriented train-only protocol and a separately labeled transductive research sensitivity protocol if unlabeled held-out-site distributions are used.
- **Composite additive/multiplicative scores** should not be the primary selection rule. Use balanced accuracy plus pre-specified gates, secondary metrics, and near-tie parsimony; composite scores can be sensitivity only.

## Evidence Map Table

| Item | Current Policy | Evidence Level | Support Strength | Recommended Action | Key Sources |
|---|---|---|---|---|---|
| 1. 0.3–30 Hz primary filtering | 0.3–30 Hz primary preprocessing | EEG | moderate | keep primary | R1,R5,R6 |
| 2. 0.3–40 Hz sensitivity | Optional 0.3–40 Hz sensitivity | EEG | moderate | keep bounded candidate | R5,R6 |
| 3. 2-Hz bins 0–30 Hz | 2 Hz frequency bins from 0–30 Hz | general ML-HPO-DSP | indirect but defensible | keep bounded candidate | R1,R5 |
| 4. Site-wise robust scaling / harmonization | Site-wise robust scaling/harmonization | EEG-PD | moderate | keep bounded candidate | R1,R13,R14 |
| 5. Use site grouping but not disease labels | Scaler/harmonization may use site grouping, not labels | medical ML | strong | keep primary | R8,R13,R14 |
| 6. Held-out-site info for harmonization | Research comparison vs deployment-ready protocol | medical ML | revise before formal run | needs user decision | R13,R14 |
| 7. Window length grid | Window length candidate grid | EEG | indirect but defensible | keep bounded candidate | R5,R7 |
| 8. Step/overlap grid | Step size / overlap candidate grid | EEG | indirect but defensible | keep bounded candidate | R5,R7 |
| 9. Small step-size correlation | Concern that many correlated segments inflate evidence | EEG | strong | keep primary | R7,R8 |
| 10. Subject-level grouping/voting/metrics | Subject-wise grouping and subject-level predictions | EEG | strong | keep primary | R7,R9 |
| 11. 60/80% cumulative importance | Cumulative importance thresholds 60% and 80% | similar small-sample high-dimensional ML | weak / sensitivity only | keep bounded candidate | R15,R16,R35 |
| 12. Minimum 10 channels | Minimum 10 channels | no good support found | weak / sensitivity only | keep bounded candidate | R15,R16 |
| 13. Elbow channel selection | Elbow/knee channel selection | general ML-HPO-DSP | indirect but defensible | keep bounded candidate | R15,R35 |
| 14. Channel stability review | Stability review before freeze | similar small-sample high-dimensional ML | moderate | keep primary | R15,R16 |
| 15. Extreme low-channel guard | Reject/move extreme low-channel solutions | similar small-sample high-dimensional ML | indirect but defensible | move to sensitivity | R15,R16 |
| 16. All-band baseline | All bands as no-selection baseline | EEG-PD | moderate | keep primary | R1,R2,R4 |
| 17. Band elbow min 3 | Elbow/knee band selection with min 3 bands | general ML-HPO-DSP | weak / sensitivity only | keep bounded candidate | R1,R15 |
| 18. Top 3 / top 4 bands | Top 3 and top 4 band candidates | no good support found | weak / sensitivity only | keep bounded candidate | R1,R2 |
| 19. Exact top-k support | Whether exact top-k band count has literature support | no good support found | weak / sensitivity only | move to sensitivity | R1,R2,R15 |
| 20. Canonical bands vs 2-Hz bins | Which representation is more defensible | EEG-PD | moderate | keep primary for canonical; bounded for 2-Hz | R1,R2,R5 |
| 21. Balanced accuracy primary | Balanced accuracy as primary metric | medical ML | strong | keep primary | R1,R10,R11 |
| 22. Sensitivity/specificity secondary | PD recall/sensitivity and HC specificity/recall | medical ML | strong | keep primary | R2,R10,R11 |
| 23. F1 secondary | F1 as secondary metric | medical ML | moderate | keep bounded candidate | R10,R11 |
| 24. CV variance stability | CV variance / standard deviation criterion | medical ML | moderate | keep bounded candidate | R12,R15 |
| 25. Gate filtering | Minimum validation, max gap, min train score | general ML-HPO-DSP | indirect but defensible | keep bounded candidate | R8,R12 |
| 26. Additive vs multiplicative score | Composite score design | no good support found | revise before formal run | move to sensitivity | R10,R12 |
| 27. Near-tie simplicity | Near-tie rule preferring simpler model/features | medical ML | moderate | keep primary | R11,R12 |
| 28. Random/grid/Bayesian | Random search vs grid vs Bayesian for this scale | general ML-HPO-DSP | strong | keep primary | R17,R18 |
| 29. n=25 pilot | n=25 pilot/provisional | general ML-HPO-DSP | weak / sensitivity only | keep bounded candidate | R17,R18 |
| 30. n=60 formal | n=60 freeze-ready when feasible | general ML-HPO-DSP | weak / sensitivity only | keep bounded candidate | R17,R18 |
| 31. n=50 sensitivity | n=50 reduced-budget sensitivity | general ML-HPO-DSP | weak / sensitivity only | move to sensitivity | R17,R18 |
| 32. Boundary concentration | Boundary concentration diagnostic | general ML-HPO-DSP | moderate | keep primary | R18,R24,R26,R28 |
| 33. Candidate pass/fail | Candidate pass/fail diagnostic | general ML-HPO-DSP | indirect but defensible | keep bounded candidate | R11,R12 |
| 34. Seed stability | Seed stability check | general ML-HPO-DSP | moderate | keep primary | R12,R15 |
| 35. Nested/inner-CV only | Nested or inner-CV-only selection before held-out test | medical ML | strong | keep primary | R8,R11,R12 |
| 36. Model-wise selection | Model-wise selection instead of grouped GB3/all6 | medical ML | moderate | keep primary | R8,R11,R12 |
| 37. Classical models | LR, shrinkage LDA, GNB, KNN, SVM | EEG-PD | moderate | keep primary | R1,R2,R20,R30,R31,R32,R33,R34 |
| 38. RF/ExtraTrees | RF and ExtraTrees inclusion | EEG-PD | moderate | keep bounded candidate | R2,R21,R22,R23 |
| 39. Gradient boosting | LightGBM, XGBoost, CatBoost inclusion | general ML-HPO-DSP | indirect but defensible | keep bounded candidate | R24,R26,R28 |
| 40. ExtraTrees category | ExtraTrees as RF-like randomized tree ensemble | general ML-HPO-DSP | strong | keep primary | R21,R23 |
| 41. KNN/GNB feature selection | All-feature or model-agnostic feature selection | general ML-HPO-DSP | moderate | revise before formal run | R31,R34,R35 |
| 42. Best vs ens3/ens5 | Best single vs within-model ens3 vs ens5 | general ML-HPO-DSP | weak / sensitivity only | move to sensitivity | R11,R12 |
| 43. Small/pruned ensemble | Smallest near-tied ensemble rationale | general ML-HPO-DSP | indirect but defensible | keep bounded candidate | R11,R12 |
| 44. Cross-model ensemble secondary | Cross-model ensemble only sensitivity after freeze | medical ML | moderate | move to sensitivity | R8,R11,R12 |
| 45. No forced family caps | Avoid forced caps/diversity unless pre-specified | medical ML | moderate | keep primary | R11,R12 |
| 46. Log-uniform scale parameters | C, gamma, regularization, learning rate, NB smoothing | general ML-HPO-DSP | strong | keep primary | R17,R18,R19 |
| 47. Moderate tree depths | Shallow-to-moderate depths for small subject count | general ML-HPO-DSP | moderate | keep bounded candidate | R22,R24,R26,R28 |
| 48. Class weighting | Class weighting where supported | medical ML | moderate | keep bounded candidate | R10,R22,R32,R33 |
| 49. RF/ExtraTrees ranges | n_estimators 500–1500; depth; leaf; split; max_features | general ML-HPO-DSP | indirect but defensible | keep bounded candidate | R22,R23 |
| 50. LGBM ranges | learning_rate, max_depth, num_leaves, child, sampling, regularization | general ML-HPO-DSP | indirect but defensible | keep bounded candidate | R24,R25 |
| 51. XGB ranges | learning_rate, depth, child_weight, sampling, gamma, alpha/lambda | general ML-HPO-DSP | indirect but defensible | keep bounded candidate | R26,R27 |
| 52. CatBoost ranges | learning_rate, depth, l2_leaf_reg, random_strength, subsample | general ML-HPO-DSP | indirect but defensible | keep bounded candidate | R28,R29 |
| 53. Logistic Regression ranges | C 1e-3–1e2 log-uniform; L2; class_weight | general ML-HPO-DSP | strong | keep bounded candidate | R19,R33 |
| 54. SVM ranges | C, linear/RBF, gamma, class_weight | EEG | strong | keep bounded candidate | R2,R19,R32 |
| 55. LDA shrinkage | shrinkage auto or 0–1 | similar small-sample high-dimensional ML | strong | keep bounded candidate | R20,R30 |
| 56. GaussianNB smoothing | var_smoothing 1e-12–1e-6 log-uniform | general ML-HPO-DSP | moderate | keep bounded candidate | R19,R31 |
| 57. KNN ranges | odd neighbors 3–21; weights; Manhattan/Euclidean | general ML-HPO-DSP | moderate | keep bounded candidate | R34 |

## Detailed Notes By Section

### A. Preprocessing / Signal Processing

#### 1. 0.3–30 Hz primary filtering

- **Evidence level:** EEG
- **Specific sources:** **Machine Learning-Based Detection of Parkinson’s Disease From Resting-State EEG: A Multi-Center Study** (2023; DOI: 10.1109/EMBC40787.2023.10340700; PubMed: https://pubmed.ncbi.nlm.nih.gov/38083565/; arXiv: https://arxiv.org/abs/2303.01389) — Direct EEG-PD multicenter ML study using clinically validated frequency-band PSD features, feature selection, harmonization, logistic regression, and balanced accuracy by center. **Electroencephalography Signal Processing: A Comprehensive Review** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10385593/) — Broader EEG signal-processing review supporting preprocessing, filtering, spectral analysis, and feature-engineering framing. **Background information on filtering** (current docs; https://mne.tools/stable/auto_tutorials/preprocessing/25_background_filtering.html) — Official EEG/MEG software guidance on filtering choices and their consequences; supports cautious description rather than universal filtering standards.
- **Defensibility:** yes with wording caution
- **Assessment:** Filtered EEG-PD studies support frequency-band analysis, and broader EEG guidance supports filtering, but no source establishes 0.3–30 Hz as the unique PD-Hjorth standard.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** Continuous EEG was band-pass filtered from 0.3 to 30 Hz for the primary analysis to retain slow-to-beta EEG activity while attenuating slow drift and higher-frequency noise.
- **Suggested Limitations wording:** The 0.3–30 Hz passband is consistent with common EEG preprocessing practice but is not a Parkinson’s disease EEG consensus standard.

#### 2. 0.3–40 Hz sensitivity

- **Evidence level:** EEG
- **Specific sources:** **Electroencephalography Signal Processing: A Comprehensive Review** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10385593/) — Broader EEG signal-processing review supporting preprocessing, filtering, spectral analysis, and feature-engineering framing. **Background information on filtering** (current docs; https://mne.tools/stable/auto_tutorials/preprocessing/25_background_filtering.html) — Official EEG/MEG software guidance on filtering choices and their consequences; supports cautious description rather than universal filtering standards.
- **Defensibility:** yes with wording caution
- **Assessment:** Broader EEG practice supports considering 35–40 Hz upper cutoffs when beta/low-gamma information is relevant; this is not a direct EEG-PD standard.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** A 0.3–40 Hz preprocessing variant was retained as a pre-specified sensitivity analysis.
- **Suggested Limitations wording:** The higher low-pass cutoff may retain additional physiological information but may also increase vulnerability to muscle and line-noise contamination.

#### 3. 2-Hz bins 0–30 Hz

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Machine Learning-Based Detection of Parkinson’s Disease From Resting-State EEG: A Multi-Center Study** (2023; DOI: 10.1109/EMBC40787.2023.10340700; PubMed: https://pubmed.ncbi.nlm.nih.gov/38083565/; arXiv: https://arxiv.org/abs/2303.01389) — Direct EEG-PD multicenter ML study using clinically validated frequency-band PSD features, feature selection, harmonization, logistic regression, and balanced accuracy by center. **Electroencephalography Signal Processing: A Comprehensive Review** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10385593/) — Broader EEG signal-processing review supporting preprocessing, filtering, spectral analysis, and feature-engineering framing.
- **Defensibility:** yes with wording caution
- **Assessment:** Fine spectral bins are defensible as DSP feature engineering, but EEG-PD sources more directly support canonical bands than fixed 2-Hz bins.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Hjorth features were also extracted from pre-specified 2-Hz frequency bins between 0 and 30 Hz to provide a fixed high-resolution spectral representation.
- **Suggested Limitations wording:** The 2-Hz bin width is an engineering choice and should not be interpreted as an EEG-PD standard.

#### 4. Site-wise robust scaling / harmonization

- **Evidence level:** EEG-PD
- **Specific sources:** **Machine Learning-Based Detection of Parkinson’s Disease From Resting-State EEG: A Multi-Center Study** (2023; DOI: 10.1109/EMBC40787.2023.10340700; PubMed: https://pubmed.ncbi.nlm.nih.gov/38083565/; arXiv: https://arxiv.org/abs/2303.01389) — Direct EEG-PD multicenter ML study using clinically validated frequency-band PSD features, feature selection, harmonization, logistic regression, and balanced accuracy by center. **Efficacy of MRI data harmonization in the age of machine learning** (2024; https://www.nature.com/articles/s41597-023-02421-7) — Neuroimaging harmonization study explicitly noting harmonization parameters should be optimized on training data and applied to test data to avoid leakage. **Impact of Leakage on Data Harmonization in Machine Learning Pipelines in Class Imbalance Across Sites** (2024/2025; arXiv: https://arxiv.org/abs/2410.19643) — Biomedical harmonization leakage study showing ComBat-like harmonization can leak target information when class balance differs across sites.
- **Defensibility:** yes with wording caution
- **Assessment:** Direct multicenter EEG-PD work evaluates harmonization, and broader neuroimaging ML supports site harmonization, but leakage control is essential.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Site-aware scaling/harmonization was evaluated as a pre-specified preprocessing candidate and fitted within the training data of each resampling split.
- **Suggested Limitations wording:** Harmonization may reduce site effects but can also remove disease-related variance, especially when disease prevalence differs by site.

#### 5. Use site grouping but not disease labels

- **Evidence level:** medical ML
- **Specific sources:** **Common pitfalls and recommended practices: data leakage** (current docs; https://scikit-learn.org/stable/common_pitfalls.html) — Official ML documentation stating preprocessing must be fitted on training data only and test data must not be included in fit/fit_transform. **Efficacy of MRI data harmonization in the age of machine learning** (2024; https://www.nature.com/articles/s41597-023-02421-7) — Neuroimaging harmonization study explicitly noting harmonization parameters should be optimized on training data and applied to test data to avoid leakage. **Impact of Leakage on Data Harmonization in Machine Learning Pipelines in Class Imbalance Across Sites** (2024/2025; arXiv: https://arxiv.org/abs/2410.19643) — Biomedical harmonization leakage study showing ComBat-like harmonization can leak target information when class balance differs across sites.
- **Defensibility:** yes
- **Assessment:** The key support is leakage avoidance: site can be a technical batch variable, while labels must not be used in preprocessing for validation/test data.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** Site membership was used only as a technical grouping variable for scaling/harmonization; disease labels were not used to fit preprocessing parameters.
- **Suggested Limitations wording:** Even label-free harmonization can be problematic when site and diagnosis are correlated, so non-harmonized sensitivity results should be reported.

#### 6. Held-out-site info for harmonization

- **Evidence level:** medical ML
- **Specific sources:** **Efficacy of MRI data harmonization in the age of machine learning** (2024; https://www.nature.com/articles/s41597-023-02421-7) — Neuroimaging harmonization study explicitly noting harmonization parameters should be optimized on training data and applied to test data to avoid leakage. **Impact of Leakage on Data Harmonization in Machine Learning Pipelines in Class Imbalance Across Sites** (2024/2025; arXiv: https://arxiv.org/abs/2410.19643) — Biomedical harmonization leakage study showing ComBat-like harmonization can leak target information when class balance differs across sites.
- **Defensibility:** revise before formal run
- **Assessment:** Using held-out-site distributional information is not equivalent to prospective deployment. Literature supports train-only fitting to avoid leakage; transductive comparisons must be explicitly labeled.
- **Recommended pipeline action:** needs user decision
- **Suggested Methods wording:** The primary deployment-oriented protocol fitted harmonization parameters without using held-out-site samples. Any analysis using unlabeled held-out-site distributional information was labeled as a transductive research sensitivity analysis.
- **Suggested Limitations wording:** Transductive harmonization is not a strict deployment-ready external-validation protocol and may overstate performance under prospective use.

### B. Windowing / Segmentation

#### 7. Window length grid

- **Evidence level:** EEG
- **Specific sources:** **Electroencephalography Signal Processing: A Comprehensive Review** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10385593/) — Broader EEG signal-processing review supporting preprocessing, filtering, spectral analysis, and feature-engineering framing. **Data leakage in deep learning studies of translational EEG** (2024; https://pmc.ncbi.nlm.nih.gov/articles/PMC11099244/) — EEG-specific leakage paper showing segment-level splitting can leak subject information when multiple EEG segments come from the same subject.
- **Defensibility:** yes with wording caution
- **Assessment:** EEG segmentation is common, but there is no universal EEG-PD Hjorth window length. Treat as a frozen candidate grid.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Window length was selected from a pre-specified grid within inner CV.
- **Suggested Limitations wording:** Window length was treated as an analysis parameter because no disease-specific consensus value exists.

#### 8. Step/overlap grid

- **Evidence level:** EEG
- **Specific sources:** **Electroencephalography Signal Processing: A Comprehensive Review** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10385593/) — Broader EEG signal-processing review supporting preprocessing, filtering, spectral analysis, and feature-engineering framing. **Data leakage in deep learning studies of translational EEG** (2024; https://pmc.ncbi.nlm.nih.gov/articles/PMC11099244/) — EEG-specific leakage paper showing segment-level splitting can leak subject information when multiple EEG segments come from the same subject.
- **Defensibility:** yes with wording caution
- **Assessment:** Overlap/step choices are common EEG engineering choices but create correlated samples if interpreted segment-wise.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Step size/overlap was selected from a pre-specified grid within inner CV.
- **Suggested Limitations wording:** Overlapping windows increase apparent segment count but do not create independent subjects.

#### 9. Small step-size correlation

- **Evidence level:** EEG
- **Specific sources:** **Data leakage in deep learning studies of translational EEG** (2024; https://pmc.ncbi.nlm.nih.gov/articles/PMC11099244/) — EEG-specific leakage paper showing segment-level splitting can leak subject information when multiple EEG segments come from the same subject. **Common pitfalls and recommended practices: data leakage** (current docs; https://scikit-learn.org/stable/common_pitfalls.html) — Official ML documentation stating preprocessing must be fitted on training data only and test data must not be included in fit/fit_transform.
- **Defensibility:** yes
- **Assessment:** EEG-specific leakage literature directly supports the concern that multiple segments from one subject are statistically non-independent.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** Because overlapping or adjacent segments are correlated, all validation splitting and final metrics were performed at the subject level.
- **Suggested Limitations wording:** Segment-level augmentation can improve numerical stability but may overstate precision if subject-level grouping is not enforced.

#### 10. Subject-level grouping/voting/metrics

- **Evidence level:** EEG
- **Specific sources:** **Data leakage in deep learning studies of translational EEG** (2024; https://pmc.ncbi.nlm.nih.gov/articles/PMC11099244/) — EEG-specific leakage paper showing segment-level splitting can leak subject information when multiple EEG segments come from the same subject. **Cross-validation: evaluating estimator performance** (current docs; https://scikit-learn.org/stable/modules/cross_validation.html) — Official documentation supporting grouped CV and estimator evaluation under resampling.
- **Defensibility:** yes
- **Assessment:** Subject-wise separation is directly supported by EEG leakage literature and grouped CV guidance.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** Segments from the same participant were never split across training and validation folds; segment predictions were aggregated to subject-level predictions before metric calculation.
- **Suggested Limitations wording:** Subject-level voting reduces segment leakage but does not remove between-site distribution shift.

### C. Channel Selection

#### 11. 60/80% cumulative importance

- **Evidence level:** similar small-sample high-dimensional ML
- **Specific sources:** **On the Stability of Feature Selection Algorithms** (2018; https://jmlr.org/papers/v18/17-514.html) — General feature-selection stability paper defining stability as robustness of selected features to sampling/stochastic variation. **Utilizing stability criteria in choosing feature selection methods yields reproducible results in microbiome data** (2021; https://pmc.ncbi.nlm.nih.gov/articles/PMC9787628/) — Similar high-dimensional biomedical feature-selection paper supporting stability as a reproducibility criterion. **Feature selection documentation** (current docs; https://scikit-learn.org/stable/modules/feature_selection.html) — Official feature-selection documentation supporting fitting selectors as part of the ML pipeline, with caveats for supervised selection.
- **Defensibility:** weak but acceptable as sensitivity
- **Assessment:** No direct EEG-PD or EEG standard supports 60% or 80%. Stability/feature-selection literature supports reviewing feature subsets, not these exact thresholds.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Cumulative-importance thresholds of 60% and 80% were evaluated as pre-specified feature-reduction candidates.
- **Suggested Limitations wording:** The exact cumulative-importance thresholds are heuristic and were not interpreted as established EEG-PD cutoffs.

#### 12. Minimum 10 channels

- **Evidence level:** no good support found
- **Specific sources:** **On the Stability of Feature Selection Algorithms** (2018; https://jmlr.org/papers/v18/17-514.html) — General feature-selection stability paper defining stability as robustness of selected features to sampling/stochastic variation. **Utilizing stability criteria in choosing feature selection methods yields reproducible results in microbiome data** (2021; https://pmc.ncbi.nlm.nih.gov/articles/PMC9787628/) — Similar high-dimensional biomedical feature-selection paper supporting stability as a reproducibility criterion.
- **Defensibility:** weak but acceptable as sensitivity
- **Assessment:** No direct source supports exactly 10 EEG channels. The defensible rationale is to avoid ultra-sparse, unstable, anatomically implausible solutions.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** A minimum channel-count constraint was imposed to avoid unstable ultra-sparse channel solutions.
- **Suggested Limitations wording:** The 10-channel floor is a reproducibility and plausibility constraint, not a literature-derived optimum.

#### 13. Elbow channel selection

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **On the Stability of Feature Selection Algorithms** (2018; https://jmlr.org/papers/v18/17-514.html) — General feature-selection stability paper defining stability as robustness of selected features to sampling/stochastic variation. **Feature selection documentation** (current docs; https://scikit-learn.org/stable/modules/feature_selection.html) — Official feature-selection documentation supporting fitting selectors as part of the ML pipeline, with caveats for supervised selection.
- **Defensibility:** yes with wording caution
- **Assessment:** Elbow/knee selection is a general model-complexity heuristic; direct EEG-PD support for channel elbow selection was not found.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** An elbow-based channel-count candidate was included to identify a parsimonious point on the cumulative-importance curve.
- **Suggested Limitations wording:** Elbow selection is sensitive to ranking noise and should be interpreted alongside resampling stability.

#### 14. Channel stability review

- **Evidence level:** similar small-sample high-dimensional ML
- **Specific sources:** **On the Stability of Feature Selection Algorithms** (2018; https://jmlr.org/papers/v18/17-514.html) — General feature-selection stability paper defining stability as robustness of selected features to sampling/stochastic variation. **Utilizing stability criteria in choosing feature selection methods yields reproducible results in microbiome data** (2021; https://pmc.ncbi.nlm.nih.gov/articles/PMC9787628/) — Similar high-dimensional biomedical feature-selection paper supporting stability as a reproducibility criterion.
- **Defensibility:** yes
- **Assessment:** Feature-selection stability has direct support in high-dimensional ML literature and is especially relevant with small EEG-PD samples.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** Selected channels were reviewed for resampling stability before final freezing.
- **Suggested Limitations wording:** Stability review reduces reliance on fold-specific artifacts but does not establish neurobiological validity.

#### 15. Extreme low-channel guard

- **Evidence level:** similar small-sample high-dimensional ML
- **Specific sources:** **On the Stability of Feature Selection Algorithms** (2018; https://jmlr.org/papers/v18/17-514.html) — General feature-selection stability paper defining stability as robustness of selected features to sampling/stochastic variation. **Utilizing stability criteria in choosing feature selection methods yields reproducible results in microbiome data** (2021; https://pmc.ncbi.nlm.nih.gov/articles/PMC9787628/) — Similar high-dimensional biomedical feature-selection paper supporting stability as a reproducibility criterion.
- **Defensibility:** yes with wording caution
- **Assessment:** Sparse solutions can be attractive, but small-sample feature rankings are unstable; extreme low-channel solutions should be sensitivity unless stable.
- **Recommended pipeline action:** move to sensitivity
- **Suggested Methods wording:** Ultra-sparse channel solutions were retained only as sensitivity analyses unless they met pre-specified stability and plausibility checks.
- **Suggested Limitations wording:** Sparse channel sets may reflect sampling artifacts in small datasets.

### D. Band Selection

#### 16. All-band baseline

- **Evidence level:** EEG-PD
- **Specific sources:** **Machine Learning-Based Detection of Parkinson’s Disease From Resting-State EEG: A Multi-Center Study** (2023; DOI: 10.1109/EMBC40787.2023.10340700; PubMed: https://pubmed.ncbi.nlm.nih.gov/38083565/; arXiv: https://arxiv.org/abs/2303.01389) — Direct EEG-PD multicenter ML study using clinically validated frequency-band PSD features, feature selection, harmonization, logistic regression, and balanced accuracy by center. **Parkinson’s Disease Detection from Resting-State EEG Signals Using Common Spatial Pattern, Entropy, and Machine Learning Techniques** (2022; DOI: 10.3390/diagnostics12051033; https://www.mdpi.com/2075-4418/12/5/1033) — Direct EEG-PD ML study using frequency sub-bands and classical ML classifiers including RF, discriminant analysis, SVM, and KNN. **EEG Feature Extraction for Neurodegenerative Disease Diagnosis: A Review** (2025; DOI: 10.61499/dhr.2025.3.e5; https://www.e-dhr.org/DOIx.php?id=10.61499%2Fdhr.2025.3.e5) — Broader neurodegenerative EEG review noting CSP/Hjorth use in PD and no universally superior feature/model.
- **Defensibility:** yes
- **Assessment:** All-band/no-selection is a defensible baseline because EEG-PD literature studies multiple canonical bands and no universal selected subset exists.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** All frequency-band features were retained as a no-selection baseline.
- **Suggested Limitations wording:** All-band features may include redundant or noisy predictors and may not be the most parsimonious representation.

#### 17. Band elbow min 3

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Machine Learning-Based Detection of Parkinson’s Disease From Resting-State EEG: A Multi-Center Study** (2023; DOI: 10.1109/EMBC40787.2023.10340700; PubMed: https://pubmed.ncbi.nlm.nih.gov/38083565/; arXiv: https://arxiv.org/abs/2303.01389) — Direct EEG-PD multicenter ML study using clinically validated frequency-band PSD features, feature selection, harmonization, logistic regression, and balanced accuracy by center. **On the Stability of Feature Selection Algorithms** (2018; https://jmlr.org/papers/v18/17-514.html) — General feature-selection stability paper defining stability as robustness of selected features to sampling/stochastic variation.
- **Defensibility:** weak but acceptable as sensitivity
- **Assessment:** No direct evidence supports an elbow minimum of exactly 3 bands. The rationale is heuristic parsimony plus avoidance of single-band artifacts.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Elbow-based band selection with a minimum of three bands was evaluated as a pre-specified parsimonious candidate.
- **Suggested Limitations wording:** The minimum three-band rule is heuristic and should not be described as a disease-specific standard.

#### 18. Top 3 / top 4 bands

- **Evidence level:** no good support found
- **Specific sources:** **Machine Learning-Based Detection of Parkinson’s Disease From Resting-State EEG: A Multi-Center Study** (2023; DOI: 10.1109/EMBC40787.2023.10340700; PubMed: https://pubmed.ncbi.nlm.nih.gov/38083565/; arXiv: https://arxiv.org/abs/2303.01389) — Direct EEG-PD multicenter ML study using clinically validated frequency-band PSD features, feature selection, harmonization, logistic regression, and balanced accuracy by center. **Parkinson’s Disease Detection from Resting-State EEG Signals Using Common Spatial Pattern, Entropy, and Machine Learning Techniques** (2022; DOI: 10.3390/diagnostics12051033; https://www.mdpi.com/2075-4418/12/5/1033) — Direct EEG-PD ML study using frequency sub-bands and classical ML classifiers including RF, discriminant analysis, SVM, and KNN.
- **Defensibility:** weak but acceptable as sensitivity
- **Assessment:** No direct support was found for exact top-3 or top-4 band counts in EEG-PD Hjorth classification.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Top-3 and top-4 band subsets were evaluated as pre-specified bounded candidates.
- **Suggested Limitations wording:** Exact top-k band counts were engineering candidates, not literature-derived EEG-PD optima.

#### 19. Exact top-k support

- **Evidence level:** no good support found
- **Specific sources:** **Machine Learning-Based Detection of Parkinson’s Disease From Resting-State EEG: A Multi-Center Study** (2023; DOI: 10.1109/EMBC40787.2023.10340700; PubMed: https://pubmed.ncbi.nlm.nih.gov/38083565/; arXiv: https://arxiv.org/abs/2303.01389) — Direct EEG-PD multicenter ML study using clinically validated frequency-band PSD features, feature selection, harmonization, logistic regression, and balanced accuracy by center. **Parkinson’s Disease Detection from Resting-State EEG Signals Using Common Spatial Pattern, Entropy, and Machine Learning Techniques** (2022; DOI: 10.3390/diagnostics12051033; https://www.mdpi.com/2075-4418/12/5/1033) — Direct EEG-PD ML study using frequency sub-bands and classical ML classifiers including RF, discriminant analysis, SVM, and KNN. **On the Stability of Feature Selection Algorithms** (2018; https://jmlr.org/papers/v18/17-514.html) — General feature-selection stability paper defining stability as robustness of selected features to sampling/stochastic variation.
- **Defensibility:** weak but acceptable as sensitivity
- **Assessment:** The audit found no good support for a universal top-k band count; keep only as bounded/sensitivity.
- **Recommended pipeline action:** move to sensitivity
- **Suggested Methods wording:** Fixed top-k band selection was included only as a pre-specified sensitivity candidate.
- **Suggested Limitations wording:** No direct standard supports universal top-3 or top-4 EEG-PD band selection.

#### 20. Canonical bands vs 2-Hz bins

- **Evidence level:** EEG-PD
- **Specific sources:** **Machine Learning-Based Detection of Parkinson’s Disease From Resting-State EEG: A Multi-Center Study** (2023; DOI: 10.1109/EMBC40787.2023.10340700; PubMed: https://pubmed.ncbi.nlm.nih.gov/38083565/; arXiv: https://arxiv.org/abs/2303.01389) — Direct EEG-PD multicenter ML study using clinically validated frequency-band PSD features, feature selection, harmonization, logistic regression, and balanced accuracy by center. **Parkinson’s Disease Detection from Resting-State EEG Signals Using Common Spatial Pattern, Entropy, and Machine Learning Techniques** (2022; DOI: 10.3390/diagnostics12051033; https://www.mdpi.com/2075-4418/12/5/1033) — Direct EEG-PD ML study using frequency sub-bands and classical ML classifiers including RF, discriminant analysis, SVM, and KNN. **Electroencephalography Signal Processing: A Comprehensive Review** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10385593/) — Broader EEG signal-processing review supporting preprocessing, filtering, spectral analysis, and feature-engineering framing.
- **Defensibility:** yes with wording caution
- **Assessment:** Canonical bands have stronger EEG-PD comparability support; 2-Hz bins have DSP/feature-engineering support.
- **Recommended pipeline action:** keep primary for canonical; bounded for 2-Hz
- **Suggested Methods wording:** Canonical EEG band summaries were retained for interpretability and comparability, while 2-Hz bins were evaluated as a higher-resolution pre-specified representation.
- **Suggested Limitations wording:** Fine bins increase dimensionality and feature-selection burden and may be less interpretable than canonical bands.

### E. Metrics / Model Selection

#### 21. Balanced accuracy primary

- **Evidence level:** medical ML
- **Specific sources:** **Machine Learning-Based Detection of Parkinson’s Disease From Resting-State EEG: A Multi-Center Study** (2023; DOI: 10.1109/EMBC40787.2023.10340700; PubMed: https://pubmed.ncbi.nlm.nih.gov/38083565/; arXiv: https://arxiv.org/abs/2303.01389) — Direct EEG-PD multicenter ML study using clinically validated frequency-band PSD features, feature selection, harmonization, logistic regression, and balanced accuracy by center. **balanced_accuracy_score** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.metrics.balanced_accuracy_score.html) — Defines balanced accuracy as average recall across classes, supporting use for imbalanced PD/HC classification. **TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods** (2024; DOI: 10.1136/bmj-2023-078378; https://www.bmj.com/content/385/bmj-2023-078378) — Medical ML reporting guideline supporting transparent reporting of data sources, predictors, modelling, validation, and performance metrics.
- **Defensibility:** yes
- **Assessment:** Balanced accuracy is directly aligned with equal class-recall weighting and appears in multicenter EEG-PD reporting.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** Balanced accuracy was used as the primary selection metric to weight PD and HC recall equally.
- **Suggested Limitations wording:** Balanced accuracy does not encode unequal clinical costs of false negatives and false positives.

#### 22. Sensitivity/specificity secondary

- **Evidence level:** medical ML
- **Specific sources:** **Parkinson’s Disease Detection from Resting-State EEG Signals Using Common Spatial Pattern, Entropy, and Machine Learning Techniques** (2022; DOI: 10.3390/diagnostics12051033; https://www.mdpi.com/2075-4418/12/5/1033) — Direct EEG-PD ML study using frequency sub-bands and classical ML classifiers including RF, discriminant analysis, SVM, and KNN. **balanced_accuracy_score** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.metrics.balanced_accuracy_score.html) — Defines balanced accuracy as average recall across classes, supporting use for imbalanced PD/HC classification. **TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods** (2024; DOI: 10.1136/bmj-2023-078378; https://www.bmj.com/content/385/bmj-2023-078378) — Medical ML reporting guideline supporting transparent reporting of data sources, predictors, modelling, validation, and performance metrics.
- **Defensibility:** yes
- **Assessment:** Diagnostic model reporting should include class-specific sensitivity/specificity; EEG-PD studies report sensitivity/specificity.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** PD sensitivity and HC specificity/recall were reported as required secondary diagnostic metrics.
- **Suggested Limitations wording:** Secondary metrics were not tuned on the held-out test set.

#### 23. F1 secondary

- **Evidence level:** medical ML
- **Specific sources:** **balanced_accuracy_score** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.metrics.balanced_accuracy_score.html) — Defines balanced accuracy as average recall across classes, supporting use for imbalanced PD/HC classification. **TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods** (2024; DOI: 10.1136/bmj-2023-078378; https://www.bmj.com/content/385/bmj-2023-078378) — Medical ML reporting guideline supporting transparent reporting of data sources, predictors, modelling, validation, and performance metrics.
- **Defensibility:** yes with wording caution
- **Assessment:** F1 is common for imbalanced classification but is threshold/prevalence sensitive and not a substitute for sensitivity/specificity.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** F1 score was reported as a secondary threshold-dependent summary of precision and recall.
- **Suggested Limitations wording:** F1 is prevalence- and threshold-sensitive and should be interpreted alongside class-specific recall.

#### 24. CV variance stability

- **Evidence level:** medical ML
- **Specific sources:** **A Guide to Cross-Validation for Artificial Intelligence in Medical Imaging** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10388213/) — Medical AI CV guidance supporting nested/inner validation, leakage avoidance, and cautious interpretation of small-sample validation. **On the Stability of Feature Selection Algorithms** (2018; https://jmlr.org/papers/v18/17-514.html) — General feature-selection stability paper defining stability as robustness of selected features to sampling/stochastic variation.
- **Defensibility:** yes with wording caution
- **Assessment:** CV variability is informative in small samples, but estimates are noisy. Use as stability descriptor, not sole selection criterion.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Cross-validation variance/standard deviation was reported as a stability descriptor and secondary selection consideration.
- **Suggested Limitations wording:** CV variance estimates can themselves be unstable in small datasets.

#### 25. Gate filtering

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Common pitfalls and recommended practices: data leakage** (current docs; https://scikit-learn.org/stable/common_pitfalls.html) — Official ML documentation stating preprocessing must be fitted on training data only and test data must not be included in fit/fit_transform. **A Guide to Cross-Validation for Artificial Intelligence in Medical Imaging** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10388213/) — Medical AI CV guidance supporting nested/inner validation, leakage avoidance, and cautious interpretation of small-sample validation.
- **Defensibility:** yes with wording caution
- **Assessment:** Gate checks are defensible diagnostics for underfit/overfit if frozen a priori; exact thresholds are not standards.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Pre-specified gates excluded candidates with severe underfitting, excessive train-validation gap, or failure to meet minimum validation performance.
- **Suggested Limitations wording:** Gate thresholds are heuristic and may exclude models that would generalize under different sampling.

#### 26. Additive vs multiplicative score

- **Evidence level:** no good support found
- **Specific sources:** **balanced_accuracy_score** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.metrics.balanced_accuracy_score.html) — Defines balanced accuracy as average recall across classes, supporting use for imbalanced PD/HC classification. **A Guide to Cross-Validation for Artificial Intelligence in Medical Imaging** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10388213/) — Medical AI CV guidance supporting nested/inner validation, leakage avoidance, and cautious interpretation of small-sample validation.
- **Defensibility:** revise before formal run
- **Assessment:** No good source supports additive or multiplicative composite scoring as a standard for this setting. Multiplicative scores add arbitrary scaling effects.
- **Recommended pipeline action:** move to sensitivity
- **Suggested Methods wording:** Primary ranking used balanced accuracy subject to pre-specified gates and near-tie parsimony; exploratory composite scores, if used, were sensitivity analyses only.
- **Suggested Limitations wording:** Composite scores depend on arbitrary scaling and weighting and can alter conclusions.

#### 27. Near-tie simplicity

- **Evidence level:** medical ML
- **Specific sources:** **TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods** (2024; DOI: 10.1136/bmj-2023-078378; https://www.bmj.com/content/385/bmj-2023-078378) — Medical ML reporting guideline supporting transparent reporting of data sources, predictors, modelling, validation, and performance metrics. **A Guide to Cross-Validation for Artificial Intelligence in Medical Imaging** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10388213/) — Medical AI CV guidance supporting nested/inner validation, leakage avoidance, and cautious interpretation of small-sample validation.
- **Defensibility:** yes with wording caution
- **Assessment:** Parsimony is consistent with clinical prediction reporting and small-sample robustness, but near-tie margins must be pre-specified.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** When candidates were within a pre-specified near-tie margin, the simpler model or smaller feature set was preferred.
- **Suggested Limitations wording:** Near-tie margins are heuristic and should be fixed before formal model selection.

### F. Hyperparameter Optimization

#### 28. Random/grid/Bayesian

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Random Search for Hyper-Parameter Optimization** (2012; https://www.jmlr.org/papers/v13/bergstra12a.html) — HPO paper showing random search can be more efficient than grid search when only some hyperparameters matter. **Tuning the hyper-parameters of an estimator** (current docs; https://scikit-learn.org/stable/modules/grid_search.html) — Official documentation for grid/randomized search; randomized search allows fixed budget independent of parameter count.
- **Defensibility:** yes
- **Assessment:** Random search has strong HPO support for modest budgets; grid is often inefficient; Bayesian optimization is possible but adds complexity.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** Hyperparameters were sampled using randomized search over pre-specified bounded spaces rather than exhaustive grids.
- **Suggested Limitations wording:** Random search does not guarantee optimality and may miss narrow optima under limited budgets.

#### 29. n=25 pilot

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Random Search for Hyper-Parameter Optimization** (2012; https://www.jmlr.org/papers/v13/bergstra12a.html) — HPO paper showing random search can be more efficient than grid search when only some hyperparameters matter. **Tuning the hyper-parameters of an estimator** (current docs; https://scikit-learn.org/stable/modules/grid_search.html) — Official documentation for grid/randomized search; randomized search allows fixed budget independent of parameter count.
- **Defensibility:** weak but acceptable as sensitivity
- **Assessment:** n=25 is a budget heuristic; HPO literature supports budgeted random search but not this exact number.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** A 25-candidate search was used only for pilot feasibility checks.
- **Suggested Limitations wording:** The 25-candidate budget was not intended to define freeze-ready selection.

#### 30. n=60 formal

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Random Search for Hyper-Parameter Optimization** (2012; https://www.jmlr.org/papers/v13/bergstra12a.html) — HPO paper showing random search can be more efficient than grid search when only some hyperparameters matter. **Tuning the hyper-parameters of an estimator** (current docs; https://scikit-learn.org/stable/modules/grid_search.html) — Official documentation for grid/randomized search; randomized search allows fixed budget independent of parameter count.
- **Defensibility:** weak but acceptable as sensitivity
- **Assessment:** n=60 is more defensible than n=25 as a compute-constrained budget, but no source establishes it as freeze-ready.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Formal runs used a larger pre-specified candidate budget when computationally feasible.
- **Suggested Limitations wording:** The selected candidate budget reflects compute constraints rather than a universal HPO standard.

#### 31. n=50 sensitivity

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Random Search for Hyper-Parameter Optimization** (2012; https://www.jmlr.org/papers/v13/bergstra12a.html) — HPO paper showing random search can be more efficient than grid search when only some hyperparameters matter. **Tuning the hyper-parameters of an estimator** (current docs; https://scikit-learn.org/stable/modules/grid_search.html) — Official documentation for grid/randomized search; randomized search allows fixed budget independent of parameter count.
- **Defensibility:** weak but acceptable as sensitivity
- **Assessment:** n=50 has no direct standard support; use only as reduced-budget sensitivity if compute constrained.
- **Recommended pipeline action:** move to sensitivity
- **Suggested Methods wording:** A reduced 50-candidate search was reported as a compute-constrained sensitivity analysis.
- **Suggested Limitations wording:** Reduced HPO budgets may increase selection variance.

#### 32. Boundary concentration

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Tuning the hyper-parameters of an estimator** (current docs; https://scikit-learn.org/stable/modules/grid_search.html) — Official documentation for grid/randomized search; randomized search allows fixed budget independent of parameter count. **Parameters Tuning** (current docs; https://lightgbm.readthedocs.io/en/latest/Parameters-Tuning.html) — Official tuning guidance: num_leaves controls complexity; unconstrained depth can overfit; num_leaves should be compatible with max_depth. **XGBoost Documentation** (current docs; https://xgboost.readthedocs.io/) — Official XGBoost documentation describing gradient-boosted tree framework and parameters. **Parameter tuning** (current docs; https://catboost.ai/docs/en/concepts/parameter-tuning) — Official CatBoost tuning guide listing tree depth, learning rate, L2 regularization, random strength, and subsampling/bagging concepts.
- **Defensibility:** yes
- **Assessment:** Boundary concentration is a reasonable HPO diagnostic: if winners lie at bounds, the search space may be inadequate.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** Search-space adequacy was assessed by inspecting whether selected candidates concentrated at pre-specified boundaries.
- **Suggested Limitations wording:** Boundary concentration suggests but does not prove that the search space is too narrow.

#### 33. Candidate pass/fail

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods** (2024; DOI: 10.1136/bmj-2023-078378; https://www.bmj.com/content/385/bmj-2023-078378) — Medical ML reporting guideline supporting transparent reporting of data sources, predictors, modelling, validation, and performance metrics. **A Guide to Cross-Validation for Artificial Intelligence in Medical Imaging** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10388213/) — Medical AI CV guidance supporting nested/inner validation, leakage avoidance, and cautious interpretation of small-sample validation.
- **Defensibility:** yes with wording caution
- **Assessment:** Pass/fail diagnostics are acceptable if pre-specified and not tuned post hoc.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Candidates were screened using pre-specified feasibility and validity checks before final freezing.
- **Suggested Limitations wording:** Pass/fail rules depend on arbitrary thresholds and should not be modified after viewing results.

#### 34. Seed stability

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **A Guide to Cross-Validation for Artificial Intelligence in Medical Imaging** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10388213/) — Medical AI CV guidance supporting nested/inner validation, leakage avoidance, and cautious interpretation of small-sample validation. **On the Stability of Feature Selection Algorithms** (2018; https://jmlr.org/papers/v18/17-514.html) — General feature-selection stability paper defining stability as robustness of selected features to sampling/stochastic variation.
- **Defensibility:** yes
- **Assessment:** Stochastic algorithms and small CV splits justify seed stability checks.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** Stochastic components were evaluated across seeds to assess selection robustness.
- **Suggested Limitations wording:** Seed stability does not replace external validation.

#### 35. Nested/inner-CV only

- **Evidence level:** medical ML
- **Specific sources:** **Common pitfalls and recommended practices: data leakage** (current docs; https://scikit-learn.org/stable/common_pitfalls.html) — Official ML documentation stating preprocessing must be fitted on training data only and test data must not be included in fit/fit_transform. **TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods** (2024; DOI: 10.1136/bmj-2023-078378; https://www.bmj.com/content/385/bmj-2023-078378) — Medical ML reporting guideline supporting transparent reporting of data sources, predictors, modelling, validation, and performance metrics. **A Guide to Cross-Validation for Artificial Intelligence in Medical Imaging** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10388213/) — Medical AI CV guidance supporting nested/inner validation, leakage avoidance, and cautious interpretation of small-sample validation.
- **Defensibility:** yes
- **Assessment:** Strong support from medical ML guidance and leakage docs: all selection must occur before held-out test evaluation.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** All model, feature, threshold, hyperparameter, and ensemble choices were made using training data only through inner CV; the held-out site was used once for final evaluation.
- **Suggested Limitations wording:** Inner-CV selection estimates may remain noisy in small samples.

### G. Model Pool

#### 36. Model-wise selection

- **Evidence level:** medical ML
- **Specific sources:** **Common pitfalls and recommended practices: data leakage** (current docs; https://scikit-learn.org/stable/common_pitfalls.html) — Official ML documentation stating preprocessing must be fitted on training data only and test data must not be included in fit/fit_transform. **TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods** (2024; DOI: 10.1136/bmj-2023-078378; https://www.bmj.com/content/385/bmj-2023-078378) — Medical ML reporting guideline supporting transparent reporting of data sources, predictors, modelling, validation, and performance metrics. **A Guide to Cross-Validation for Artificial Intelligence in Medical Imaging** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10388213/) — Medical AI CV guidance supporting nested/inner validation, leakage avoidance, and cautious interpretation of small-sample validation.
- **Defensibility:** yes
- **Assessment:** Model-specific pipelines reduce conflation of algorithms, preprocessing, and hyperparameters, provided all choices are contained within CV.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** Each classifier was treated as a distinct model-wise pipeline with its own feature-selection and hyperparameter space.
- **Suggested Limitations wording:** Comparing many model-wise pipelines increases selection multiplicity and requires strict CV containment.

#### 37. Classical models

- **Evidence level:** EEG-PD
- **Specific sources:** **Machine Learning-Based Detection of Parkinson’s Disease From Resting-State EEG: A Multi-Center Study** (2023; DOI: 10.1109/EMBC40787.2023.10340700; PubMed: https://pubmed.ncbi.nlm.nih.gov/38083565/; arXiv: https://arxiv.org/abs/2303.01389) — Direct EEG-PD multicenter ML study using clinically validated frequency-band PSD features, feature selection, harmonization, logistic regression, and balanced accuracy by center. **Parkinson’s Disease Detection from Resting-State EEG Signals Using Common Spatial Pattern, Entropy, and Machine Learning Techniques** (2022; DOI: 10.3390/diagnostics12051033; https://www.mdpi.com/2075-4418/12/5/1033) — Direct EEG-PD ML study using frequency sub-bands and classical ML classifiers including RF, discriminant analysis, SVM, and KNN. **A Well-Conditioned Estimator for Large-Dimensional Covariance Matrices** (2004; Journal of Multivariate Analysis 88:365–411; https://perso.ens-lyon.fr/patrick.flandrin/LedoitWolf_JMA2004.pdf) — High-dimensional covariance shrinkage source supporting shrinkage LDA where features are many relative to subjects. **LinearDiscriminantAnalysis documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.discriminant_analysis.LinearDiscriminantAnalysis.html) — Official LDA documentation supporting shrinkage='auto' or numeric shrinkage with suitable solvers. **GaussianNB documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.GaussianNB.html) — Official GaussianNB documentation defining var_smoothing. **SVC documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.svm.SVC.html) — Official SVM parameter documentation including C, kernel, gamma, and class_weight. **LogisticRegression documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) — Official logistic regression parameter documentation including C, penalty, and class_weight. **KNeighborsClassifier documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.KNeighborsClassifier.html) — Official KNN parameter documentation including n_neighbors, weights, and distance metrics.
- **Defensibility:** yes
- **Assessment:** EEG-PD literature uses classical ML classifiers; shrinkage LDA and regularized linear models are sensible for high-dimensional features.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** Classical classifiers were included as interpretable EEG-ML baselines.
- **Suggested Limitations wording:** Some classical models rely on assumptions that may not hold for correlated Hjorth features.

#### 38. RF/ExtraTrees

- **Evidence level:** EEG-PD
- **Specific sources:** **Parkinson’s Disease Detection from Resting-State EEG Signals Using Common Spatial Pattern, Entropy, and Machine Learning Techniques** (2022; DOI: 10.3390/diagnostics12051033; https://www.mdpi.com/2075-4418/12/5/1033) — Direct EEG-PD ML study using frequency sub-bands and classical ML classifiers including RF, discriminant analysis, SVM, and KNN. **Extremely Randomized Trees** (2006; DOI: 10.1007/s10994-006-6226-1) — Original ExtraTrees paper; supports treating ExtraTrees as randomized tree ensemble, not boosting. **RandomForestClassifier documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html) — Official RF parameter documentation including n_estimators, max_depth, min_samples_leaf, min_samples_split, max_features, and class_weight. **ExtraTreesClassifier documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.ExtraTreesClassifier.html) — Official ExtraTrees parameter documentation supporting RF-like search-space categories.
- **Defensibility:** yes with wording caution
- **Assessment:** RF is used in EEG-PD studies; ExtraTrees is RF-like but less directly EEG-PD-specific.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Randomized tree ensembles were included to model nonlinear feature interactions.
- **Suggested Limitations wording:** Tree importance rankings can be unstable in small, correlated feature spaces.

#### 39. Gradient boosting

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Parameters Tuning** (current docs; https://lightgbm.readthedocs.io/en/latest/Parameters-Tuning.html) — Official tuning guidance: num_leaves controls complexity; unconstrained depth can overfit; num_leaves should be compatible with max_depth. **XGBoost Documentation** (current docs; https://xgboost.readthedocs.io/) — Official XGBoost documentation describing gradient-boosted tree framework and parameters. **Parameter tuning** (current docs; https://catboost.ai/docs/en/concepts/parameter-tuning) — Official CatBoost tuning guide listing tree depth, learning rate, L2 regularization, random strength, and subsampling/bagging concepts.
- **Defensibility:** yes with wording caution
- **Assessment:** Boosting has strong tabular ML support but less direct EEG-PD support; use conservative bounded spaces.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Gradient-boosted tree models were included as bounded tabular-ML candidates with conservative depth and regularization ranges.
- **Suggested Limitations wording:** Boosting models can overfit small biomedical datasets and should be constrained and validated carefully.

#### 40. ExtraTrees category

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Extremely Randomized Trees** (2006; DOI: 10.1007/s10994-006-6226-1) — Original ExtraTrees paper; supports treating ExtraTrees as randomized tree ensemble, not boosting. **ExtraTreesClassifier documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.ExtraTreesClassifier.html) — Official ExtraTrees parameter documentation supporting RF-like search-space categories.
- **Defensibility:** yes
- **Assessment:** ExtraTrees is explicitly an extremely randomized tree ensemble, not a boosting method.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** ExtraTrees was grouped with randomized tree ensembles rather than gradient boosting.
- **Suggested Limitations wording:** ExtraTrees remains subject to tree-ensemble instability in small correlated feature spaces.

#### 41. KNN/GNB feature selection

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **GaussianNB documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.GaussianNB.html) — Official GaussianNB documentation defining var_smoothing. **KNeighborsClassifier documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.KNeighborsClassifier.html) — Official KNN parameter documentation including n_neighbors, weights, and distance metrics. **Feature selection documentation** (current docs; https://scikit-learn.org/stable/modules/feature_selection.html) — Official feature-selection documentation supporting fitting selectors as part of the ML pipeline, with caveats for supervised selection.
- **Defensibility:** revise before formal run
- **Assessment:** KNN and GaussianNB do not provide native impurity/boosting feature importance. Use all features or feature sets selected externally within CV.
- **Recommended pipeline action:** revise before formal run
- **Suggested Methods wording:** For models without native feature importance, feature selection was either omitted or performed using model-agnostic feature sets selected entirely within inner CV.
- **Suggested Limitations wording:** Model-agnostic feature selection may not be optimal for distance-based or probabilistic classifiers.

### H. Ensemble

#### 42. Best vs ens3/ens5

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods** (2024; DOI: 10.1136/bmj-2023-078378; https://www.bmj.com/content/385/bmj-2023-078378) — Medical ML reporting guideline supporting transparent reporting of data sources, predictors, modelling, validation, and performance metrics. **A Guide to Cross-Validation for Artificial Intelligence in Medical Imaging** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10388213/) — Medical AI CV guidance supporting nested/inner validation, leakage avoidance, and cautious interpretation of small-sample validation.
- **Defensibility:** weak but acceptable as sensitivity
- **Assessment:** No EEG-PD or general source supports exact ensemble sizes 3 and 5. Use only if pre-specified as sensitivity.
- **Recommended pipeline action:** move to sensitivity
- **Suggested Methods wording:** Pre-specified within-model ensembles of the top 3 and top 5 candidates were compared with the best single candidate in sensitivity analysis.
- **Suggested Limitations wording:** The exact ensemble sizes were heuristic and not literature-derived optima.

#### 43. Small/pruned ensemble

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods** (2024; DOI: 10.1136/bmj-2023-078378; https://www.bmj.com/content/385/bmj-2023-078378) — Medical ML reporting guideline supporting transparent reporting of data sources, predictors, modelling, validation, and performance metrics. **A Guide to Cross-Validation for Artificial Intelligence in Medical Imaging** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10388213/) — Medical AI CV guidance supporting nested/inner validation, leakage avoidance, and cautious interpretation of small-sample validation.
- **Defensibility:** yes with wording caution
- **Assessment:** Small/pruned ensembles are defensible by parsimony, but the near-tie margin must be frozen.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** If ensemble and single-candidate results were near-tied, the smaller or single-candidate solution was preferred.
- **Suggested Limitations wording:** Pruned ensembles trade variance reduction against interpretability and selection complexity.

#### 44. Cross-model ensemble secondary

- **Evidence level:** medical ML
- **Specific sources:** **Common pitfalls and recommended practices: data leakage** (current docs; https://scikit-learn.org/stable/common_pitfalls.html) — Official ML documentation stating preprocessing must be fitted on training data only and test data must not be included in fit/fit_transform. **TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods** (2024; DOI: 10.1136/bmj-2023-078378; https://www.bmj.com/content/385/bmj-2023-078378) — Medical ML reporting guideline supporting transparent reporting of data sources, predictors, modelling, validation, and performance metrics. **A Guide to Cross-Validation for Artificial Intelligence in Medical Imaging** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10388213/) — Medical AI CV guidance supporting nested/inner validation, leakage avoidance, and cautious interpretation of small-sample validation.
- **Defensibility:** yes with wording caution
- **Assessment:** Keeping cross-model ensembles secondary avoids post-hoc model shopping and protects the per-model primary claim.
- **Recommended pipeline action:** move to sensitivity
- **Suggested Methods wording:** Cross-model ensembles were evaluated only as secondary sensitivity analyses after per-model pipelines were frozen.
- **Suggested Limitations wording:** Cross-model ensembling increases post-selection flexibility and should not be used to rescue primary results.

#### 45. No forced family caps

- **Evidence level:** medical ML
- **Specific sources:** **TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods** (2024; DOI: 10.1136/bmj-2023-078378; https://www.bmj.com/content/385/bmj-2023-078378) — Medical ML reporting guideline supporting transparent reporting of data sources, predictors, modelling, validation, and performance metrics. **A Guide to Cross-Validation for Artificial Intelligence in Medical Imaging** (2023; https://pmc.ncbi.nlm.nih.gov/articles/PMC10388213/) — Medical AI CV guidance supporting nested/inner validation, leakage avoidance, and cautious interpretation of small-sample validation.
- **Defensibility:** yes with wording caution
- **Assessment:** Avoiding post-hoc caps/diversity constraints is aligned with pre-specification. If caps are wanted, freeze them before runs.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** No model-family caps or diversity constraints were introduced after inspecting validation or test results.
- **Suggested Limitations wording:** Absence of family caps may allow correlated candidates, increasing multiplicity.

### I. Parameter Search Space

#### 46. Log-uniform scale parameters

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Random Search for Hyper-Parameter Optimization** (2012; https://www.jmlr.org/papers/v13/bergstra12a.html) — HPO paper showing random search can be more efficient than grid search when only some hyperparameters matter. **Tuning the hyper-parameters of an estimator** (current docs; https://scikit-learn.org/stable/modules/grid_search.html) — Official documentation for grid/randomized search; randomized search allows fixed budget independent of parameter count. **Hyperparameter tuning by randomized-search** (current; https://inria.github.io/scikit-learn-mooc/python_scripts/parameter_tuning_randomized_search.html) — Educational scikit-learn source explicitly using log-uniform distributions when parameters have natural log scaling.
- **Defensibility:** yes
- **Assessment:** HPO literature and scikit-learn educational material directly support log-scale sampling for positive scale parameters spanning orders of magnitude.
- **Recommended pipeline action:** keep primary
- **Suggested Methods wording:** Positive scale hyperparameters were sampled on a logarithmic scale when plausible values spanned orders of magnitude.
- **Suggested Limitations wording:** Log-uniform priors encode a search preference and do not prove that the true optimum lies inside the chosen bounds.

#### 47. Moderate tree depths

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **RandomForestClassifier documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html) — Official RF parameter documentation including n_estimators, max_depth, min_samples_leaf, min_samples_split, max_features, and class_weight. **Parameters Tuning** (current docs; https://lightgbm.readthedocs.io/en/latest/Parameters-Tuning.html) — Official tuning guidance: num_leaves controls complexity; unconstrained depth can overfit; num_leaves should be compatible with max_depth. **XGBoost Documentation** (current docs; https://xgboost.readthedocs.io/) — Official XGBoost documentation describing gradient-boosted tree framework and parameters. **Parameter tuning** (current docs; https://catboost.ai/docs/en/concepts/parameter-tuning) — Official CatBoost tuning guide listing tree depth, learning rate, L2 regularization, random strength, and subsampling/bagging concepts.
- **Defensibility:** yes with wording caution
- **Assessment:** Docs identify depth/leaves as complexity controls; conservative depths are reasonable with small effective subject count.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Tree depth was constrained to shallow-to-moderate values to reduce model complexity under the small effective subject count.
- **Suggested Limitations wording:** Depth constraints may underfit nonlinear effects.

#### 48. Class weighting

- **Evidence level:** medical ML
- **Specific sources:** **balanced_accuracy_score** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.metrics.balanced_accuracy_score.html) — Defines balanced accuracy as average recall across classes, supporting use for imbalanced PD/HC classification. **RandomForestClassifier documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html) — Official RF parameter documentation including n_estimators, max_depth, min_samples_leaf, min_samples_split, max_features, and class_weight. **SVC documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.svm.SVC.html) — Official SVM parameter documentation including C, kernel, gamma, and class_weight. **LogisticRegression documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) — Official logistic regression parameter documentation including C, penalty, and class_weight.
- **Defensibility:** yes with wording caution
- **Assessment:** Class weights are documented for supported classifiers and are reasonable for imbalance, but affect the optimization target.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Class weighting was considered for classifiers supporting it, using only training-fold label distributions.
- **Suggested Limitations wording:** Class weighting can trade specificity against sensitivity and should be reported.

#### 49. RF/ExtraTrees ranges

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **RandomForestClassifier documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html) — Official RF parameter documentation including n_estimators, max_depth, min_samples_leaf, min_samples_split, max_features, and class_weight. **ExtraTreesClassifier documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.ExtraTreesClassifier.html) — Official ExtraTrees parameter documentation supporting RF-like search-space categories.
- **Defensibility:** yes with wording caution
- **Assessment:** Official RF/ExtraTrees docs support these parameters; exact ranges are heuristic and should be bounded candidates.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** RF/ExtraTrees varied the number of trees, depth, leaf size, split size, and feature subsampling over conservative pre-specified ranges.
- **Suggested Limitations wording:** These ranges are implementation-informed rather than EEG-PD-derived.

#### 50. LGBM ranges

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Parameters Tuning** (current docs; https://lightgbm.readthedocs.io/en/latest/Parameters-Tuning.html) — Official tuning guidance: num_leaves controls complexity; unconstrained depth can overfit; num_leaves should be compatible with max_depth. **Parameters** (current docs; https://lightgbm.readthedocs.io/en/latest/Parameters.html) — Official parameter definitions for learning_rate, max_depth, num_leaves, min_data_in_leaf/min_child_samples, bagging/subsampling, feature fraction, and regularization.
- **Defensibility:** yes with wording caution
- **Assessment:** LightGBM docs support tuning leaves/depth/min_child/sampling/regularization. Exact numeric ranges are documentation-informed heuristics.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** LightGBM depth, leaf count, sampling, learning-rate, and regularization parameters were bounded to avoid excessive complexity.
- **Suggested Limitations wording:** The ranges are not disease-specific and may underfit or overfit depending on the effective sample size.

#### 51. XGB ranges

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **XGBoost Documentation** (current docs; https://xgboost.readthedocs.io/) — Official XGBoost documentation describing gradient-boosted tree framework and parameters. **Introduction to Boosted Trees** (current docs; https://xgboost.readthedocs.io/en/stable/tutorials/model.html) — Official explanation of boosted trees and regularized gradient boosting.
- **Defensibility:** yes with wording caution
- **Assessment:** XGBoost docs support these parameter categories; exact values are conservative, not EEG-PD standards.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** XGBoost search spaces used conservative depth, learning-rate, child-weight, sampling, split-gain, and regularization ranges.
- **Suggested Limitations wording:** Bounds are literature- and documentation-informed but not disease-specific.

#### 52. CatBoost ranges

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Parameter tuning** (current docs; https://catboost.ai/docs/en/concepts/parameter-tuning) — Official CatBoost tuning guide listing tree depth, learning rate, L2 regularization, random strength, and subsampling/bagging concepts. **Training parameters** (current docs; https://catboost.ai/docs/en/references/training-parameters/) — Official CatBoost parameter reference.
- **Defensibility:** yes with wording caution
- **Assessment:** CatBoost docs support tuning these parameters; exact ranges are conservative and not EEG-PD-specific.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** CatBoost depth, learning-rate, L2 regularization, random-strength, and subsampling were searched over conservative bounded ranges.
- **Suggested Limitations wording:** CatBoost’s categorical-feature advantages are less central because inputs are continuous EEG-derived features.

#### 53. Logistic Regression ranges

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Hyperparameter tuning by randomized-search** (current; https://inria.github.io/scikit-learn-mooc/python_scripts/parameter_tuning_randomized_search.html) — Educational scikit-learn source explicitly using log-uniform distributions when parameters have natural log scaling. **LogisticRegression documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) — Official logistic regression parameter documentation including C, penalty, and class_weight.
- **Defensibility:** yes
- **Assessment:** Logistic regression docs and HPO sources support C, L2, class_weight, and log-scale search for C.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** Logistic regression used L2 regularization with C sampled logarithmically and optional class weighting.
- **Suggested Limitations wording:** Linear decision boundaries may underfit nonlinear EEG feature interactions.

#### 54. SVM ranges

- **Evidence level:** EEG
- **Specific sources:** **Parkinson’s Disease Detection from Resting-State EEG Signals Using Common Spatial Pattern, Entropy, and Machine Learning Techniques** (2022; DOI: 10.3390/diagnostics12051033; https://www.mdpi.com/2075-4418/12/5/1033) — Direct EEG-PD ML study using frequency sub-bands and classical ML classifiers including RF, discriminant analysis, SVM, and KNN. **Hyperparameter tuning by randomized-search** (current; https://inria.github.io/scikit-learn-mooc/python_scripts/parameter_tuning_randomized_search.html) — Educational scikit-learn source explicitly using log-uniform distributions when parameters have natural log scaling. **SVC documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.svm.SVC.html) — Official SVM parameter documentation including C, kernel, gamma, and class_weight.
- **Defensibility:** yes
- **Assessment:** SVM is a common EEG classifier; docs support C, kernel, gamma, and class_weight. Log-scale C/gamma is HPO-supported.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** SVM candidates included linear and RBF kernels, logarithmic C sampling, and pre-specified gamma/class-weight options.
- **Suggested Limitations wording:** RBF-SVM performance can be sensitive to scaling and gamma bounds.

#### 55. LDA shrinkage

- **Evidence level:** similar small-sample high-dimensional ML
- **Specific sources:** **A Well-Conditioned Estimator for Large-Dimensional Covariance Matrices** (2004; Journal of Multivariate Analysis 88:365–411; https://perso.ens-lyon.fr/patrick.flandrin/LedoitWolf_JMA2004.pdf) — High-dimensional covariance shrinkage source supporting shrinkage LDA where features are many relative to subjects. **LinearDiscriminantAnalysis documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.discriminant_analysis.LinearDiscriminantAnalysis.html) — Official LDA documentation supporting shrinkage='auto' or numeric shrinkage with suitable solvers.
- **Defensibility:** yes
- **Assessment:** Shrinkage covariance has strong high-dimensional support; LDA docs support auto/numeric shrinkage.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** LDA used shrinkage covariance estimation with either automatic Ledoit-Wolf shrinkage or a bounded fixed-shrinkage search.
- **Suggested Limitations wording:** Shrinkage improves covariance conditioning but does not remove all high-dimensional instability.

#### 56. GaussianNB smoothing

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **Hyperparameter tuning by randomized-search** (current; https://inria.github.io/scikit-learn-mooc/python_scripts/parameter_tuning_randomized_search.html) — Educational scikit-learn source explicitly using log-uniform distributions when parameters have natural log scaling. **GaussianNB documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.GaussianNB.html) — Official GaussianNB documentation defining var_smoothing.
- **Defensibility:** yes with wording caution
- **Assessment:** GaussianNB docs define var_smoothing; log-scale smoothing is reasonable because it spans orders of magnitude, but exact range is heuristic.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** GaussianNB variance smoothing was sampled on a logarithmic scale.
- **Suggested Limitations wording:** GaussianNB assumes conditional feature independence, unlikely for correlated EEG features.

#### 57. KNN ranges

- **Evidence level:** general ML-HPO-DSP
- **Specific sources:** **KNeighborsClassifier documentation** (current docs; https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.KNeighborsClassifier.html) — Official KNN parameter documentation including n_neighbors, weights, and distance metrics.
- **Defensibility:** yes with wording caution
- **Assessment:** KNN docs support these hyperparameters; exact k range is heuristic and should remain bounded.
- **Recommended pipeline action:** keep bounded candidate
- **Suggested Methods wording:** KNN used odd neighbor counts, distance-weighting options, and Manhattan/Euclidean metrics selected inside CV.
- **Suggested Limitations wording:** KNN is sensitive to scaling, feature redundancy, and high dimensionality.

## Recommended Changes To Current Plan

- **Split harmonization protocols before formal runs.** Primary analysis should use train-only scaling/harmonization. Any use of unlabeled held-out-site distributional information should be explicitly labeled as transductive research sensitivity, not deployment-ready validation.
- **Downgrade exact channel-selection thresholds.** Cumulative-importance 60%/80%, minimum 10 channels, and elbow channel count should be described as pre-specified bounded candidates. Do not call them standards.
- **Downgrade exact band-selection counts.** bandall is a defensible no-selection baseline. bandelbowmin3, bandk3, and bandk4 should be bounded/sensitivity candidates because exact top-k band counts lack direct support.
- **Use canonical bands as the comparability anchor.** Keep 2-Hz bins if desired, but state that canonical bands are more directly supported by EEG-PD literature.
- **Reclassify HPO budgets.** n=25 should be pilot/provisional only; n=60 can be formal compute-constrained budget; n=50 should be reduced-budget sensitivity. None should be called literature-derived.
- **Reclassify ens3/ens5.** Within-model ens3/ens5 should be sensitivity or bounded candidate only. The exact ensemble sizes are heuristic.
- **Revise KNN/GaussianNB feature selection.** Use all features or CV-fitted model-agnostic feature sets. Do not assign native feature-importance selection to models that do not provide it.
- **Remove composite score as primary selector.** Use balanced accuracy plus explicit gates and near-tie parsimony. Additive/multiplicative composite scores may be sensitivity analyses only.
- **Freeze all grids and gates before formal runs.** Search spaces, thresholds, budgets, near-tie margins, ensemble sizes, and feature-selection candidates should be frozen before formal CV and never adjusted using held-out-site test results.

## Suggested Methods Wording

### 1. Preprocessing

Continuous EEG recordings were preprocessed using a pre-specified 0.3–30 Hz band-pass filter for the primary analysis. This range was chosen to retain slow-to-beta EEG activity while attenuating slow drift and higher-frequency noise. A 0.3–40 Hz preprocessing variant was retained as a pre-specified sensitivity analysis. Scaling and harmonization parameters were fitted only within the training portion of each resampling split. Site membership was used only as a technical grouping variable, and disease labels were not used to estimate preprocessing parameters.

### 2. Feature extraction

Hjorth activity, mobility, and complexity were extracted from band-filtered EEG signals. The primary high-resolution representation used pre-specified 2-Hz frequency bins from 0 to 30 Hz. Canonical EEG band summaries were retained as an interpretability and comparability baseline because canonical frequency bands have more direct EEG-PD literature support than any exact fine-bin width.

### 3. Channel/band selection

Channel and band selection were treated as pre-specified feature-reduction candidates rather than disease-specific standards. Channel candidates included cumulative-importance thresholds, an elbow-based candidate, and a minimum-channel constraint designed to avoid unstable ultra-sparse solutions. Band candidates included all-band features, elbow-based selection with a minimum band count, and fixed top-k subsets. All feature-selection steps were fitted inside inner CV only, and selected channels/bands were reviewed for resampling stability before final freezing.

### 4. Model-wise training and hyperparameter search

Each classifier was treated as a separate model-wise pipeline with its own feature-selection and hyperparameter search space. Candidate classifiers included logistic regression, shrinkage LDA, GaussianNB, KNN, SVM, RF, ExtraTrees, LightGBM, XGBoost, and CatBoost. Hyperparameters were sampled from literature- and documentation-bounded spaces using randomized search. Positive scale parameters were sampled on a logarithmic scale when plausible values spanned orders of magnitude. Candidate budgets were pre-specified and interpreted as compute-constrained search budgets rather than guarantees of optimality.

### 5. Ensemble and final model selection

The primary analysis compared per-model pipelines. Within-model ensembles of the top 3 and top 5 candidates were evaluated only as pre-specified sensitivity candidates against the best single candidate. When performance was within a pre-specified near-tie margin, the smaller or simpler solution was preferred. Cross-model ensembles were evaluated only after per-model pipelines were frozen and were not used to define the primary result.

### 6. Validation and leakage prevention

All model, feature, threshold, hyperparameter, and ensemble decisions were made using training data only. Subject-level grouping was enforced so that segments from the same participant never appeared in both training and validation folds. Segment-level predictions were aggregated to subject-level predictions before metric calculation. The held-out site was not used for tuning, feature selection, threshold selection, debugging, or model selection. Balanced accuracy was the primary selection metric, with PD sensitivity, HC specificity/recall, F1 score, and CV variance reported as secondary metrics.

## Suggested Limitations Wording

- Several design parameters in this pipeline are supported indirectly rather than by EEG-PD-specific consensus standards. In particular, the exact 2-Hz bin width, 60%/80% cumulative-importance thresholds, minimum 10-channel rule, elbow channel/band rules, top-3/top-4 band counts, HPO candidate budgets, and ens3/ens5 ensemble sizes were pre-specified engineering choices and should not be interpreted as established disease-specific optima.
- The small effective subject count increases the risk of unstable feature rankings, optimistic cross-validation estimates, and sensitivity to random seeds. Feature-selection stability was therefore reviewed, but stability does not establish neurobiological validity.
- Harmonization may reduce non-biological site effects but can also remove or distort disease-relevant variance, especially when disease prevalence differs by site. Any analysis using unlabeled held-out-site distributional information for harmonization should be labeled as a transductive research sensitivity analysis rather than a deployment-ready external-validation protocol.
- Bounded HPO reduces uncontrolled model shopping but does not guarantee that the globally optimal hyperparameters were evaluated. Candidate budgets were compute-constrained and should be interpreted as part of the experimental design rather than as literature-derived standards.
- F1 score and threshold-dependent secondary metrics can be affected by prevalence and decision-threshold choices. The held-out test set was not used for threshold tuning.
- Boosted tree models and high-capacity ensembles may overfit small biomedical datasets despite conservative search ranges; therefore, results should be interpreted alongside simpler models and stability diagnostics.

## References

- **R1. Kurbatskaya et al.. _Machine Learning-Based Detection of Parkinson’s Disease From Resting-State EEG: A Multi-Center Study_. 2023.** DOI: 10.1109/EMBC40787.2023.10340700; PubMed: https://pubmed.ncbi.nlm.nih.gov/38083565/; arXiv: https://arxiv.org/abs/2303.01389. Relevance: Direct EEG-PD multicenter ML study using clinically validated frequency-band PSD features, feature selection, harmonization, logistic regression, and balanced accuracy by center.
- **R2. Aljalal et al.. _Parkinson’s Disease Detection from Resting-State EEG Signals Using Common Spatial Pattern, Entropy, and Machine Learning Techniques_. 2022.** DOI: 10.3390/diagnostics12051033; https://www.mdpi.com/2075-4418/12/5/1033. Relevance: Direct EEG-PD ML study using frequency sub-bands and classical ML classifiers including RF, discriminant analysis, SVM, and KNN.
- **R3. Coelho et al.. _Parkinson’s disease effective biomarkers based on Hjorth features improved by machine learning_. 2023.** DOI: 10.1016/j.eswa.2022.118772. Relevance: Direct EEG-PD/Hjorth source supporting Hjorth-derived EEG features as PD biomarker candidates, but not providing universal parameter grids.
- **R4. Lee et al.. _EEG Feature Extraction for Neurodegenerative Disease Diagnosis: A Review_. 2025.** DOI: 10.61499/dhr.2025.3.e5; https://www.e-dhr.org/DOIx.php?id=10.61499%2Fdhr.2025.3.e5. Relevance: Broader neurodegenerative EEG review noting CSP/Hjorth use in PD and no universally superior feature/model.
- **R5. Chaddad et al.. _Electroencephalography Signal Processing: A Comprehensive Review_. 2023.** https://pmc.ncbi.nlm.nih.gov/articles/PMC10385593/. Relevance: Broader EEG signal-processing review supporting preprocessing, filtering, spectral analysis, and feature-engineering framing.
- **R6. MNE-Python. _Background information on filtering_. current docs.** https://mne.tools/stable/auto_tutorials/preprocessing/25_background_filtering.html. Relevance: Official EEG/MEG software guidance on filtering choices and their consequences; supports cautious description rather than universal filtering standards.
- **R7. Brookshire. _Data leakage in deep learning studies of translational EEG_. 2024.** https://pmc.ncbi.nlm.nih.gov/articles/PMC11099244/. Relevance: EEG-specific leakage paper showing segment-level splitting can leak subject information when multiple EEG segments come from the same subject.
- **R8. scikit-learn. _Common pitfalls and recommended practices: data leakage_. current docs.** https://scikit-learn.org/stable/common_pitfalls.html. Relevance: Official ML documentation stating preprocessing must be fitted on training data only and test data must not be included in fit/fit_transform.
- **R9. scikit-learn. _Cross-validation: evaluating estimator performance_. current docs.** https://scikit-learn.org/stable/modules/cross_validation.html. Relevance: Official documentation supporting grouped CV and estimator evaluation under resampling.
- **R10. scikit-learn. _balanced_accuracy_score_. current docs.** https://scikit-learn.org/stable/modules/generated/sklearn.metrics.balanced_accuracy_score.html. Relevance: Defines balanced accuracy as average recall across classes, supporting use for imbalanced PD/HC classification.
- **R11. Collins et al.. _TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods_. 2024.** DOI: 10.1136/bmj-2023-078378; https://www.bmj.com/content/385/bmj-2023-078378. Relevance: Medical ML reporting guideline supporting transparent reporting of data sources, predictors, modelling, validation, and performance metrics.
- **R12. Bradshaw et al.. _A Guide to Cross-Validation for Artificial Intelligence in Medical Imaging_. 2023.** https://pmc.ncbi.nlm.nih.gov/articles/PMC10388213/. Relevance: Medical AI CV guidance supporting nested/inner validation, leakage avoidance, and cautious interpretation of small-sample validation.
- **R13. Marzi et al.. _Efficacy of MRI data harmonization in the age of machine learning_. 2024.** https://www.nature.com/articles/s41597-023-02421-7. Relevance: Neuroimaging harmonization study explicitly noting harmonization parameters should be optimized on training data and applied to test data to avoid leakage.
- **R14. Nieto et al.. _Impact of Leakage on Data Harmonization in Machine Learning Pipelines in Class Imbalance Across Sites_. 2024/2025.** arXiv: https://arxiv.org/abs/2410.19643. Relevance: Biomedical harmonization leakage study showing ComBat-like harmonization can leak target information when class balance differs across sites.
- **R15. Nogueira, Sechidis, Brown. _On the Stability of Feature Selection Algorithms_. 2018.** https://jmlr.org/papers/v18/17-514.html. Relevance: General feature-selection stability paper defining stability as robustness of selected features to sampling/stochastic variation.
- **R16. Jiang et al.. _Utilizing stability criteria in choosing feature selection methods yields reproducible results in microbiome data_. 2021.** https://pmc.ncbi.nlm.nih.gov/articles/PMC9787628/. Relevance: Similar high-dimensional biomedical feature-selection paper supporting stability as a reproducibility criterion.
- **R17. Bergstra & Bengio. _Random Search for Hyper-Parameter Optimization_. 2012.** https://www.jmlr.org/papers/v13/bergstra12a.html. Relevance: HPO paper showing random search can be more efficient than grid search when only some hyperparameters matter.
- **R18. scikit-learn. _Tuning the hyper-parameters of an estimator_. current docs.** https://scikit-learn.org/stable/modules/grid_search.html. Relevance: Official documentation for grid/randomized search; randomized search allows fixed budget independent of parameter count.
- **R19. INRIA/scikit-learn MOOC. _Hyperparameter tuning by randomized-search_. current.** https://inria.github.io/scikit-learn-mooc/python_scripts/parameter_tuning_randomized_search.html. Relevance: Educational scikit-learn source explicitly using log-uniform distributions when parameters have natural log scaling.
- **R20. Ledoit & Wolf. _A Well-Conditioned Estimator for Large-Dimensional Covariance Matrices_. 2004.** Journal of Multivariate Analysis 88:365–411; https://perso.ens-lyon.fr/patrick.flandrin/LedoitWolf_JMA2004.pdf. Relevance: High-dimensional covariance shrinkage source supporting shrinkage LDA where features are many relative to subjects.
- **R21. Geurts, Ernst, Wehenkel. _Extremely Randomized Trees_. 2006.** DOI: 10.1007/s10994-006-6226-1. Relevance: Original ExtraTrees paper; supports treating ExtraTrees as randomized tree ensemble, not boosting.
- **R22. scikit-learn. _RandomForestClassifier documentation_. current docs.** https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html. Relevance: Official RF parameter documentation including n_estimators, max_depth, min_samples_leaf, min_samples_split, max_features, and class_weight.
- **R23. scikit-learn. _ExtraTreesClassifier documentation_. current docs.** https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.ExtraTreesClassifier.html. Relevance: Official ExtraTrees parameter documentation supporting RF-like search-space categories.
- **R24. LightGBM. _Parameters Tuning_. current docs.** https://lightgbm.readthedocs.io/en/latest/Parameters-Tuning.html. Relevance: Official tuning guidance: num_leaves controls complexity; unconstrained depth can overfit; num_leaves should be compatible with max_depth.
- **R25. LightGBM. _Parameters_. current docs.** https://lightgbm.readthedocs.io/en/latest/Parameters.html. Relevance: Official parameter definitions for learning_rate, max_depth, num_leaves, min_data_in_leaf/min_child_samples, bagging/subsampling, feature fraction, and regularization.
- **R26. XGBoost. _XGBoost Documentation_. current docs.** https://xgboost.readthedocs.io/. Relevance: Official XGBoost documentation describing gradient-boosted tree framework and parameters.
- **R27. XGBoost. _Introduction to Boosted Trees_. current docs.** https://xgboost.readthedocs.io/en/stable/tutorials/model.html. Relevance: Official explanation of boosted trees and regularized gradient boosting.
- **R28. CatBoost. _Parameter tuning_. current docs.** https://catboost.ai/docs/en/concepts/parameter-tuning. Relevance: Official CatBoost tuning guide listing tree depth, learning rate, L2 regularization, random strength, and subsampling/bagging concepts.
- **R29. CatBoost. _Training parameters_. current docs.** https://catboost.ai/docs/en/references/training-parameters/. Relevance: Official CatBoost parameter reference.
- **R30. scikit-learn. _LinearDiscriminantAnalysis documentation_. current docs.** https://scikit-learn.org/stable/modules/generated/sklearn.discriminant_analysis.LinearDiscriminantAnalysis.html. Relevance: Official LDA documentation supporting shrinkage='auto' or numeric shrinkage with suitable solvers.
- **R31. scikit-learn. _GaussianNB documentation_. current docs.** https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.GaussianNB.html. Relevance: Official GaussianNB documentation defining var_smoothing.
- **R32. scikit-learn. _SVC documentation_. current docs.** https://scikit-learn.org/stable/modules/generated/sklearn.svm.SVC.html. Relevance: Official SVM parameter documentation including C, kernel, gamma, and class_weight.
- **R33. scikit-learn. _LogisticRegression documentation_. current docs.** https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html. Relevance: Official logistic regression parameter documentation including C, penalty, and class_weight.
- **R34. scikit-learn. _KNeighborsClassifier documentation_. current docs.** https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.KNeighborsClassifier.html. Relevance: Official KNN parameter documentation including n_neighbors, weights, and distance metrics.
- **R35. scikit-learn. _Feature selection documentation_. current docs.** https://scikit-learn.org/stable/modules/feature_selection.html. Relevance: Official feature-selection documentation supporting fitting selectors as part of the ML pipeline, with caveats for supervised selection.