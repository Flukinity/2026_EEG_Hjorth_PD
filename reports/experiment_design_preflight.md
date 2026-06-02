# Experiment Design Preflight

Last updated: 2026-06-02

This preflight checks the experimental design before restarting tuning. No model
training or held-out test inspection was performed.

## Verdict

The revised design is defensible for an EEG clinical ML study if executed as
specified:

- subject-wise validation throughout;
- no held-out institution test use for tuning or debugging;
- recorded provisional downstream candidates and prior development decisions
  treated as exploratory;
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

## User-Approved Design Decisions

Approved on 2026-06-02:

1. Metrics:
   - Report subject-level accuracy/balanced performance together with PD recall
     (sensitivity), HC recall (specificity), F1, and CV variability.
   - Do not rely on accuracy alone.
   - Use the final priority/order in a way consistent with EEG/PD diagnostic ML
     reporting, where accuracy is usually accompanied by sensitivity and
     specificity.
2. Filtering and scaling:
   - Treat robust site-wise scaling as a fixed harmonization step for the
     rewind protocol, because no scaling or subject-wise scaling is less
     defensible for cross-site EEG feature comparison.
   - Do not present earlier development-stage runs or remaining exploratory
     artifacts as confirmatory, because the preprocessing order and scaling
     scope were revised during development.
   - Treat the upper frequency cutoff as a pre-specified pipeline candidate or
     sensitivity axis rather than silently fixing it from earlier development
     history or remaining exploratory artifacts.
   - Keep 0.3-30 Hz / 0-30 Hz as the paper-faithful primary candidate.
   - Consider one broader candidate such as 0.3-40 Hz or 0.3-45 Hz only inside
     subject-wise train/inner CV if the search budget allows.
   - Do not use the previous 60 Hz exploratory route as a final setting unless
     it is explicitly pre-specified and clinically justified, because it
     increases exposure to high-frequency muscle/line-noise confounding.
   - Methods wording must be clear about whether scaling uses site-wise
     distributions and must not imply a deployment-only train-fitted scaler if
     the implemented protocol is harmonization.
3. Constrained pipeline search budget:
   - Initial pass: target <= 36 combinations per track.
   - If needed, expanded/all6 tracks may use up to <= 72 pre-specified
     combinations when compute permits.
4. Four-track reporting:
   - Keep `orig_gb3`, `orig_all6`, `expanded_gb3`, and `expanded_all6`.
   - State clearly that original and expanded tracks differ in cohort/split
     condition and are not interchangeable claims.
5. Adversarial channel removal:
   - Continue recursive one-by-one channel removal.
   - Evaluate domain-separation reduction, train-CV stability, and biological
     signal-loss risk.
   - Use careful wording so the biological-signal-loss review is framed as a
     pre-specified harmonization/signal-preservation criterion, not as a
     post-test justification.

## Remaining Decisions Before Running Expensive Jobs

These require user/research judgment:

1. Exact primary metric ordering:
   - recommended starting order: balanced accuracy / subject-level accuracy,
     then PD recall and HC recall as co-primary safety/context metrics.
2. Exact Methods wording for site-wise scaling/harmonization and the upper
   frequency-cutoff candidate/sensitivity plan.
3. Final claim strength after external-site testing:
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

- Held-out test performance has been seen during earlier development, and some
  provisional outputs remain in the repository. Future final claims should say
  that the current rewind protocol was adopted after exploratory development,
  or clearly separate exploratory artifacts from confirmatory results. Unsaved
  Colab-era trials should not be cited as stored results.
- Site-wise scaling must be documented precisely; if it uses site-wise
  distributions including the held-out site, call it harmonization and do not
  imply a purely train-fitted clinical deployment pipeline. Also state that
  earlier preprocessing variants were development-stage choices and that the
  rewind protocol fixes harmonization before model selection.
- Original data are small, so pipeline-level search must stay constrained.
- all6 model-family dominance is acceptable only after a search-space adequacy
  audit.
- Segment-level windows are correlated; all scoring must stay subject-wise.

## Start Condition

Do not start expensive tuning until:

1. The user approves this rewind/search protocol.
2. Stage A artifact/leakage audit templates are filled for all four tracks.
3. The metric ordering, site-wise harmonization wording, and frequency-cutoff
   candidate plan are finalized.
4. The initial pipeline-level search budget remains capped before execution.
