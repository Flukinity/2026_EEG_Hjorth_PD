# Artifact Threshold Family Decision

Status: preprocessing/QC policy decision draft under retention feasibility
review. No model training or held-out test evaluation was used to choose the
threshold family. Formal `robust_window_qc_standard` feature rebuilds later
showed incomplete subject retention, so the exact standard constants are now
being compared against the pre-specified mild sensitivity branch using QC
retention diagnostics only.

## Narrow Claim

For EEG Hjorth-feature classification with held-out-site testing, artifact/QC
thresholds should be estimated from training data only, preferably with
channel-wise window-level thresholds, and then applied unchanged to validation
or held-out test windows.

This decision concerns the **threshold family**, not the exact numerical
quantile, MAD multiplier, or retained-window cutoff. Exact constants remain
pre-specified bounded candidates or train-CV-selected settings.

## Applied Literature Expansion Policy

The direct EEG-Hjorth-PD evidence base is sparse. Per the project literature
expansion policy, absence of a direct EEG-Hjorth-PD standard is **not** treated
as absence of evidence. The search ladder expands in this order:

1. EEG-PD / resting-state PD EEG;
2. general EEG artifact/QC and EEG preprocessing methods;
3. clinical neurophysiology and biomedical signal QC;
4. medical ML leakage / risk-of-bias guidance;
5. similar-data ML and official implementation documentation.

Claims must be phrased at the evidence level that supports them. For example,
bad-window/bad-channel/statistical thresholding is supported by EEG methods
literature, while the exact numerical constants below are bounded
pre-specified candidates rather than field standards.

| Evidence tier | Searched / used | Decision relevance |
|---:|---|---|
| 0 | EEG-PD Hjorth papers | Feature-family precedent only; insufficient for threshold-family choice. |
| 1-2 | PD/clinical resting-state EEG | Supports artifact identification before quantitative rsEEG analysis. |
| 3-4 | General EEG classification and EEG preprocessing methods | Main evidence for bad-window, bad-channel, peak-to-peak/statistical artifact thresholds. |
| 5-6 | Clinical neurophysiology, biomedical signal QC, and medical ML / diagnostic AI leakage guidance | Main evidence for train-only fitting, held-out-test blinding, and risk-of-bias framing when EEG-specific sources are insufficient. |
| 7-9 | Similar-data ML and official implementation docs | Implementation guardrails and secondary support only. |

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
- initial primary formal QC mode: `robust_window_qc_standard`, subject to
  retention-feasibility diagnostics before any model training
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

1. **Ordered retention-feasibility ladder**
   - Artifact-QC looseness must not be adjusted ad hoc.
   - Evaluate branches in this order before model training:
     `robust_window_qc_standard` -> `robust_window_qc_mild` ->
     `robust_window_qc_retention_rescue` ->
     `minimal_no_extra_rejection`.
   - Stop at the first branch that satisfies the pre-specified retention
     feasibility diagnostics.
   - Do not use held-out classifier performance, model CV performance, or
     disease-label separation to choose the QC branch.
   - This mirrors the EEG methods literature preference for bounded,
     data-specific artifact threshold selection while avoiding a large
     unconstrained grid search.

2. **Minimal/no-extra-QC branch**
   - Interpreted as paper-faithful/minimal baseline, not as evidence that EEG is
     artifact-free.

3. **Robust window QC standard**
   - Initial primary formal artifact-QC branch approved by the user on
     2026-06-13 before retention diagnostics.
   - `within_window_quantile=0.995`, `train_tail_quantile=0.990`,
     `mad_z=4.0`, `bad_channel_fraction_to_reject_window=0.20`,
     `subject_channel_bad_window_fraction=0.30`,
     `min_retained_windows_abs=3`, `min_retained_fraction=0.50`.

4. **Mild/retention-rescue/strict robust window QC bracket**
   - Mild: `within_window_quantile=0.999`, `train_tail_quantile=0.995`,
     `mad_z=5.0`, window rejection at `0.30` bad-channel fraction.
   - Retention rescue: `within_window_quantile=0.9995`,
     `train_tail_quantile=0.9975`, `mad_z=6.0`, window rejection at `0.40`
     bad-channel fraction.
   - Strict: `within_window_quantile=0.990`, `train_tail_quantile=0.975`,
     `mad_z=3.5`, window rejection at `0.10` bad-channel fraction.
   - Exact quantiles/MAD values are C-level bounded candidates, not field
     standards.
   - If the standard branch fails retention feasibility before model training,
     the mild branch may be considered as the primary candidate only on the
     basis of pre-model QC feasibility, retained-duration balance, and leakage
     safety, not held-out classification performance.
   - If mild QC also fails retention feasibility, the retention-rescue branch is
     allowed as the next pre-specified ladder step before falling back to
     minimal/no-extra-QC. It should be interpreted as a feasibility branch, not
     as evidence that the looser constants are clinically optimal.

5. **AutoReject/ASR/ICA correction-based sensitivity**
   - Optional only if montage/data support it and parameters are fixed a priori
     or selected inside training CV.
   - Not primary unless explicitly approved before formal rerun.

## Retention Feasibility Stop Rule

The artifact-QC branch is selected before model training using retained-window
diagnostics only. The stop rule is:

1. compute retained-window summaries for every pre-specified window/step
   configuration;
2. require zero training subjects with zero retained windows;
3. require at least one retained window for every training subject and report
   whether the stricter planned `min_retained_windows_abs=3` criterion is met;
4. inspect group/site retained-window imbalance descriptively, without using
   held-out disease-classification performance;
5. choose the first branch in the ordered ladder that satisfies feasibility;
6. if no robust branch satisfies feasibility, use
   `minimal_no_extra_rejection` as the paper-faithful reference and report
   robust QC as infeasible for the current dataset.

Held-out test retention summaries may be reported after the branch is frozen as
descriptive QC information, but they must not be used to tune thresholds.

## Multi-Site Retention Imbalance Policy

In the expanded held-out-site design, the training split and held-out split are
different institutions. A site-level retention difference after applying the
same QC branch can therefore reflect acquisition/site domain shift rather than
a model-selection problem. The policy is:

1. select the QC branch using training-side retention feasibility only;
2. report held-out-site zero-retained subjects, retained-window counts, and
   rejection rates as applicability/domain-shift diagnostics;
3. do not loosen thresholds because the held-out site looks worse unless a new
   protocol is explicitly approved and rerun from the beginning;
4. if the held-out site has zero-retained subjects after a training-feasible
   branch is frozen, label this as preprocessing applicability risk rather than
   silently tuning the branch;
5. if the training split itself contains multiple sites, report site-wise
   rejection imbalance within training and treat large imbalance as a warning
   requiring review before model training;
6. label-wise rejection imbalance within training is more directly relevant to
   classification bias and should be reported for every branch/config.

This follows the broader EEG literature pattern: artifact handling is
data-dependent, preprocessing choices can substantially alter decoding
outcomes, and large-scale EEG preprocessing should include explicit quality
metrics rather than assuming a universal rejection threshold.

## Catastrophic Recording-Level QC Failure

If no robust QC branch in the ordered ladder is retention-feasible because a
subject has zero retained windows even under the retention-rescue branch, the
subject may be treated as a catastrophic recording-level QC failure rather than
loosening thresholds indefinitely.

The approved exclusion rule is label-blind:

1. apply the pre-specified robust QC ladder through
   `robust_window_qc_retention_rescue`;
2. identify subjects with zero retained windows in **every** available
   window/step configuration under the retention-rescue branch;
3. exclude those subjects from the matched raw payload and feature DB before
   model training;
4. apply the same rule independently to train and held-out/test splits;
5. report excluded subjects by split, site when available, and diagnosis label;
6. do not use classifier performance or held-out labels to decide exclusion.

This is a cohort/QC exclusion criterion, not a model-performance tuning step.
It should be reported as recording-level QC failure. If a held-out subject is
excluded by the same rule, this is reported descriptively as external-site data
quality/applicability information.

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
| `robust_window_qc_retention_rescue` | retention feasibility rescue | 0.9995 | 0.9975 | 6.0 | 0.40 | 0.50 | 3 | 0.40 |
| `robust_window_qc_standard` | primary formal QC branch | 0.995 | 0.990 | 4.0 | 0.20 | 0.30 | 3 | 0.50 |
| `robust_window_qc_strict` | sensitivity | 0.990 | 0.975 | 3.5 | 0.10 | 0.20 | 4 | 0.60 |

The `robust_window_qc_standard` branch was the initial primary branch, but
retention feasibility must be checked before any model training. If standard QC
removes all retained windows for any required subject/configuration, the
decision must be revisited using pre-model QC diagnostics only. Report at
minimum: zero-retained subjects, total subject exclusion, class subject-loss
difference, site subject-loss difference, median retained window fraction,
class-site cell counts, and comparison against minimal/no-extra-QC and mild QC.
