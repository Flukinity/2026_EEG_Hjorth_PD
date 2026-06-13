# Pipeline Literature Alignment Check

Last updated: 2026-06-13

This check compares the current model-wise execution plan and scripts against
`reports/external_literature_audit_pipeline_parameters.md`.

No training was run for this check.

## Executive Summary

- The external audit is now stored at
  `reports/external_literature_audit_pipeline_parameters.md`.
- The 0-30 Hz / 2-Hz-bin representation remains defensible because it matches
  the original Hjorth EEG-PD paper that motivated this project, but canonical
  EEG bands have stronger cross-study interpretability support and should be
  added as a planned sensitivity/comparator artifact before final reporting.
- Current raw payload rebuild scripts use site-wise robust scaling separately
  for train and held-out test sites. This is a transductive research protocol,
  not a deployment-ready train-fitted preprocessing protocol.
- Train-fitted payloads and a primary `robust_window_qc_standard` feature-build
  path have now been scaffolded. Formal feature DB paths still need to be
  generated and recorded before model-wise train-CV.
- Current candidate ranking still uses `gate_additive`, which is a gated
  composite score. The external audit recommends balanced accuracy with gates
  and near-tie parsimony as the primary selector; composite scores should be
  sensitivity only.
- Current model-wise planning still treats within-model ensembles as routine
  outputs. The audit recommends primary per-model/single-candidate reporting,
  with `ens3`/`ens5` only as bounded sensitivity comparisons.
- `KNN`/`GNB` are already blocked from the native-importance path and use
  explicit all-feature grids, which aligns with the audit.
- `literature_bounded` parameter profile is planned but not yet implemented.

## Alignment Table

| Area | Current State | Audit Recommendation | Alignment | Required Action |
|---|---|---|---|---|
| 0-30 Hz / 2-Hz bins | Current primary feature DB uses 2-Hz bins from 0-30 Hz | 2-Hz bins defensible, but canonical EEG bands are more interpretable/comparable | Partial | Keep 2-Hz primary because it is paper-faithful; add canonical-band sensitivity artifact |
| Canonical bands | No formal canonical-band feature DB in model-wise plan | Use canonical bands as comparability anchor | Gap | Add a canonical-band feature extraction path before final reporting |
| Band selection | `bandall`, `bandelbowmin3`, `bandk3`, `bandk4` planned | `bandall` strongest; top-k/elbow bounded or sensitivity | Aligned if phrased carefully | Report exact top-k as bounded candidate, not standard |
| Harmonization | `rebuild_paper_payload.py`, `rebuild_expanded_iowa_train_payload.py`, and `preprocess.ipynb` scale each site separately | Primary deployment protocol should fit preprocessing on train only; held-out-site distribution use should be labeled transductive sensitivity | Gap | Split payload/protocol names into train-fitted primary vs site-wise transductive sensitivity |
| Artifact QC | Primary QC branch approved as `robust_window_qc_standard`; feature builder can fit train-only thresholds and apply retained-window masks across all bands | Leakage-safe train-only threshold fitting with QC reporting | Mostly aligned | Run formal feature rebuild and retention diagnostics before model-wise train-CV |
| Subject-wise CV | Uses subject-level grouping in main pipeline steps | Required | Aligned | Keep |
| Metric | Balanced accuracy primary | Required/defensible | Aligned | Keep |
| Candidate selector | `gate_additive` ranks by composite score after gates | Use BA + explicit gates + near-tie parsimony primary; composite scores sensitivity | Gap | Add/replace primary selector before formal run |
| Channel rules | Cumulative 60/80 and elbow min10 planned | Bounded candidates, stability review | Aligned if stability is performed | Add stability summary before freeze |
| HPO budget | n=25 pilot; n=60 planned; n=50 sensitivity | Same, but none are literature-derived standards | Aligned | Implement formal defaults only after selector/harmonization decisions |
| Parameter ranges | `literature_bounded` planned, not implemented | Implement before formal rerun | Gap | Add profile to `pipeline_params.py` after plan approval |
| KNN/GNB feature selection | All-feature CSV path; native importance blocked | Use all features or model-agnostic CV feature sets | Aligned | Keep |
| Ensemble | Runner still selects `ens_num` candidates and computes ensemble CV | Best single primary; ens3/ens5 sensitivity only | Gap | Add single-candidate primary output and treat ensembles as sensitivity |
| Cross-model ensemble | Planned secondary only | Secondary/sensitivity only | Aligned | Keep secondary only |

## Harmonization Protocol Check

Current scripts:

- `scripts/rebuild_paper_payload.py`
  - filters UNM/Jim and Iowa separately;
  - applies `site_robust_scale_global()` separately to each site.
- `scripts/rebuild_expanded_iowa_train_payload.py`
  - processes Iowa train and Jim/UNM test separately;
  - applies `site_robust_scale_by_channel()` separately to each site.
- `preprocess.ipynb`
  - calls `process_balanced_dataset()` separately for Jim and Iowa;
  - `process_balanced_dataset()` calls `apply_site_robust_scaling()` on the
    selected subjects in that split.

Interpretation:

- This is label-free site-wise harmonization, but it uses the held-out-site
  distribution for the held-out split.
- It is defensible only if explicitly labeled as a transductive research
  harmonization protocol.
- It should not be described as a deployment-ready external validation
  preprocessing protocol.

Recommended action:

1. Keep current site-wise artifacts as `transductive_sitewise` sensitivity.
2. Add a `trainfit_scaler` primary artifact where robust scaling statistics are
   fitted on train only and applied to held-out test.
3. Compare both protocols only inside the formal plan, with no held-out-test
   tuning.

## Frequency-Band Representation Check

Current state:

- The current feature DB uses 0-30 Hz, 2-Hz bins.
- This is paper-faithful to the original Hjorth EEG-PD project motivation.

Audit implication:

- Canonical EEG bands have stronger interpretability and cross-study
  comparability.
- The exact choice of 2-Hz bins remains an engineering / paper-faithful choice,
  not a general EEG-PD standard.

Recommended action:

1. Keep 0-30 Hz, 2-Hz bins as the paper-faithful primary candidate.
2. Add canonical-band feature DB as a pre-specified sensitivity/comparator.
3. Use a representation x band-selection design rather than treating top-k
   2-Hz bins as a universal band-selection rule.

Suggested candidate structure:

| Representation | Band rule |
|---|---|
| 2-Hz bins | `bandall`, `bandelbowmin3`, `bandk3`, `bandk4` |
| Canonical bands | `bandall`; optional leave-one-band-out or elbow only if implemented train-CV-only |

Do not switch primary representation after seeing held-out-test results.

## Candidate Ranking Check

Current state:

- `pipeline_candidate_eval.py` computes:
  - `additive_current = Val - penalty * Gap`;
  - `gate_additive = additive_current` for candidates passing gates, otherwise
    a large negative score;
  - `multiplicative` as a composite score.
- Candidate tables are sorted by `Selection_Score`, then `Val_Acc`, then `Gap`.

Audit implication:

- Composite scores are not well-supported as primary selectors.
- Primary ranking should be:
  1. filter by pre-specified gates;
  2. rank by balanced accuracy;
  3. apply near-tie parsimony using gap, CV variance, feature count, and model
     simplicity.

Recommended action:

1. Add a new primary selection rule, e.g. `gate_ba_parsimony`.
2. Keep `gate_additive` and `multiplicative` as sensitivity/rescoring only.
3. Store the selected rule in every result file.
4. Do not compare final candidates until this selector is implemented and
   smoke-tested.

## Ensemble Check

Current state:

- Current runner builds an ensemble by default using `ens_num`.
- The model-wise plan says primary reporting is per-model, but the code still
  treats ensemble CV as a central output.

Audit implication:

- Exact `ens3`/`ens5` sizes are heuristic.
- Best single candidate should be a primary result.
- `ens3`/`ens5` should be bounded sensitivity comparisons.

Recommended action:

1. Add best-single candidate CV summary to model-wise outputs.
2. Evaluate `ens3`/`ens5` only after candidate pool is frozen.
3. Prefer single/smaller solution when near-tied.
4. Keep cross-model ensemble secondary only.

## HPO Budget And Parameter Space Check

Current state:

- `n_candidates=25` remains the dry-run/example command.
- `literature_bounded` is planned but not implemented.

Audit implication:

- `n=25` is pilot/provisional only.
- `n=60` is a compute-constrained formal budget, not a standard.
- `n=50` is reduced-budget sensitivity.
- Formal freeze needs boundary and pass/fail diagnostics.

Recommended action:

1. Implement `literature_bounded`.
2. Add candidate coverage / boundary diagnostic before freeze.
3. Use n=25 only for pilot commands.
4. Use n=60 for formal candidate generation when feasible.

## Decisions From User Review

1. Keep the original paper-faithful 0-30 Hz / 2-Hz-bin representation, but add
   canonical-band features as a comparator/sensitivity representation before
   final reporting.
2. Promote the higher-evidence primary selector: balanced accuracy with
   pre-specified gates and near-tie parsimony. Keep composite
   `gate_additive`/`multiplicative` scores as sensitivity/rescoring only.
3. Replace fixed `ens3`/`ens5` framing with an ensemble-size curve / pruning
   sensitivity after per-model candidate pools are frozen.
4. Treat train-fitted robust scaling as the preferred primary direction, but
   first run distribution diagnostics to confirm whether it is adequate after
   microvolt unit alignment. Keep the current site-wise scaling protocol as a
   transductive sensitivity candidate unless additional literature justifies it
   as primary.

## Scaling / Harmonization Audit Update

External audit source:
`/Users/flukinity/Downloads/external_literature_audit_scaling_harmonization.md`.

Main conclusion:

- Primary held-out-site validation should use deployment-style preprocessing:
  unit alignment, fixed filtering, train-fitted robust scaling, and
  model-internal scaling for scale-sensitive classifiers.
- Current site-wise robust scaling, where the held-out site is scaled using its
  own unlabeled median/IQR, is not disease-label leakage but does use held-out
  distributional information. It should be labeled as a transductive or
  retrospective harmonized sensitivity analysis, not the primary external
  validation estimate.
- No post-filter scaling after microvolt unit alignment is defensible as a
  sensitivity analysis and could become primary only if training-site
  diagnostics show no severe residual unit/site artifact.
- ComBat-style harmonization is a possible bounded candidate only if implemented
  as a train-fitted transformer. Pooled, whole-data, or held-out-inclusive
  harmonization is transductive sensitivity only.
- Held-out-site distribution plots may be reported as pre-specified descriptive
  dataset-shift diagnostics, but they must not be used to revise preprocessing
  after the primary protocol is frozen.

Implication for the current pipeline:

1. Treat existing `sitewise` payloads/results as transductive sensitivity.
2. Add a primary `trainfit_robust` payload/protocol before formal model-wise
   runs.
3. Add fit-provenance logging for every scaler/harmonizer: fit subjects, fit
   sites, and whether held-out-site samples were excluded.
4. Run scaling diagnostics before choosing the primary preprocessing protocol:
   raw unit-aligned distributions, filtered distributions, train-fitted-scaled
   distributions, site-wise-scaled distributions, Hjorth feature distributions,
   and site-classification/adversarial AUC. Training-site diagnostics may guide
   selection; held-out-site diagnostics are descriptive only after freeze.

## Scaling Diagnostic Result - 2026-06-13

Diagnostic script:
`scripts/diagnose_scaling_protocols.py`.

Output directory:
`reports/scaling_diagnostics/`.

Summary:

- The current original/paper payload
  `data/processed/paper_raw_standardized_data_0p3_30.pkl` is documented as
  0.3-30 Hz filtering followed by site-wise global robust scaling.
- The current expanded payload
  `data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl`
  is documented as 0.3-30 Hz filtering followed by site-wise channel-wise
  robust scaling after unit alignment.
- Therefore, these saved payloads are not sufficient to freeze a
  deployment-style train-fitted primary protocol.
- Diagnostic train-fitted rescaling views were computed from already-saved
  scaled payloads only; they are useful as a sanity check but are not equivalent
  to rebuilding from unscaled filtered signals.

Observed diagnostic site separability:

- Original/paper payload signal summaries: stored site-wise payload site AUC
  about 0.87, suggesting residual site separability at signal-summary level.
- Expanded payload signal summaries: stored site-wise payload site AUC about
  0.58, suggesting lower residual site separability after unit alignment and
  site-wise scaling.
- Feature-level summaries over the first three feature configs showed moderate
  site separability only, but these feature DBs inherit the preprocessing
  protocol of the saved payloads.

Decision implication:

1. Do not use current saved site-wise payloads as formal primary inputs.
2. Build new train-fitted robust-scaling payloads from unscaled filtered
   signals, with fit-provenance logging.
3. Keep current site-wise payloads as transductive sensitivity.
4. Do not start formal model-wise train-CV until the train-fitted artifact path
   is implemented and the plan docs are aligned.
5. The adequacy of unit alignment plus 0.3-30 Hz filtering alone is not yet
   directly confirmed, because the current saved payloads are already
   site-wise scaled. The next rebuild must record `filtered_unscaled`
   diagnostics before applying train-fitted robust scaling.

## Recommended Next Steps

1. Implement train-fitted robust-scaling payload builders or modes:
   - fit scaler statistics on train subjects/sites only;
   - apply unchanged to held-out test;
   - save scaler fit provenance.
2. Pre-specify scaler scope as bounded candidates:
   - global robust scaling;
   - channel-wise robust scaling.
3. During rebuild, save `filtered_unscaled` train/test distribution summaries
   to verify whether unit alignment plus filtering leaves severe site shift.
4. Rebuild formal primary feature DBs from the train-fitted payloads.
5. Keep current site-wise feature DBs as transductive sensitivity.
6. Implement `gate_ba_parsimony`.
7. Implement `literature_bounded`.
8. Add canonical-band feature artifact as a pre-specified comparator.
9. Add ensemble-size curve / pruning sensitivity after per-model candidate
   pools are frozen.
10. Update model-wise runner defaults after the above decisions.

## Optional External Literature Prompt

Use this only if additional preprocessing/harmonization literature review is
needed before deciding the primary scaling protocol.

```markdown
# Literature Check: Multi-site EEG Scaling / Harmonization Before External Validation

Search in this order: EEG-PD -> EEG/clinical neurophysiology -> medical ML /
neuroimaging harmonization -> similar small-sample biomedical ML -> general ML.

Question:
For multi-site EEG disease classification with held-out-site testing, what is
the defensible preprocessing protocol for amplitude scaling / harmonization?

Compare:
1. Train-fitted robust scaling applied to held-out site.
2. Site-wise robust scaling fitted separately per site, including the held-out
   site distribution.
3. ComBat or similar harmonization fitted with site grouping but without disease
   labels.
4. No amplitude scaling after microvolt unit alignment.

For each, report:
- evidence level;
- specific sources with URLs/DOIs;
- leakage/transductive risk;
- whether it is deployment-ready primary or research sensitivity only;
- recommended Methods wording;
- recommended Limitations wording.

Important:
Do not invent EEG-specific standards. If evidence is indirect, say so.
Distinguish label leakage from unlabeled held-out-site distribution use.
```
