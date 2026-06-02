# Pipeline Checkpoint Audit

Last updated: 2026-06-02

This audit reviews whether the current tuning pipeline has sufficiently strict
checkpoints before each downstream stage. No model training or held-out test
inspection was performed for this audit.

## Summary

The global rules are strong: subject-wise validation, no held-out-test tuning,
pre-specified train-CV-only model selection, and no unapproved changes to
labels/features/splits. One-factor sweeps should be used for diagnosis and
candidate narrowing, but final pipeline selection should use a small
pre-specified pipeline-level inner-CV search when interactions are plausible.
The weak point was that several pipeline stages described actions but did not
define clear enough freeze-ready, stop, or rerun criteria.

## Stage-Level Assessment

| Stage | Current strictness | Main gap | Action |
| --- | --- | --- | --- |
| Artifact/preprocessing audit | Medium | Needed explicit counts/layout/unit/scaler acceptance checks | Strengthen freeze-ready checklist |
| Split/label audit | Medium | Needed explicit duplicate/repeated-recording and label-balance checks | Strengthen before any tuning |
| Window/step selection | Medium-low | Needed segment-density and instability guards | Add freeze/stop criteria |
| Adversarial channel removal | Medium-low | Needed domain-AUC/drop-count/biological-loss stopping rules | Add conservative stopping rule |
| Channel selection | Medium-low | Needed minimum channel-count and stability criteria | Add biological plausibility guard |
| Band selection | Medium-low | Needed clinical plausibility and elbow/manual sensitivity criteria | Add near-tie and sensitivity rule |
| Candidate-selection gates | Medium-high | Now improved, but per-track gate adequacy must be documented | Keep current policy |
| Hyperparameter search space | Previously low, now improved | Needed search-space adequacy audit | Added explicit audit |
| Ensemble rule | Medium | Needed pool-health and collapse criteria | Add freeze-ready rule |
| Threshold selection | Medium | Needed explicit CV-only threshold freeze and sensitivity reporting | Add checkpoint |
| Seed stability/final freeze | Medium | Needed minimum seeds/variance and exact artifact-lock list | Add final lock checklist |
| Final held-out test | High | Existing no-test-tuning rule is clear | Keep strict |

## Recommended Checkpoint Additions

### Stage 0: Artifact And Leakage Audit

Freeze-ready only if:

- raw subject counts and label counts match the intended cohort;
- train/test institution direction is recorded;
- repeated recordings and duplicate exports are assigned consistently;
- unit conversion, filter range, scaling order, and scaler fit scope are recorded;
- feature layout `(bands, channels, parameters)` is inferred and matches the
  expected artifact;
- no held-out test result has been used for the current decision path.

Stop and ask if:

- subject count changes unexpectedly;
- label mapping changes;
- a scaler or preprocessing step may have used held-out test information in a
  way not already approved;
- train/test direction or institution naming is ambiguous.

### Stage 1: Window/Step

Freeze-ready only if:

- the selected config is chosen from train-CV only;
- segment count per subject is not the sole reason for selection;
- a very small step is rejected or explicitly justified if it dominates;
- the selected config is stable under the primary rule and at least one
  sensitivity rule or near-tie review.

Stop and ask if:

- the top config has much higher segment density than near-tied alternatives;
- the selected config changes only because the gap penalty changes slightly;
- the choice relies on held-out test performance.

### Stage 2: Adversarial Channel Removal

Freeze-ready only if:

- recursive one-by-one drop order is documented when used;
- drop count is chosen from train-site/domain diagnostics and train-CV only;
- additional drops reduce domain signal meaningfully or have a clear
  train-CV/biological rationale;
- the final drop list is fixed before disease-model selection.

Stop and ask if:

- removing more channels mostly improves disease CV without clear domain
  rationale;
- selected channels include clinically important regions and the drop count is
  high;
- site-removal decisions are influenced by held-out disease-test labels.

### Stage 3: Channel And Band Selection

Freeze-ready only if:

- channel and band counts are chosen before hyperparameter fine tuning;
- elbow/manual/cumulative candidates are compared using train-CV only;
- extreme low-channel solutions are marked high biological-information-loss risk;
- near-tied choices prefer the simpler setting only if validation/stability loss
  is small and clinically plausible.

Stop and ask if:

- the selected channel count is extremely small;
- the selected bands exclude clinically expected ranges without a clear
  train-CV reason;
- manual visual selection uses held-out test information.

### Stage 4: Hyperparameter And Search Space

Freeze-ready only if:

- the search-space adequacy audit is complete;
- each model family has a documented failure mode or viable candidate pool;
- top candidates are not repeatedly pinned to parameter boundaries without
  follow-up;
- tuning stop criteria are met over at least one controlled narrow sweep.

Stop and ask if:

- one model family dominates before search-space adequacy is documented;
- fewer than three candidates pass gates;
- a family is excluded without a train-CV-based reason.

### Stage 5: Ensemble Rule

Freeze-ready only if:

- candidate pool is fixed before ensemble size/cap comparison;
- ensemble size/cap is selected from train-CV only;
- one-family collapse is either corrected or explicitly reported as a selected
  single-family pool;
- threshold is selected from CV and fixed before final held-out testing.

Stop and ask if:

- an all6 track is being described as a true all-family ensemble while only one
  family contributes;
- ensemble membership changes after seeing held-out test results.

### Stage 6: Seed Stability And Final Freeze

Freeze-ready only if:

- at least two seeds are checked, with 3-5 preferred when compute permits;
- mean, minimum, and standard deviation of subject-wise CV are recorded;
- frozen artifact paths and all selected settings are listed;
- final held-out test command is prepared but not run until the freeze is
  accepted.

Stop and ask if:

- seed-to-seed spread changes the preferred model family or threshold;
- a final test has already been seen and the user wants more tuning.

## Immediate Impact On Current Work

The original all6 gate relaxation should be treated as an intermediate
diagnostic, not a final freeze, until the model-family search-space adequacy
audit is completed. Expanded all6 is more stable but should still receive the
same search-space adequacy audit before final reporting.
