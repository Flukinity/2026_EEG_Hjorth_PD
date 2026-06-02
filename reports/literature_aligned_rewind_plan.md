# Literature-Aligned Pipeline Rewind Plan

Last updated: 2026-06-02

This plan resets the tuning workflow so future experiments proceed from the
front of the pipeline in a pre-specified order. It is intended to reduce
post-hoc parameter tuning and make the study easier to defend in a report or
paper.

## Why Rewind

Recent tuning revealed downstream symptoms such as one-model ensemble collapse
and RF-dominant all6 selection. Fixing these symptoms by repeatedly changing
later-stage gates or hyperparameters can look like unsupported parameter
shopping unless the earlier pipeline checkpoints are revalidated first.

The safer research workflow is:

1. Fix the study design and data artifacts.
2. Freeze leakage controls.
3. Select feature/window/channel/band complexity using train-CV only.
4. Audit model-family search spaces.
5. Tune hyperparameters.
6. Select ensemble and threshold by train-CV only.
7. Run the held-out test once after model selection is locked.

## Literature Alignment

This policy aligns with the following methodological points:

- Clinical prediction model reporting guidelines such as TRIPOD+AI emphasize
  transparent reporting of data preparation, predictors, model development,
  validation, performance measures, limitations, and generalisability.
- PROBAST+AI frames these issues as risk-of-bias and applicability concerns,
  especially when model development, validation, preprocessing, and evaluation
  decisions are not clearly separated.
- EEG leakage papers and practical EEG evaluation guidance identify
  subject-level leakage, segment/window leakage, preprocessing leakage, and
  test-set tuning as major causes of inflated results.
- Recent EEG methodological work recommends subject-aware validation and, when
  feature/channel selection is performed, doing it inside the training/inner
  loop rather than after seeing final test performance.

## Rewind Scope

Do not change these without explicit user approval:

- labels;
- cohort definition;
- split logic;
- feature definition;
- preprocessing behavior;
- metric definitions;
- final threshold policy;
- clinical assumptions.

Allowed during rewind:

- audit documents;
- saved-output summaries;
- train-CV-only reruns;
- one-factor-at-a-time diagnostic sweeps for understanding failure modes;
- pre-specified small factorial / pipeline-level inner-CV searches for final
  pipeline selection;
- lightweight tests and sanity checks;
- report wording updates that label recorded provisional candidates, remaining
  artifacts, and prior development decisions as exploratory where needed.

## Global Rules For The Rewind

- Treat previous downstream tuning decisions and any recorded provisional
  candidates as exploratory unless they are reproduced under the new checkpoint
  policy. Do not imply that unsaved Colab-era trials are available as stored
  results.
- Do not use held-out test performance to choose any setting.
- Run tracks separately:
  - `orig_gb3`
  - `orig_all6`
  - `expanded_gb3`
  - `expanded_all6`
- Use the same selection policy across tracks, but allow selected values to
  differ by dataset/model-set.
- Record a stage-freeze note before moving downstream.
- If a downstream problem appears, return to the earliest unfrozen upstream
  stage rather than patching the downstream symptom.
- Use one-factor sweeps only as diagnostics or to define a small candidate set.
  Final pipeline selection should evaluate pre-specified combinations in
  subject-wise inner CV so that interaction effects are not ignored.

## Rewind Stages

### Stage A. Study And Artifact Lock

Goal: confirm that the data entering tuning are correct.

Freeze-ready checklist:

- dataset condition and train/test institution direction recorded;
- subject counts and class counts recorded;
- duplicate/repeated recordings handled consistently;
- unit conversion documented;
- filter range documented;
- site-wise scaling scope documented;
- feature layout documented;
- no held-out test result used for any current decision.

Deliverable:

- one audit note per track.

### Stage B. Baseline And Leakage Lock

Goal: establish defensible baselines before complex tuning.

Freeze-ready checklist:

- majority/chance baseline recorded;
- simple interpretable baseline recorded where feasible;
- subject-wise CV confirmed;
- segment count per subject recorded;
- leakage checklist completed.

Deliverable:

- baseline table per track.

### Stage C. Window/Step Lock

Goal: choose temporal segmentation without rewarding redundancy.

Freeze-ready checklist:

- train-CV-only heatmap/table;
- segment density recorded;
- near-tie alternatives reviewed;
- tiny-step winner rejected or explicitly justified;
- selected config stable under primary and sensitivity scoring.

Deliverable:

- selected window/step per track with rationale.

### Stage D. Domain/Adversarial Drop Lock

Goal: reduce site-specific artifacts without deleting biological signal
unnecessarily.

Freeze-ready checklist:

- recursive drop order documented if used;
- domain separability before/after drop recorded;
- candidate drop counts compared;
- biological signal loss risk documented;
- drop count fixed before disease-model tuning.

Deliverable:

- selected drop count/list per track with rationale.

### Stage E. Channel/Band Complexity Lock

Goal: choose feature complexity before model-family tuning.

Freeze-ready checklist:

- cumulative, elbow, and clinically plausible candidates compared;
- extreme low-channel candidates flagged;
- band count near-ties reviewed;
- selected channel/band set based on train-CV only.

Deliverable:

- selected channel rule/count and band rule/count per track.

### Stage E2. Constrained Pipeline-Level Search Lock

Goal: evaluate plausible interactions among upstream choices without turning
the study into an unconstrained fishing exercise.

Rationale:

- Window/step, adversarial drop count, channel count, band count, and model
  family can interact.
- One-factor sweeps are useful for understanding the pipeline, but they can miss
  synergistic combinations.
- Full factorial search is too expensive and too flexible for the current
  sample size, so the search space must be small and pre-specified.

Freeze-ready checklist:

- candidate values are chosen before running the search;
- each axis has a small number of clinically/statistically plausible levels;
- the total number of pipeline combinations is capped;
- all selection is performed inside subject-wise train-CV or nested/inner CV;
- the held-out institution test is not inspected;
- chosen pipeline is followed by an ablation plan.

Suggested maximum search axes:

- 2-3 window/step candidates;
- 2-3 adversarial drop levels;
- 2-3 channel rules/counts;
- 2-3 band counts;
- 1-2 model-set/search-profile options.

Deliverable:

- pipeline-level search table per track, including selected combination and
  near-tie alternatives.

### Stage F. Search-Space Adequacy Lock

Goal: verify that model families had a fair chance before fine tuning ends.

Freeze-ready checklist:

- candidate count per model family recorded;
- validation/gap/train-gate failure rates recorded;
- parameter boundary behavior checked;
- family-specific failure modes interpreted;
- one-family dominance documented or corrected.

Deliverable:

- model-family search-space audit per all6 track.

### Stage G. Hyperparameter And Ensemble Lock

Goal: tune in narrow, documented passes after the pipeline-level candidate is
selected by inner CV.

Freeze-ready checklist:

- one tuning axis changed at a time;
- gate policy fixed;
- candidate pool health checked;
- ensemble size/cap selected by train-CV;
- CV threshold selected and fixed before held-out test.

Deliverable:

- frozen candidate summary per track.

### Stage G2. Ablation Plan

Goal: explain the selected pipeline after the combination search.

Freeze-ready checklist:

- define a reference pipeline selected by inner CV;
- ablate one component at a time from the selected pipeline;
- compare against a simple baseline and a no-drop/no-selection baseline when
  feasible;
- report whether each component improves validation, stability, or domain
  robustness;
- do not use ablation to reselect the pipeline after seeing held-out test
  performance.

Deliverable:

- ablation table for the final selected pipeline.

### Stage H. Seed Stability Lock

Goal: ensure the selected candidate is not a seed artifact.

Freeze-ready checklist:

- at least two seeds checked, 3-5 preferred when compute permits;
- mean, minimum, and standard deviation recorded;
- model family, threshold, and selected feature settings are stable or
  instability is reported.

Deliverable:

- seed stability table per track.

### Stage I. Final Held-Out Test

Goal: evaluate once after model selection is frozen.

Freeze-ready checklist before running:

- artifact paths locked;
- settings locked;
- threshold locked from CV;
- primary metric priority recorded;
- final claim strength pending user approval.

Deliverable:

- final test table and limitations.

## Tuning Termination Criteria

Stop tuning a track when:

- the pre-specified constrained pipeline search has been completed and
  near-tied alternatives are documented;
- two consecutive controlled follow-up sweeps improve train-CV by less than
  about 0.5-1.0 percentage point;
- improvement increases gap or instability beyond the pre-specified gate;
- seed stability does not improve;
- search-space adequacy audit shows a family remains dominant after a fair
  chance;
- further changes would require altering clinical assumptions, labels,
  preprocessing, feature definitions, or split logic.

## Immediate Next Step

Start the rewind at Stage A for all four tracks. Do not launch additional model
tuning until the artifact/leakage/baseline/window/drop/channel/band checkpoints
are either completed or explicitly marked as already satisfied with evidence.
