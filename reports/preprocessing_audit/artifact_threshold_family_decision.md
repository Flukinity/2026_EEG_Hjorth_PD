# Artifact Threshold Family Decision

Status: pre-formal-run policy decision draft. No model training, feature DB
rebuild, or held-out test evaluation was used to make this decision.

## Narrow Claim

For EEG Hjorth-feature classification with held-out-site testing, artifact/QC
thresholds should be estimated from training data only, preferably with
channel-wise window-level thresholds, and then applied unchanged to validation
or held-out test windows.

This decision concerns the **threshold family**, not the exact numerical
quantile, MAD multiplier, or retained-window cutoff. Exact constants remain
pre-specified bounded candidates or train-CV-selected settings.

## Applied Literature Expansion Policy

The direct EEG-Hjorth-PD evidence base is sparse, so the evidence ladder was
expanded according to `literature_search_expansion_policy.md`.

| Evidence tier | Searched / used | Decision relevance |
|---:|---|---|
| 0 | EEG-PD Hjorth papers | Feature-family precedent only; insufficient for threshold-family choice. |
| 1-2 | PD/clinical resting-state EEG | Supports artifact identification before quantitative rsEEG analysis. |
| 3-4 | General EEG classification and EEG preprocessing methods | Main evidence for bad-window, bad-channel, peak-to-peak/statistical artifact thresholds. |
| 6 | Medical ML / diagnostic AI leakage guidance | Main evidence for train-only fitting and held-out-test blinding. |
| 9 | Official implementation docs | Implementation guardrails only. |

## Evidence-Graded Candidate Table

| Candidate threshold family | Closest evidence | Evidence level | Recommended status | Why |
|---|---|---:|---|---|
| Fixed absolute amplitude thresholds | Common in EEG labs, but threshold values vary by task, montage, age, and preprocessing | C | Sensitivity or site-specific protocol only | Simple and reproducible, but exact values are hard to defend across multi-site data without local clinical protocol. |
| Global train quantile | General data-driven thresholding; less aligned with sensor-specific EEG artifact behavior | B/C | Bounded candidate | Leakage-safe if fit on train only, but may under-detect channel-specific artifacts. |
| **Channel-wise train quantile** | Autoreject estimates peak-to-peak thresholds per sensor/trial by cross-validation; bad sensors/trials are then repaired or excluded | **B** | **Primary threshold-family candidate** | Best match to EEG practice while remaining leakage-safe. Exact quantile is not a field standard and must be pre-specified or selected only inside train-CV. |
| Channel-wise train MAD/statistical threshold | FASTER/PREP-style robust/statistical artifact handling and bad-channel detection | B | Robust sensitivity candidate | Good robustness rationale, but exact multiplier remains heuristic. |
| AutoReject full algorithm | Strong EEG methods evidence for CV-derived peak-to-peak bad trial/sensor thresholds | B | Optional correction/rejection sensitivity | Strong method, but interpolation/repair can alter amplitude/variance structure relevant to Hjorth; not primary unless explicitly approved. |
| ASR/ICA correction | Strong EEG artifact-correction literature for transient/component artifacts | B | Correction-based sensitivity only | Can alter signal structure; requires extra assumptions and parameters. |
| Post-hoc threshold chosen by held-out test performance | None; violates leakage rules | E | Reject | Held-out test contamination. |

## Decision

Use **channel-wise train-derived artifact thresholds** as the primary threshold
family for the formal QC pipeline.

Default implementation status:

- `threshold_mode: robust_quantile_mad`
- `threshold_scope: channelwise`
- primary formal QC mode: `robust_window_qc_standard`
- within-window score quantile: `0.995`
- train-distribution tail quantile: `0.990`
- scaled-MAD robust z threshold: `4.0`
- artifact metrics include amplitude, peak-to-peak, robust dispersion,
  derivative amplitude, derivative peak-to-peak, flatline fraction, and
  NaN/Inf flags
- thresholds are fitted on retained training windows only within the relevant
  fold
- fitted thresholds are applied unchanged to validation and held-out test
- a window is rejected when the flagged channel fraction reaches the mode's
  pre-specified threshold, not merely because a single channel was flagged
- no sample-level replacement, interpolation, zero-filling, or concatenation is
  allowed in the primary pipeline

## Sensitivity Plan

Keep the following as pre-specified sensitivity analyses:

1. **Minimal/no-extra-QC branch**
   - Interpreted as paper-faithful/minimal baseline, not as evidence that EEG is
     artifact-free.

2. **Robust window QC standard**
   - Primary formal artifact-QC branch approved by the user on 2026-06-13.
   - `within_window_quantile=0.995`, `train_tail_quantile=0.990`,
     `mad_z=4.0`, `bad_channel_fraction_to_reject_window=0.20`,
     `subject_channel_bad_window_fraction=0.30`,
     `min_retained_windows_abs=3`, `min_retained_fraction=0.50`.

3. **Mild/strict robust window QC bracket**
   - Mild: `within_window_quantile=0.999`, `train_tail_quantile=0.995`,
     `mad_z=5.0`, window rejection at `0.30` bad-channel fraction.
   - Strict: `within_window_quantile=0.990`, `train_tail_quantile=0.975`,
     `mad_z=3.5`, window rejection at `0.10` bad-channel fraction.
   - Exact quantiles/MAD values are C-level bounded candidates, not field
     standards.

4. **AutoReject/ASR/ICA correction-based sensitivity**
   - Optional only if montage/data support it and parameters are fixed a priori
     or selected inside training CV.
   - Not primary unless explicitly approved before formal rerun.

## Methods Wording

Artifact thresholds were defined as channel-wise window-level thresholds fitted
only on the training data within each fold. This threshold family was selected
because established EEG artifact-rejection methods commonly use bad-epoch and
bad-sensor criteria, including peak-to-peak or statistically derived thresholds,
while clinical rsEEG recommendations emphasize artifact identification before
quantitative feature extraction [Babiloni2020_IFCN_rsEEG;
Jas2017_Autoreject; Nolan2010_FASTER; BigdelyShamlo2015_PREP]. Exact threshold
constants were not treated as universal standards; instead, they were specified
as bounded candidates or selected only within training cross-validation. The
held-out test set was not used for threshold fitting, scaler fitting, feature
selection, model selection, or hyperparameter selection
[Sklearn_CommonPitfalls_DataLeakage; Moons2025_PROBAST_AI].

## Caveats

- This decision does not imply that `within_window_quantile=0.995`,
  `train_tail_quantile=0.990`, or `mad_z=4.0` is a universal EEG standard.
- The exact threshold constants must be handled as bounded candidates.
- If threshold selection is done inside inner CV, validation folds must be
  transformed using thresholds fitted on their corresponding inner-training
  fold only.
- Any subject/window/channel exclusion must be logged by fold, group, site, and
  channel.
- Held-out-test distribution summaries can be descriptive after protocol
  freeze, but cannot change thresholds.

## Search Log

Queries used:

- `"Parkinson" EEG machine learning preprocessing artifact rejection ICA`
- `"resting-state EEG" Parkinson disease preprocessing bandpass artifact rejection`
- `"EEG artifact rejection review ICA ASR AutoReject PREP"`
- `"Hjorth parameters" EEG artifact rejection variance derivative`
- `"Autoreject" EEG peak-to-peak threshold cross-validation`
- `"FASTER" EEG artifact rejection statistical thresholding`
- `"PREP pipeline" EEG bad channel robust statistics`

Selected evidence:

| Citation key | Source type | Tier | Evidence level | Use |
|---|---|---:|---:|---|
| Babiloni2020_IFCN_rsEEG | Clinical rsEEG guideline/recommendation | 2 | A/B | Artifact identification before quantitative rsEEG feature extraction. |
| Jas2017_Autoreject | Peer-reviewed EEG/MEG methods | 4 | B | Peak-to-peak bad trial/sensor thresholding, CV-derived threshold family. |
| Nolan2010_FASTER | Peer-reviewed EEG methods | 4 | B | Statistical thresholding for artifact rejection across EEG channels/epochs/components. |
| BigdelyShamlo2015_PREP | Peer-reviewed EEG preprocessing pipeline | 4 | B | Bad-channel detection, robust preprocessing reports, channel-level diagnostics. |
| Hjorth1970_TimeDomain | Foundational Hjorth method | 0 for feature definition | A for feature definition | Variance/derivative sensitivity rationale, not artifact threshold authority. |
| Sklearn_CommonPitfalls_DataLeakage | Official ML documentation | 9 | B for implementation | Train-only fitting and test leakage guardrails. |
| Moons2025_PROBAST_AI | Medical prediction-model risk-of-bias guidance | 6 | B | Clinical prediction-model bias/reporting context. |

## Candidate Set Adopted For The Next Formal Artifact-QC Audit

| QC mode | Status | within-window q | train-tail q | MAD z | bad channel fraction to reject window | subject-channel bad window fraction | min retained windows | min retained fraction |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `minimal_no_extra_rejection` | paper-faithful reference | NA | NA | NA | NA | NA | 3 | NA |
| `robust_window_qc_mild` | sensitivity | 0.999 | 0.995 | 5.0 | 0.30 | 0.40 | 3 | 0.50 |
| `robust_window_qc_standard` | primary formal QC branch | 0.995 | 0.990 | 4.0 | 0.20 | 0.30 | 3 | 0.50 |
| `robust_window_qc_strict` | sensitivity | 0.990 | 0.975 | 3.5 | 0.10 | 0.20 | 4 | 0.60 |

The `robust_window_qc_standard` branch is now the primary branch. Retention and
stability diagnostics should still be reported before held-out testing: total
subject exclusion, class subject-loss difference, site subject-loss difference,
median retained window fraction, class-site cell counts, CV balanced accuracy
versus minimal/no-extra-QC, and seed stability.
