# Hjorth QC Methodological Rationale

Status: draft methodological rationale for manuscript/report use. This file
documents the intended preprocessing/QC policy; it does not report model
performance.

## Clinical EEG Artifact/QC Rationale

Clinical resting-state EEG analyses require explicit artifact assessment before
quantitative feature extraction [Babiloni2020_IFCN_rsEEG]. Bad channels, bad
epochs, transient non-neural activity, and line or movement artifacts can distort
features derived from scalp EEG. Established EEG preprocessing methods formalize
bad-channel detection, bad-epoch rejection, statistical thresholding, and
automatic reporting [BigdelyShamlo2015_PREP; Nolan2010_FASTER;
Jas2017_Autoreject]. Therefore, the preprocessing policy treats artifact/QC as a
validity step rather than as a performance-tuning step.

## Hjorth-Specific Sensitivity

Hjorth Activity, Mobility, and Complexity are time-domain EEG descriptors
originally defined from signal variance and temporal derivatives
[Hjorth1970_TimeDomain; Hjorth1973_PhysicalSignificance]. Activity is
variance-based, while Mobility and Complexity depend on first- and second-order
temporal changes. Transient spikes, flatline artifacts, and abrupt
discontinuities can therefore disproportionately influence the resulting
features. Time-domain EEG feature work using derivative-like parameters provides
additional methodological support for treating discontinuities as feature
relevant rather than harmless [Vidaurre2009_TDP_BCI].

## Complete-Window Rejection Instead Of Sample Replacement

For the primary QC pipeline, contaminated segments are excluded as complete
windows rather than repaired sample-by-sample. No segment is zero-filled,
mean-filled, median-filled, locally interpolated, or concatenated across removed
intervals. This is a conservative design rationale: local replacement or
fragment concatenation may reduce a visible amplitude spike but can introduce an
artificial derivative discontinuity, which is directly relevant to Hjorth
Mobility and Complexity [Hjorth1970_TimeDomain; Vidaurre2009_TDP_BCI]. Complete
bad-window rejection is also aligned with established M/EEG bad-epoch and
peak-to-peak thresholding practice [Jas2017_Autoreject; Nolan2010_FASTER].

## Train-Only Fitting And Held-Out-Test Blinding

All data-adaptive preprocessing steps must be fit using training data only.
Artifact thresholds are either fixed a priori or estimated within the training
cross-validation loop, then applied unchanged to validation and held-out test
data. Robust-scaling parameters are likewise fit only on retained training data
and applied unchanged to validation and held-out test data. The held-out test set
is not used for artifact-threshold selection, scaler fitting, feature
selection, model selection, hyperparameter tuning, threshold selection, or any
other preprocessing decision [Sklearn_CommonPitfalls_DataLeakage;
Moons2025_PROBAST_AI]. This separation is central to leakage prevention and
medical prediction-model validity.

## Subject-Channel QC And Diagnostic Reporting

Window-level QC is complemented by subject-channel summaries. For each
subject-channel, the pipeline records candidate windows, bad channel-window
rate, retained windows, retained duration, flatline behavior, and artifact-score
summaries. Persistent subject-channel contamination is flagged and reported, but
the primary pipeline does not silently interpolate, impute, or remove channels
unless a pre-specified catastrophic QC rule is met. This reporting style follows
the broader EEG preprocessing emphasis on bad-channel handling and transparent
processing reports [BigdelyShamlo2015_PREP; Jas2017_Autoreject].

## Artifact Threshold Family

The primary threshold family uses channel-wise, train-derived window-level
thresholds. This choice is based on EEG artifact-rejection methods that estimate
bad-trial or bad-sensor criteria from the data while preserving separation
between fitting and evaluation [Jas2017_Autoreject; Nolan2010_FASTER]. The
family is supported by EEG preprocessing literature, but exact numerical
thresholds such as quantile levels or MAD multipliers are not treated as field
standards. They are therefore pre-specified as bounded candidates or selected
only inside training cross-validation. A no-extra-QC pipeline is retained as a
minimal/paper-faithful baseline, and robust MAD-based thresholds are retained as
a sensitivity analysis.

## Sensitivity Analyses

The primary pipeline is not claimed to be universally optimal. Sensitivity
analyses should compare the primary QC policy against no-extra-QC, stricter QC,
looser QC, and optional correction-based approaches such as ASR or
Autoreject-style preprocessing when the montage and data quality support them
[Chang2020_ASR; Jas2017_Autoreject]. Correction-based methods can alter signal
structure and amplitude/variance relationships, so they should remain
sensitivity analyses unless explicitly selected as the primary protocol before
formal evaluation.

## Methods Paragraph Draft

Clinical resting-state EEG analyses require explicit artifact assessment before
quantitative feature extraction [Babiloni2020_IFCN_rsEEG]. We therefore applied
a pre-specified window-level quality-control procedure after fixed 0.3-30 Hz
band-pass filtering and before Hjorth feature extraction. The QC procedure was
motivated by established EEG preprocessing methods that formalize bad-channel,
bad-epoch, and peak-to-peak or statistically thresholded artifact rejection
[BigdelyShamlo2015_PREP; Nolan2010_FASTER; Jas2017_Autoreject]. This was
particularly important because Hjorth Activity reflects signal variance, whereas
Hjorth Mobility and Complexity depend on temporal derivatives
[Hjorth1970_TimeDomain; Hjorth1973_PhysicalSignificance]. Transient spikes and
abrupt discontinuities can therefore bias Hjorth features even when they occupy
only a small part of a window.

Contaminated segments were excluded as complete windows rather than repaired
sample-by-sample. No segment was zero-filled, mean-filled, median-filled,
locally interpolated, or concatenated across removed intervals, because such
operations could introduce artificial derivative discontinuities. Artifact
thresholds were either fixed a priori or selected entirely within the training
cross-validation loop, consistent with automated M/EEG artifact rejection
approaches that estimate bad-trial thresholds by cross-validation
[Jas2017_Autoreject]. Robust scaling was fit only on retained training data and
then applied unchanged to validation and held-out test data. The held-out test
set was not used for preprocessing, threshold selection, scaler fitting, feature
selection, model selection, or hyperparameter tuning, in accordance with
standard leakage-prevention principles for machine-learning pipelines
[Sklearn_CommonPitfalls_DataLeakage] and medical prediction-model risk-of-bias
considerations [Moons2025_PROBAST_AI].
