# EEG Hjorth Feature-Based Parkinson's Disease Classification: Results and Methods Summary

Date: 2026-06-25

## Figure list

EPS files are collected in `reports/final_report_eps/`.

**Fig. 1. Model-wise pipeline selection in the original paper-like split.**
The heatmap summarizes the subject-wise train-CV balanced accuracy of eligible
model-wise candidates. Each cell reports the selected window size and moving
length, channel-selection rule, and frequency-band selection rule. Blank cells
represent model families that were evaluated but did not satisfy the
pre-specified selection gates. This figure corresponds to the time-segment and
model-selection role of the original study's window-length heatmap, but the
present analysis reports model-wise frozen candidates rather than only the
maximum value among gradient boosting decision tree models.

**Fig. 2. Channel and frequency-band selection summary in the original
paper-like split.** The left panel shows the number of EEG channels retained
for each eligible model-wise candidate. The right panel summarizes how often
each 2-Hz frequency bin was selected across eligible candidates. The selected
frequency bins were determined inside subject-wise train-CV and were not
modified after held-out test evaluation.

**Fig. 3. Train-CV freeze table in the original paper-like split.** The table
summarizes all model/scaler candidates evaluated in the original split.
Eligible rows show the frozen model-wise pipeline and train-CV balanced
accuracy. Ineligible rows are retained to document model families that did not
pass the pre-specified validation, gap, and training-performance gates.

**Fig. 4. Within-model ensemble size-curve summary in the original paper-like
split.** The table reports the train-CV-only ensemble size analysis for
eligible model-wise candidate pools. The smallest-within-one-standard-error
rule selected `k=1` in all eligible pools; therefore, final testing used the
best single per-model candidate rather than a within-model ensemble.

**Fig. 5. Held-out final-test performance in the original paper-like split.**
The table reports subject-level held-out institution performance for the
pre-approved original-split final-test targets. Accuracy, balanced accuracy,
HC recall (specificity), and PD recall (sensitivity) are reported.

**Fig. 6. Model-wise pipeline selection in the expanded split.** The heatmap
summarizes eligible model-wise train-CV candidates when the larger Iowa/UI
cohort was used for training and the Jim/UNM cohort was used as the held-out
institution test set. As in Fig. 1, each cell reports the frozen window/step,
channel-selection, and frequency-band selection rule.

**Fig. 7. Channel and frequency-band selection summary in the expanded split.**
The figure shows selected channel counts and selected 2-Hz frequency bins
among eligible expanded-split candidates. The figure should be interpreted as a
train-CV feature-selection summary, not as a standalone disease-biomarker
claim.

**Fig. 8. Train-CV freeze table in the expanded split.** The table summarizes
all expanded-split model/scaler candidates. Eligible and ineligible rows are
both retained to show which model families passed the pre-specified gates
under the expanded training cohort.

**Fig. 9. Within-model ensemble size-curve summary in the expanded split.**
The table reports the train-CV-only ensemble size analysis for eligible
expanded-split candidate pools. The parsimony rule again selected `k=1`,
supporting best-single per-model final testing.

**Fig. 10. Held-out final-test performance in the expanded split.** The table
reports subject-level held-out Jim/UNM performance for the pre-approved
expanded-split final-test targets. The expanded split reached the highest
held-out balanced accuracy with CatBoost under both global and channel-wise
train-fitted robust scaling.

## English summary

This analysis follows the same feature concept as the original Hjorth
parameter-based PD classification study: resting-state EEG signals were
represented using Hjorth Activity, Mobility, and Complexity after
band-limited EEG processing [1,2]. The present work extends the workflow by
making the validation procedure stricter for a multi-institution setting.
Subject-wise train-CV was used for model selection, preprocessing parameters
were fitted on training data only, and the held-out institution test set was
kept blind until final evaluation.

The original study mainly evaluated gradient boosting decision tree models.
Here, the comparison was broadened to model-wise candidates including
classical machine-learning models, randomized-tree models, and gradient
boosting models. This extension was intended to evaluate the robustness of the
Hjorth feature representation under a broader and more transparent validation
policy, rather than to dismiss the original study.

In the original paper-like split, the best held-out balanced accuracy among
the approved final-test targets was 64.3%, achieved by Random Forest under
both global and channel-wise train-fitted robust scaling. In the expanded
split, the best held-out balanced accuracy was 73.2%, achieved by CatBoost
under both global and channel-wise train-fitted robust scaling. These results
suggest that the expanded training cohort improved external-site
generalization, while also showing that held-out institution performance
remained lower than the headline performance reported in the motivating
publication.

## 국문 요약

본 분석은 기존 Hjorth parameter 기반 파킨슨병 EEG 분류 연구와 동일한
핵심 아이디어에서 출발하였다. 즉, 안정시 EEG 신호에서 Hjorth Activity,
Mobility, Complexity를 추출하고 이를 이용해 파킨슨병 환자와 정상 대조군을
분류하였다 [1,2]. 다만 본 분석에서는 다기관 데이터 검증 상황을 고려하여
검증 절차를 더 명확하게 구성하였다. 모델 선택에는 피험자 단위
교차검증을 사용하였고, 전처리 파라미터는 학습 데이터에서만 추정하였으며,
기관 분리 test set은 최종 평가 전까지 모델 선택이나 튜닝에 사용하지 않았다.

기존 논문이 주로 gradient boosting decision tree 계열 모델을 비교한 반면,
본 분석에서는 classical machine-learning 모델, randomized-tree 모델,
gradient boosting 모델을 각각 model-wise로 비교하였다. 이는 기존 연구의
Hjorth feature 개념을 부정하려는 목적이 아니라, 더 엄격한 외부기관 검증
환경에서 해당 feature representation이 어느 정도 일반화되는지 확인하기
위한 확장 분석이다.

기존 논문과 유사한 original split에서는 승인된 최종 평가 대상 중 Random
Forest가 가장 높은 held-out balanced accuracy 64.3%를 보였다. 더 큰 Iowa/UI
데이터를 학습에 사용한 expanded split에서는 CatBoost가 global 및
channel-wise train-fitted robust scaling 조건 모두에서 held-out balanced
accuracy 73.2%를 보였다. 즉, 학습 데이터가 늘어나고 전처리 및 검증 절차가
정리되면서 외부기관 성능은 개선되었지만, 여전히 train-CV 성능과 held-out
기관 성능 사이에는 차이가 남아 있었다.

## Results

The primary performance metric was subject-level balanced accuracy. HC recall
is reported as specificity and PD recall as sensitivity.

In the original paper-like split, the best held-out balanced accuracy was
64.3%. This result was achieved by Random Forest with both global and
channel-wise train-fitted robust scaling. The corresponding HC recall was
85.7%, and PD recall was 42.9%. The large difference between train-CV
performance and held-out performance indicates that internal validation was
optimistic for this smaller training setting.

In the expanded split, the best held-out balanced accuracy was 73.2%.
CatBoost achieved this result under both global and channel-wise train-fitted
robust scaling. With channel-wise scaling, HC recall was 85.7% and PD recall
was 60.7%. With global scaling, HC recall was 82.1% and PD recall was 64.3%.
The expanded training cohort therefore improved held-out institution
performance, although PD sensitivity remained lower than HC specificity.

## Methods

### Data splitting and evaluation

All model development used subject-level grouping. Windows from the same
subject were never assigned to both training and validation/test folds. The
held-out institution test set was not used for preprocessing choices, feature
selection, model selection, hyperparameter tuning, threshold selection, or
debugging. This design follows general leakage-prevention principles in
machine-learning pipelines and medical prediction-model reporting [3,4].

### EEG preprocessing and Hjorth feature extraction

EEG signals were aligned to microvolt units, filtered with a fixed 0.3-30 Hz
band-pass filter, and represented with 0-30 Hz 2-Hz frequency bins. The
2-Hz-bin representation was retained because it follows the frequency-analysis
strategy of the original Hjorth PD study [1]. Hjorth Activity, Mobility, and
Complexity were then computed from the retained EEG windows. Activity is based
on signal variance, whereas Mobility and Complexity depend on temporal
derivatives [2,5]. Therefore, transient spikes, flatline segments, and
artificial discontinuities can strongly affect the extracted features.

### Artifact/QC policy

Clinical resting-state EEG analysis requires explicit artifact assessment
before quantitative feature extraction [6]. The QC policy was therefore
treated as a validity step rather than as a performance-tuning step.
Window-level artifact screening and subject-channel QC summaries were used in
line with established EEG preprocessing practice for bad-channel and bad-epoch
handling [7-9].

For Hjorth features, contaminated samples were not corrected by zero filling,
mean filling, median filling, local interpolation, or concatenation. This is a
conservative design choice because local replacement can reduce a visible
amplitude outlier while introducing derivative discontinuities that directly
affect Mobility and Complexity. Complete-window rejection is therefore
presented as a methodological rationale based on derivative-sensitive features
and established bad-epoch rejection practice, not as a universal EEG
preprocessing rule [2,8,9].

### Scaling and harmonization

The formal primary artifacts used train-fitted robust scaling. Scaling
parameters were estimated from training data only and then applied unchanged to
validation and held-out test data. Global and channel-wise train-fitted robust
scaling were evaluated as pre-specified preprocessing candidates. Site-wise
scaling using held-out-site distributional information was retained only as
historical provenance/sensitivity, because it is closer to transductive
harmonization than deployment-style external validation.

### Model selection

The formal comparison was model-wise rather than grouped as
gradient-boosting-only or all-model ensemble. Candidate classifiers included
simple baselines, classical machine-learning models, randomized-tree models,
and gradient boosting models. This broader comparison was used to evaluate
whether the Hjorth feature representation remained useful beyond the original
gradient boosting model family.

For each model/scaler/dataset condition, candidate selection used
subject-wise train-CV balanced accuracy with pre-specified gates for
validation performance, train-validation gap, and training performance.
Near-tie selection favored simpler and more stable candidates when
performance differences were small. Randomized hyperparameter search was used
as a bounded computational budget rather than an exhaustive proof of global
optimality [10,11].

### Channel and frequency-band selection

Channel and frequency-band selection were performed only within the train-CV
selection process. Candidate rules included cumulative-importance and elbow
criteria, with minimum channel/band constraints to reduce the risk of
selecting an excessively small feature subset. These thresholds are not
claimed as universal EEG standards; they are bounded, pre-specified
feature-selection policies. This is consistent with EEG channel-selection
literature, where the optimal channel set is task-, dataset-, and
classifier-dependent, and with general feature-selection stability concerns in
small-sample high-dimensional settings [12-15].

### Ensemble decision

Within-model ensemble size was evaluated only after per-model candidate pools
were frozen. A smallest-within-one-standard-error parsimony rule selected
`k=1` for every eligible model pool. Therefore, the held-out final test used
best-single per-model candidates rather than within-model or cross-model
ensembles. Cross-model ensembles were excluded from the current primary
final-test target set before final-test execution.

## Interpretation

The expanded split performed better than the original paper-like split,
suggesting that the larger training cohort improved external-site
generalization. However, held-out performance remained below the headline
accuracy reported in the motivating Hjorth PD paper. This difference should be
interpreted in light of the stricter validation design: subject-wise
cross-validation, explicit held-out-site testing, train-fitted preprocessing,
model-wise auditing, and retention of ineligible model rows rather than
reporting only the most favorable model family.

The main practical finding is that train-CV performance did not transfer
perfectly to the held-out institution. Therefore, sensitivity, specificity,
balanced accuracy, and model-selection details should be reported together.
The expanded-split CatBoost result is the most favorable current external-site
result, whereas the original split highlights the difficulty of reproducing
high performance with a smaller training cohort under stricter validation
controls.

## Limitations and next steps

- The 0-30 Hz 2-Hz-bin representation is paper-faithful, but canonical EEG
  frequency bands should be evaluated as a planned sensitivity analysis for
  interpretability and comparison with broader EEG literature.
- Hyperparameter budgets were pre-specified and literature-bounded, but not
  exhaustive. Boundary diagnostics and compute-budget sensitivity can be
  reported if needed.
- The current final test includes only the pre-approved 16 per-model
  best-single candidates. Additional cross-model ensembles or alternative
  preprocessing branches should be labeled as separate sensitivity analyses if
  run later.
- PD sensitivity remained lower than HC specificity in the best expanded
  models; therefore, clinical interpretation should emphasize balanced
  accuracy and class-specific recall rather than overall accuracy alone.

## References

[1] S.-B. Lee, Y.-J. Kim, S. Hwang, H. Son, S.K. Lee, K.-I. Park, Y.-G. Kim,
Predicting Parkinson's disease using gradient boosting decision tree models
with electroencephalography signals, Parkinsonism and Related Disorders 95
(2022) 77-85, https://doi.org/10.1016/j.parkreldis.2022.01.011.

[2] B. Hjorth, EEG analysis based on time domain properties,
Electroencephalography and Clinical Neurophysiology 29 (1970) 306-310,
https://doi.org/10.1016/0013-4694(70)90143-4.

[3] scikit-learn developers, Common pitfalls and recommended practices: data
leakage, scikit-learn documentation,
https://scikit-learn.org/stable/common_pitfalls.html#data-leakage.

[4] K.G.M. Moons, J.A.A. Damen, T. Kaul, et al., PROBAST+AI: an updated
quality, risk of bias, and applicability assessment tool for prediction models
using regression or artificial intelligence methods, BMJ 388 (2025) e082505,
https://doi.org/10.1136/bmj-2024-082505.

[5] C. Vidaurre, N. Kramer, B. Blankertz, A. Schlogl, Time domain parameters
as a feature for EEG-based brain-computer interfaces, Neural Networks 22
(2009) 1313-1319, https://doi.org/10.1016/j.neunet.2009.07.020.

[6] C. Babiloni, R.J. Barry, E. Basar, K.J. Blinowska, A. Cichocki, W.H.I.M.
Drinkenburg, et al., International Federation of Clinical Neurophysiology
(IFCN) EEG research workgroup: recommendations on frequency and topographic
analysis of resting state EEG rhythms. Part 1: applications in clinical
research studies, Clinical Neurophysiology 131 (2020) 285-307,
https://doi.org/10.1016/j.clinph.2019.06.234.

[7] N. Bigdely-Shamlo, T. Mullen, C. Kothe, K.M. Su, K.A. Robbins, The PREP
pipeline: standardized preprocessing for large-scale EEG analysis, Frontiers
in Neuroinformatics 9 (2015) 16, https://doi.org/10.3389/fninf.2015.00016.

[8] H. Nolan, R. Whelan, R.B. Reilly, FASTER: fully automated statistical
thresholding for EEG artifact rejection, Journal of Neuroscience Methods 192
(2010) 152-162, https://doi.org/10.1016/j.jneumeth.2010.07.015.

[9] M. Jas, D.A. Engemann, Y. Bekhti, F. Raimondo, A. Gramfort, Autoreject:
automated artifact rejection for MEG and EEG data, NeuroImage 159 (2017)
417-429, https://doi.org/10.1016/j.neuroimage.2017.06.030.

[10] J. Bergstra, Y. Bengio, Random search for hyper-parameter optimization,
Journal of Machine Learning Research 13 (2012) 281-305.

[11] P. Probst, A.L. Boulesteix, B. Bischl, Tunability: importance of
hyperparameters of machine learning algorithms, Journal of Machine Learning
Research 20 (2019) 1-32.

[12] T. Alotaiby, F.E.A. El-Samie, S.A. Alshebeili, I. Ahmad, A review of
channel selection algorithms for EEG signal processing, EURASIP Journal on
Advances in Signal Processing 2015 (2015) 66.

[13] Y. Saeys, I. Inza, P. Larranaga, A review of feature selection techniques
in bioinformatics, Bioinformatics 23 (2007) 2507-2517.

[14] S. Nogueira, K. Sechidis, G. Brown, On the stability of feature selection
algorithms, Journal of Machine Learning Research 18 (2018) 1-54.

[15] V. Satopaa, J. Albrecht, D. Irwin, B. Raghavan, Finding a "Kneedle" in a
haystack: detecting knee points in system behavior, in: 31st International
Conference on Distributed Computing Systems Workshops, 2011.
