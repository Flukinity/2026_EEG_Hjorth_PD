# Experiment Design Guideline Audit

## Status

This audit pauses further training until the experiment plan distinguishes:

- decisions supported by EEG / clinical ML reporting guidelines;
- decisions supported by broader hyperparameter-optimization literature;
- project-specific heuristics that need explicit sensitivity checks;
- user-controlled clinical/research decisions.

No held-out final test result should be used while resolving this audit.

## Guideline Anchors

Clinical / diagnostic ML reporting:

- TRIPOD+AI: transparent reporting of prediction-model development, validation, predictors, preprocessing, and analysis choices.
- PROBAST+AI: risk-of-bias assessment for prediction models, including analysis choices that can produce optimistic performance.
- STARD-AI: relevant if the work is framed as diagnostic accuracy.
- CLAIM: imaging-focused, but useful for AI reporting structure: data, partitioning, preprocessing, model development, evaluation, and reproducibility.

EEG-specific validation:

- Subject-level grouping is mandatory because windows/segments from one subject are correlated.
- Segment-level random splits are leakage-prone.
- Subject-level metrics and held-out-site reporting should be separated.

General HPO / model-selection literature:

- Bergstra and Bengio support random search as a strong baseline when only some hyperparameters are influential.
- Probst, Boulesteix, and Bischl emphasize algorithm-specific tunability and adequate hyperparameter spaces; equal nominal budget is not necessarily equal effective coverage.
- Search-space definition and compute budget are part of the model-selection design and should be pre-specified before interpreting results.

Evidence hierarchy used in this audit:

1. EEG / EEG channel-selection / EEG leakage literature.
2. Multi-site neurophysiology or neuroimaging harmonization literature.
3. Broader clinical prediction / diagnostic AI reporting guidance.
4. General ML / HPO / high-dimensional small-sample feature-selection literature.
5. Project-specific rationale, explicitly labeled when no stronger external guidance is available.

## Current Heuristic / Needs-Justification Items

| Item | Current use | Risk if left implicit | Guideline / literature status | Required action before freeze |
|---|---|---|---|---|
| Upper filter cutoff | 0.3-30 Hz primary; 0.3-40 Hz proposed sensitivity | Looks chosen after exploratory test behavior | EEG papers vary; paper-faithful 30 Hz is defensible, broader cutoff should be train-CV sensitivity only | Keep 0.3-30 primary; document any 0.3-40 sensitivity before running |
| Site-wise robust scaling | Fixed harmonization | Could be mistaken for test-informed preprocessing | Cross-site harmonization is defensible; must be described as fixed protocol, not fitted to disease labels | Record scaler protocol and ensure no label/test-performance use |
| Window/step grid | Selected from discrete candidates | Small steps may inflate correlated segments | EEG leakage guidance supports subject-wise CV and segment-density checks | Include segment-density / overlap checkpoint before freeze |
| Adversarial channel drop count | recursive drop4/5/6/7 style candidates from exploratory work | Could remove biological signal or tune to held-out site | Feature/channel removal is less standard than harmonization + site-aware validation | Move channel drop out of the primary pipeline; retain only as domain-shift diagnostic or exploratory sensitivity |
| Channel selection threshold | cumulative 0.60/0.80, elbow/min count | Very small channel counts can underfit or lose physiology | Feature selection must be inside train-CV; no universal EEG threshold | Use bounded candidate set; reject extreme low-channel candidates unless justified |
| Band count | manual top 3/4 and elbow | Can look hand-picked | Clinically plausible EEG bands justify bounded candidates; exact k needs train-CV rule | Pre-specify `band_k` candidates and elbow/manual tie rule |
| Primary metric | balanced accuracy | Metric choice changes winners | Clinical binary classification should report sensitivity/specificity; balanced accuracy is defensible for class balance | Keep BA primary; report PD recall/sensitivity and HC specificity as required secondary metrics |
| Candidate gates | val >= threshold, gap <= threshold, train >= threshold | Gate values may look arbitrary | Gate-based model selection is defensible, exact values are project-specific | Freeze gate values before comparing final candidates; sensitivity only if pre-specified |
| Additive score | `gate_additive` primary | Can allow compensation among score/gap/std | HPO literature supports explicit objective design; no universal score | Keep as primary only if documented; multiplicative as sensitivity |
| Hyperparameter budget | `n_candidates=25`, n=50 sensitivity | Equal n is not equal effective coverage across model families | Bergstra/Bengio support random search; Probst et al. warn search-space adequacy matters | Document budget as finite; use search-budget sensitivity only as secondary |
| GBDT search space | `current`; proposed `bounded_mild` sensitivity | GBDT may be underfit by strong regularization | Official docs identify relevant axes; broader HPO literature supports search-space sensitivity | Do not run until bounded range is approved and documented |
| all6 no-cap ensemble | no model-family quota | RF/CatBoost collapse may be policy/search artifact | Defensible as model-pool selection, not proof of family superiority | Report as selection-policy outcome; do not force cap post hoc |
| Ensemble size | ens3/ens6 etc. | Can tune to CV noise | Should be after candidate pool is fixed | Compare only pre-specified sizes; prefer simpler near-tied model |
| Threshold selection | CV-derived vote threshold | Can tune sensitivity/specificity | Acceptable only if train-CV and frozen before final test | Record threshold table and freeze before held-out test |
| Seed stability | limited seeds | Single seed may be unstable | Reproducibility expectations support seed checks | Run minimal seed check for frozen candidates or disclose limitation |

## Evidence Notes By Design Area

### Domain Harmonization And Adversarial Channel Drop

EEG-specific multi-site harmonization literature is thinner than MRI literature, but nearby neurophysiology/neuroimaging work supports the general logic:

- Multi-site EEG/qEEG and MEG harmonization studies use site-effect reduction as an explicit goal, often evaluating whether harmonization reduces site/study effects while preserving biological variables.
- Multi-site MRI harmonization studies commonly evaluate whether unwanted site predictability is reduced after harmonization.
- Therefore, adversarial site-discrimination can be described as a domain-shift diagnostic. However, channel removal is more aggressive than standardization, feature harmonization, or site-aware validation and should not be the primary harmonization strategy unless explicitly justified.

Protocol implication:

- Do not call dropped channels non-biological or non-disease channels.
- Do not claim disease discovery from adversarial drop.
- Primary pipeline should use standardization + harmonization + site-aware validation without channel drop.
- Adversarial validation should be retained as a site-discriminability diagnostic.
- Recursive channel drop may be reported only as an exploratory sensitivity analysis, with biological-signal-loss and transductive target-site-use caveats.

Supporting sources:

- Multi-site MEG spectral-power harmonization: https://pmc.ncbi.nlm.nih.gov/articles/PMC12820802/
- Multi-site MRI harmonization and site-prediction evaluation: https://www.nature.com/articles/s41597-023-02421-7
- Neuroimaging ComBat / site heterogeneity discussion: https://www.frontiersin.org/journals/neuroscience/articles/10.3389/fnins.2023.1146175/full

### Channel Selection Thresholds

No universal EEG channel-count threshold exists. EEG channel-selection reviews instead frame channel selection as a task-, classifier-, and paradigm-dependent feature-selection problem.

Relevant implications:

- A fixed universal threshold such as 60% cumulative importance cannot be claimed as a field standard.
- It is defensible as a pre-specified candidate threshold if evaluated inside subject-wise train-CV.
- Extremely small channel sets require extra caution because they may discard physiologically relevant information and can be unstable in small-sample feature selection.
- Stability of selected features/channels should be checked when possible.

Supporting sources:

- EEG channel selection algorithm review: https://asp-eurasipjournals.springeropen.com/articles/10.1186/s13634-015-0251-9
- EEG channel selection survey: https://link.springer.com/article/10.1007/s10462-019-09694-8
- EEG channel selection review/new perspectives: https://pmc.ncbi.nlm.nih.gov/articles/PMC9774545/
- Feature-selection stability in high-dimensional small-sample data: https://www.sciencedirect.com/science/article/pii/S0167947313002570

### Band Selection

EEG literature supports clinically meaningful frequency-band analysis, but not a universal top-k band count for this exact PD/site-shift setting.

Protocol implication:

- Use paper-faithful / clinically plausible bands as candidate sets.
- Treat `band_k=3/4` or elbow-based selection as bounded candidate rules, not universal standards.
- Record selected bands and selection rule before downstream model tuning.

Project-specific rationale still needed:

- If a selected band count differs from the reference PD paper, explain it as train-CV feature-selection behavior under the current data/split, not as a clinical claim.

### Window / Step

EEG leakage literature supports subject-wise grouping and warns against segment-level leakage. It does not provide a universal optimal window/step for this pipeline.

Protocol implication:

- Window/step should be selected using subject-wise train-CV only.
- Segment density and overlap should be reported.
- Very small steps should be treated cautiously because they create many highly correlated windows.

Supporting source:

- Data leakage in translational EEG: https://pmc.ncbi.nlm.nih.gov/articles/PMC11099244/
- EEG leakage/evaluation explainer: https://eegdash.org/concepts/leakage_and_evaluation.html

### Hyperparameter Budget And Search Space

Broader HPO literature supports the concern that equal nominal search budgets are not necessarily equal effective search coverage across model families.

Protocol implication:

- `n_candidates=25` can be described as a finite randomized-search budget, not as exhaustive optimization.
- `n_candidates=50` is a budget sensitivity inside the same space.
- A separate GBDT search-space sensitivity is justified if the original search space may have over-regularized GBDT models.
- Search-space ranges should be documented before running and should not be revised after seeing results.

Supporting sources:

- Bergstra and Bengio random search: https://www.jmlr.org/papers/v13/bergstra12a.html
- Probst et al. tunability: https://jmlr.csail.mit.edu/papers/v20/18-444.html
- XGBoost parameters: https://xgboost.readthedocs.io/en/stable/parameter.html
- LightGBM tuning: https://lightgbm.readthedocs.io/en/stable/Parameters-Tuning.html
- CatBoost parameters: https://catboost.ai/docs/en/references/training-parameters/

### Candidate Gates And Selection Scores

Clinical prediction/reporting guidelines require transparent analysis choices but do not prescribe exact gates such as validation >= 0.76 or gap <= 0.12.

Protocol implication:

- Gate thresholds are project-specific.
- They must be frozen before comparing final candidates.
- Their purpose should be stated: avoid selecting high-validation but high-overfit candidates or low-gap but underfit candidates.
- Sensitivity checks are acceptable if pre-specified and not selected using held-out test results.

Supporting sources:

- TRIPOD+AI: https://www.bmj.com/content/385/bmj-2023-078378
- PROBAST+AI: https://www.bmj.com/content/388/bmj-2024-082505

### all6 No-Cap Ensemble

No-cap is a model-pool policy, not a claim that all six families are equally represented.

Protocol implication:

- If RF-heavy or CatBoost-heavy ensembles appear, report them as selection-policy outcomes.
- Do not force family balance after seeing results.
- If model-family collapse persists, treat it as a limitation or sensitivity issue, not a biological conclusion.

Project-specific rationale still needed:

- Whether all6 is framed as a primary comparator or exploratory model-pool sensitivity.

### Threshold Selection

Diagnostic AI guidance supports reporting sensitivity/specificity and making threshold selection transparent.

Protocol implication:

- Vote threshold must be selected from train-CV only.
- Report threshold and class-wise metrics.
- Do not revise threshold after held-out final test.

Supporting sources:

- STARD-AI: https://www.nature.com/articles/s41591-025-03953-8
- TRIPOD+AI: https://www.bmj.com/content/385/bmj-2023-078378

## Revised Pre-Training Plan

Before resuming training:

1. Freeze the experiment question and metric priority:
   - primary: subject-wise train-CV balanced accuracy;
   - required secondary: PD recall/sensitivity, HC recall/specificity, F1, CV variability.
2. Confirm the current track and whether it is a primary analysis or sensitivity analysis.
3. Confirm that only one design axis is being changed in the next run.
4. Confirm search-space ranges if the next run changes hyperparameter profile.
5. Record all exact artifact paths, tags, seed, candidate budget, and gates before execution.
6. Run train-CV only.
7. Do not run held-out final test until the full track is frozen.

## Primary Harmonization Policy

Approved primary direction after guideline review:

- Use unit alignment, fixed filtering, site/input-space standardization or harmonization, subject-wise train-CV, and held-out-site validation as the main cross-site strategy.
- Do not use adversarial recursive channel drop as the primary pipeline.
- Keep adversarial validation as a diagnostic for site discriminability.
- Treat recursive channel drop only as exploratory sensitivity if it is reported at all.

## Approved Bounded Policies

The following policies are approved for the next controlled tuning pass:

- Channel rule: compare bounded cumulative-importance candidates such as 0.60/0.80 with elbow diagnostics; reject extreme low-channel elbows unless explicitly justified.
- Band rule: compare clinically plausible bounded top-k candidates, primarily `band_k=3/4`; use wider `band_k` only as pre-specified sensitivity if elbow/near-tie behavior supports it.
- Gate values: treat validation/gap/train gates as project-specific overfit/underfit guards, not field standards; use sensitivity only if pre-specified and train-CV-only.
- Ensemble size: use small pre-specified ensembles; prefer simpler ensembles when CV performance is near-tied; no post-hoc family balancing.
- all6: treat as an unconstrained model-pool comparison unless separately designated as exploratory/sensitivity in the report.

## Proposed Next Controlled Run

If approved, run only this search-space sensitivity:

- Track: GB3 only.
- Cases:
  - expanded GB3 provisional winner setting;
  - original GB3 provisional winner setting.
- Changed factor: GBDT search-space profile only.
- Profile: `bounded_mild`, as defined in `reports/gbdt_search_space_reference_check.md` and `scripts/pipeline_params.py`.
- Candidate budget: `n_candidates=25`.
- Metric/gates/split/window/band/ensemble rules unchanged.
- Channel-drop setting should be `no_drop` for the primary pipeline; any recdrop run is exploratory sensitivity only.
- Held-out final test skipped.

## Items Still Requiring Project-Specific Rationale

These choices have partial external support but no universal field-standard threshold:

1. Exact adversarial drop count, if kept as exploratory sensitivity.
   - External support: site-effect harmonization and site-prediction reduction.
   - Project rationale needed: why the chosen drop count balances domain-shift reduction with biological-signal preservation.
   - Current policy: not part of the primary pipeline.

2. Exact channel cumulative threshold.
   - External support: channel selection is accepted; stability and train-only selection are recommended.
   - Project rationale needed: why the selected threshold is not too sparse and whether near-tie alternatives were considered.

3. Exact band count.
   - External support: EEG band features are clinically interpretable.
   - Project rationale needed: why `band_k=3/4` is chosen for the track and whether elbow/near-tie behavior supports it.

4. Exact gate values.
   - External support: transparent model-selection criteria and overfitting control are required.
   - Project rationale needed: why the selected validation/gap/train gates are acceptable for this sample size and task.

5. Exact ensemble size.
   - External support: simpler models are preferred when performance is near-tied.
   - Project rationale needed: why `ens_num` is chosen and whether smaller/larger ensembles changed CV materially.

6. Whether all6 is primary or exploratory.
   - External support: model-pool comparison is acceptable when documented.
   - Project rationale needed: whether all6 is a main model-family expansion or only a sensitivity comparator.

## Sources

- TRIPOD+AI: https://www.bmj.com/content/385/bmj-2023-078378
- PROBAST+AI: https://www.bmj.com/content/388/bmj-2024-082505
- STARD-AI: https://www.nature.com/articles/s41591-025-03953-8
- CLAIM 2024: https://pubs.rsna.org/doi/10.1148/ryai.240300
- Data leakage in translational EEG: https://pmc.ncbi.nlm.nih.gov/articles/PMC11099244/
- Bergstra and Bengio, Random Search for Hyper-Parameter Optimization: https://www.jmlr.org/papers/v13/bergstra12a.html
- Probst, Boulesteix, and Bischl, Tunability: https://jmlr.csail.mit.edu/papers/v20/18-444.html
