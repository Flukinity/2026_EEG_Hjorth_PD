# Experiment Design Preflight

Last updated: 2026-06-02

This preflight checks the experimental design before restarting tuning. No model
training or held-out test inspection was performed.

## Verdict

The revised design is defensible for an EEG clinical ML study if executed as
specified:

- subject-wise validation throughout;
- no held-out institution test use for tuning or debugging;
- previous downstream results treated as exploratory;
- small pre-specified pipeline-level search inside train/inner CV;
- final held-out test only after model, features, threshold, and reportable
  metric priority are locked;
- ablation used for explanation, not re-selection.

## Design Strengths

- The plan no longer depends on ad hoc downstream parameter patching.
- One-factor sweeps are limited to diagnosis and candidate narrowing.
- Pipeline-level interactions can be tested through constrained inner-CV search.
- Search-space adequacy is now a required checkpoint before ending tuning.
- Ensemble collapse is explicitly treated as a reporting/methodology issue.
- The plan separates final model selection from final external-site evaluation.

## Remaining Decisions Before Running Expensive Jobs

These require user/research judgment:

1. Primary metric priority:
   - accuracy vs balanced accuracy vs PD sensitivity vs specificity.
2. Whether site-wise scaling is framed as:
   - deterministic site harmonization using each site distribution, or
   - train-fitted preprocessing only.
   This must be described clearly because transductive site-wise scaling can be
   viewed differently by reviewers.
3. Maximum pipeline-level search budget per track:
   - recommended cap: about 24-72 combinations before hyperparameter fine
     tuning, depending on compute.
4. Whether all four tracks are equally reportable:
   - original GB3;
   - original all6;
   - expanded GB3;
   - expanded all6.
5. Final claim strength after external-site testing:
   - exploratory replication;
   - internally selected/external-site evaluated;
   - not clinical deployment.

## Recommended Stage A Start

For each track, create an artifact/leakage audit note before tuning:

| Track | Required artifact checks |
| --- | --- |
| `orig_gb3` | raw payload, train/test direction, subject counts, labels, feature layout |
| `orig_all6` | same as `orig_gb3`; model-set difference only |
| `expanded_gb3` | expanded raw payload, unit alignment, train/test direction, subject counts, labels, feature layout |
| `expanded_all6` | same as `expanded_gb3`; model-set difference only |

Stage A should produce:

- artifact path;
- train/test institution direction;
- subject counts by class and site;
- duplicate/repeated-recording handling;
- unit/filter/scaling description;
- feature layout;
- statement that held-out test performance is not being used.

## Recommended Constrained Search Structure

Use Stage C-E screening to select candidate levels, then run Stage E2 as a
small pipeline-level inner-CV search.

Suggested maximum levels per track:

- window/step: 2-3 levels;
- adversarial drop: 2-3 levels;
- channel rule/count: 2-3 levels;
- band count: 2-3 levels;
- model/search profile: 1-2 levels.

Recommended cap:

- initial pass: <= 36 combinations per track where possible;
- expanded or all6 pass: <= 72 combinations only if compute allows and the
  candidate list is pre-specified.

Do not add new levels after inspecting held-out test performance.

## Ablation Plan

After selecting a final pipeline by inner CV, run ablations only for
interpretation:

- selected pipeline vs simple baseline;
- selected pipeline vs no adversarial drop;
- selected channel/band set vs broader channel/band set when feasible;
- selected window/step vs near-tie alternative;
- selected ensemble vs best single model.

Ablation must not be used to choose a different final pipeline after held-out
test evaluation.

## Current Risks To Disclose Or Control

- Held-out test performance has been seen in previous exploratory work. Future
  final claims should say that the current rewind protocol was adopted after
  exploratory development, or clearly separate exploratory from confirmatory
  results.
- Site-wise scaling must be documented precisely; if it uses test-site
  distribution, call it harmonization and do not imply a purely train-fitted
  clinical deployment pipeline.
- Original data are small, so pipeline-level search must stay constrained.
- all6 model-family dominance is acceptable only after a search-space adequacy
  audit.
- Segment-level windows are correlated; all scoring must stay subject-wise.

## Start Condition

Do not start expensive tuning until:

1. The user approves this rewind/search protocol.
2. Stage A artifact/leakage audit templates are filled for all four tracks.
3. The primary metric priority is chosen or a temporary train-CV selection
   metric is explicitly approved.
4. The initial pipeline-level search budget is capped.
