# Tuning Experiment TODO

This file tracks planned model-selection experiments. It is not approval to use
the held-out test set for tuning.

Literature and guideline sources supporting this plan are collected in
`reports/literature_basis_for_experiment_design.md`.

## Guardrails

- Do not use held-out institution test performance for tuning, feature
  selection, threshold selection, or model selection.
- Change one experimental factor at a time.
- Keep all validation subject-wise.
- Keep preprocessing, feature definitions, label mapping, train/test split, and
  metric definitions unchanged unless explicitly approved.
- Treat this as exploratory until a selection rule is frozen before final test
  evaluation.

## Current Problem

Recent tuning alternates between underfitting and overfitting:

- Strong regularization can make train/validation scores both low.
- Relaxed regularization can improve validation but increase the train-validation
  gap.
- The current additive selection score can let one good term compensate too much
  for a weak term.

## Main Experiment Tracks

The project now uses model-wise pipeline selection. For each dataset condition,
each candidate classifier should receive its own train-CV-only pipeline
selection rather than inheriting window/channel/band settings from an artificial
model group.

Dataset conditions:

1. Original/paper dataset.
2. Expanded/new dataset.

Candidate classifiers:

1. Logistic Regression.
2. Shrinkage LDA.
3. Gaussian Naive Bayes.
4. KNN.
5. SVM.
6. Random Forest.
7. ExtraTrees.
8. LGBM.
9. XGBoost.
10. CatBoost.

Legacy note: previous `GB3` and `all6` outputs are intermediate exploration.
Do not treat them as final evidence without rerunning or mapping them under the
model-wise selection policy.

For each track, record:

- dataset condition and train/test institution direction;
- model;
- preprocessing artifact used;
- domain-shift handling mode (`none` for primary; recursive channel drop only
  for explicitly labeled exploratory sensitivity);
- band count/rule;
- channel count/rule;
- window/step;
- candidate selection rule;
- hyperparameter profile;
- within-model ensemble rule, if used;
- seed/stability setting;
- final frozen validation summary.

Do not compare held-out test accuracy while choosing among these settings.
Held-out test is only for final reporting after a track is frozen.

## Pipeline-Order Tuning Plan

Important: saved candidate shortlist files are diagnostics only. They summarize
the current downstream candidate pool and must not be used as final freeze
evidence before upstream choices are fixed. If window/step, adversarial drop,
channel rule, or band rule changes, downstream candidate shortlists must be
regenerated.

Rewind policy:

- Detailed literature-aligned reset plan:
  `reports/literature_aligned_rewind_plan.md`.
- Because downstream tuning has already exposed gate/search-space instability,
  treat prior downstream results as exploratory until they are reproduced under
  the checkpoint policy.
- Restart from the front of the pipeline for each track:
  artifact/leakage -> baseline -> window/step -> domain-shift diagnostic ->
  channel/band candidate narrowing -> constrained model-wise pipeline-level
  inner-CV search -> search-space adequacy -> hyperparameter/within-model
  ensemble -> ablation -> seed stability -> final test.
- If a downstream issue appears, return to the earliest unfrozen upstream stage
  instead of patching the downstream symptom.

Checkpoint audit:

- Detailed checkpoint review is saved in
  `reports/pipeline_checkpoint_audit.md`.
- Each stage below should be treated as freeze-ready only after its checkpoint
  criteria are satisfied.
- If a stage fails its checkpoint, do not compensate by tuning downstream model
  parameters.

Run each track in pipeline order:

1. Artifact audit:
   - confirm preprocessing artifact;
   - confirm train/test institution direction;
   - confirm subject-wise grouping;
   - confirm feature layout.
   - freeze-ready only after subject counts, label counts, unit handling,
     filter/scaling order, and feature layout are recorded.
2. Window/step selection:
   - use train-CV only;
   - avoid selecting tiny steps only because they generate many segments;
   - apply the approved gate/sensitivity policy to the window/step result table
     when available.
   - freeze-ready only after segment-density and near-tie alternatives are
     reviewed.
3. Domain-shift diagnostic review:
   - use adversarial/site separability diagnostics only;
   - primary pipeline should not remove channels by recursive adversarial drop;
   - keep recursive drop levels only as exploratory sensitivity if reported;
   - freeze-ready only after standardization/harmonization and site-aware
     validation are documented.
4. Channel selection:
   - compare bounded channel-selection candidates for the current model;
   - allow model-specific channel counts;
   - flag extremely small channel counts as biological-information-loss risk.
   - freeze-ready only after extreme low-channel candidates are either rejected
     or explicitly justified.
5. Band selection:
   - compare clinically plausible `band_k` values and elbow candidates;
   - allow model-specific band counts;
   - keep choices train-CV-only.
   - freeze-ready only after manual/elbow/near-tie choices are documented.
6. Hyperparameter tuning:
   - run only after steps 1-5 are fixed for that model or inside a
     pre-specified constrained model-wise pipeline search;
   - use `gate_additive` as primary ranking and `multiplicative` as sensitivity;
   - tune each model with documented model-specific ranges.
   - KNN/GaussianNB should use bounded train-CV feature-setting grids rather
     than native feature-importance stages.
   - freeze-ready only after the search-space adequacy audit is complete.
7. Ensemble tuning:
   - primary comparison is per-model frozen candidates;
   - within-model ensemble is allowed only after that model's candidate pool is
     fixed;
   - cross-model ensemble is secondary/sensitivity only and must be run after
     per-model candidates are frozen;
   - model-family caps are not part of the primary plan after review.
   - freeze-ready only after candidate-pool health and CV-threshold selection
     are documented.
8. Seed stability:
   - run after the track has a candidate freeze proposal.
   - freeze-ready only after mean/min/std subject-wise CV are recorded.
9. Final freeze:
   - record all upstream/downstream choices;
   - only then run final held-out test.
   - freeze-ready only after exact artifact paths, selected settings, and
     threshold are locked.

Current priority after the domain-shift and model-wise policy reset:

1. Keep no-channel-drop primary artifacts.
2. Add or confirm model-wise runner support before training.
3. Re-run front-of-pipeline train-CV checks per model with domain-shift
   diagnostics recorded but without recursive adversarial channel removal.
4. Treat all existing group-based drop/no-drop summaries below as exploratory
   until reproduced under the model-wise primary policy.

Expanded GB3 exploratory progress from the previous drop-based branch:

These rows are retained for sensitivity/reporting context only. They are not a
primary freeze proposal after the no-channel-drop harmonization policy reset.

- Step 0-2 audit saved to `reports/expanded_gb3_step0_2_audit.md`.
- Step 3-4 feature sweep saved to
  `reports/expanded_gb3_step3_4_feature_sweep.md`.
- Artifact metadata supports the intended expanded Iowa-train / Jim-UNM-test
  condition.
- Saved drop-conditioned Step 1 diagnostics consistently support `w60_s45`
  across recdrop5/6/7.
- Saved train-CV drop summaries suggest recdrop5 and recdrop6 should be the
  next controlled comparison candidates.
- recdrop5 and recdrop6 feature DBs used in the Step 3-4 sweep were verified to
  contain 15 bands.
- Score-driven feature sweep favors very small 3-channel settings, so do not
  freeze channel count without biological-information-loss review.
- Balanced rescoring with a lighter gap penalty and train-accuracy gate suggests
  `min_train=0.84` as a practical next-pass gate; this excludes 3-channel
  underfit-risk candidates while keeping recdrop6 10-channel/3-band as a viable
  practical candidate.
- The practical candidate has been provisionally frozen for the next comparison:
  recursive `drop6`, top 10 channels, `band_k=3`, `w60_s45`, current parameter
  profile, `n_candidates=25`, seed 42, `early=45`, `ens_num=3`, and
  `gate_additive` gates of validation >= 0.76, gap <= 0.12, train >= 0.84.
- The train-only rerun skipped held-out final testing and produced ensemble CV
  accuracy 0.7958, CV std 0.1097, best candidate validation accuracy 0.8163,
  and best candidate gap 0.0995.
- Ensemble selection now requires candidates to pass configured gates when
  `Candidate_Passed_Gates` is present, so family diversity cannot pull failed
  candidates into the ensemble.

Superseded expanded GB3 provisional drop-based setting:

The setting below was selected before the no-channel-drop primary policy reset.
Do not use it as the primary pipeline. It may be referenced only as exploratory
recursive channel-drop sensitivity if explicitly labeled.

| Field | Value |
| --- | --- |
| Dataset | Expanded Iowa/UI train, Jim/UNM held-out test |
| Model set | GB3: LGBM, XGB, CatBoost |
| Drop | Recursive `drop6`: P1, P2, P3, POz, P5, P4 |
| Window/step | `w60_s45` |
| Channel rule | Top 10 ranked channels |
| Band rule | Manual top 3 bands |
| Bands | `6-8Hz`, `8-10Hz`, `2-4Hz` |
| Candidate rule | `gate_additive` |
| Gates | Val >= 0.76, gap <= 0.12, train >= 0.84 |
| Param profile | `current` |
| Candidate search | `n_candidates=25`, seed 42 |
| Boosting | `rounds=500`, `early=45` |
| Ensemble | `ens_num=3`, max 2 per model type |
| Final test | Skipped during provisional freeze |

Next after this provisional freeze:

1. Replace the legacy group-based `GB3`/`all6` plan with model-wise pipeline
   selection.
2. Allow each classifier to recompute window/channel/band choices under the
   same train-CV-only policy rather than reusing GB3-selected features by
   default.
3. After per-model candidates are provisionally frozen for a dataset condition,
   regenerate report figures/captions and decide whether the held-out final
   test should be run once for the frozen candidates.

## Token/Compute-Aware Execution Queue

Use this queue when continuing work with limited tokens or limited overnight
compute. Prefer saved-output analysis before launching new training, but do not
mistake saved downstream diagnostics for final model-selection evidence.

### Principle

The final settings may differ across tracks because dataset size, institution
direction, and model families differ. What must be shared is the selection
policy, not the selected values.

Shared policy:

- use subject-wise train-CV only for tuning;
- use the same candidate-selection rule family;
- evaluate window/step, channel rule, band rule, hyperparameters, and ensemble
  rule in the same order;
- freeze each stage before moving to the next;
- run held-out test only after the full track is frozen.

Track-specific outputs may differ:

- final window/step;
- channel count and channel list;
- band count and band list;
- adversarial drop mode;
- model-family composition;
- hyperparameters;
- ensemble size/cap rule.

### Current Track Labels

Use stable labels in filenames and reports:

| Track ID | Dataset condition | Model set | Purpose |
| --- | --- | --- | --- |
| `orig_gb3` | Original/paper dataset | LGBM, XGB, CatBoost | Paper-faithful GB baseline |
| `orig_all6` | Original/paper dataset | GB3 + RF, SVM, LogReg | Model-family expansion on original data |
| `expanded_gb3` | Expanded/new dataset | LGBM, XGB, CatBoost | Main expanded-data GB baseline |
| `expanded_all6` | Expanded/new dataset | GB3 + RF, SVM, LogReg | Model-family expansion on expanded data |

### Minimal Next Pass

1. Inventory saved candidate/result files for all four tracks.
2. Re-score available candidate tables with:
   - `additive_current`;
   - `gate_additive`;
   - `multiplicative`.
3. For each track, record whether the top candidate is stable across scoring
   rules.
4. Only launch new training for missing or unstable tracks.
5. If training is needed, run one track at a time in this order:
   - `expanded_gb3`;
   - `expanded_all6`;
   - `orig_gb3`;
   - `orig_all6`.

Rationale for order:

- expanded tracks are currently the active reporting direction;
- GB3 is cheaper and easier to interpret than all6;
- original tracks are important for paper comparison but should reuse the same
  frozen selection policy once chosen.

### Per-Track Checklist

For each track, fill this before final test reporting:

| Field | `orig_gb3` | `orig_all6` | `expanded_gb3` | `expanded_all6` |
| --- | --- | --- | --- | --- |
| Preprocessing artifact audited | TODO | TODO | TODO | TODO |
| Train/test direction audited | TODO | TODO | TODO | TODO |
| Subject-wise CV confirmed | TODO | TODO | TODO | TODO |
| Candidate table available | TODO | TODO | TODO | TODO |
| Selection rule chosen | TODO | TODO | TODO | TODO |
| Window/step frozen | TODO | TODO | TODO | TODO |
| Drop mode frozen | TODO | TODO | TODO | TODO |
| Channel rule/count frozen | TODO | TODO | TODO | TODO |
| Band rule/count frozen | TODO | TODO | TODO | TODO |
| Hyperparameter profile frozen | TODO | TODO | TODO | TODO |
| Ensemble rule frozen | TODO | TODO | TODO | TODO |
| Seed stability checked | TODO | TODO | TODO | TODO |
| Final test run after freeze | TODO | TODO | TODO | TODO |

Current saved-candidate inventory:

- Generated by `scripts/summarize_tuning_inventory.py`.
- Outputs:
  - `reports/tuning_candidate_inventory.csv`
  - `reports/tuning_candidate_inventory.md`
- Candidate tables found:
  - `expanded_gb3`: 30 files
  - `expanded_all6`: 6 files
  - `orig_gb3`: 21 files
  - `orig_all6`: 7 files

Initial train-CV-only read:

- `expanded_gb3` looks relatively stable across scoring rules. Multiple
  drop6/recdrop6/chcum60/k4 variants select the same LGBM candidate with
  validation around 0.806 and near-zero train-validation gap.
- `expanded_all6` also has stable top candidates in several files, but the
  best all6-auto candidate is CatBoost while fixed-GB3-style all6 files still
  favor the same LGBM candidate as expanded GB3. This needs a protocol decision
  before final freeze.
- `orig_gb3` is mixed. Some drop7/w40_s20 variants are stable but lower
  validation, while drop4/manualk variants have higher validation and more
  disagreement between additive and multiplicative ranking.
- `orig_all6` is the least stable: additive ranking often favors high-validation
  SVM/CatBoost candidates with larger gaps, while gate/multiplicative ranking
  shifts toward lower-gap LGBM/CatBoost candidates.

Recommended next execution order after this inventory:

1. Freeze candidate-selection policy using saved tables only.
2. Revisit `orig_all6` first only if all four tracks must be finalized now,
   because it is the most rule-sensitive.
3. Otherwise continue with `expanded_gb3` and `expanded_all6`, because those are
   the active reporting direction and already have more stable saved evidence.

### Selection Policy For Next Tuning Pass

User-approved next-pass policy:

- primary ranking rule: `gate_additive`;
- sensitivity rule: `multiplicative`;
- validation gate: set from train-CV distributions for each track, not from
  held-out test;
- gap gate: set from train-CV distributions for each track, not from held-out
  test;
- train-accuracy minimum: use only as an underfitting guard, not as a way to
  reward memorization.

Default starting gates to review per track:

- validation gate: start near the lower bound of currently acceptable CV
  performance for that track, not from held-out test;
- gap gate: start from the range where previous runs stopped looking obviously
  overfit;

If `gate_additive` and `multiplicative` pick the same or near-identical
candidate, freeze `gate_additive` for interpretability and report
`multiplicative` as a sensitivity check. If they disagree, do not use the
held-out test to break the tie.

This policy is approved for the next tuning pass, but exact gate values still
need to be reviewed per track before launching new training.

Saved gate starting-point file:

- `reports/tuning_gate_starting_points.csv`
- `reports/tuning_gate_policy_shortlist.csv`
- `reports/tuning_gate_policy_shortlist.md`

Notes:

- These starting points were computed from saved train-CV candidate tables only.
- `expanded_gb3` and `expanded_all6` produce relatively strict gap suggestions.
- `orig_all6` produces a very loose gap suggestion from its saved distribution;
  review this manually before accepting it, because that track is already the
  most rule-sensitive and a loose gap gate may not reduce overfitting enough.
- Applying these gates to all saved candidates leaves only 3 passed candidates
  for `expanded_all6` and 5 for `orig_all6`, so those two tracks should be
  reviewed before launching broad training.

## Shared Tuning Policy For All Four Tracks

### Stage 0. Artifact and Leakage Audit

Before tuning each track:

1. Confirm the preprocessing artifact matches the intended dataset condition.
2. Confirm raw unit handling, filter range, site-wise scaling, and feature
   layout are the intended frozen choices.
3. Confirm train/test institution direction.
4. Confirm subject-wise grouping is used in all validation steps.
5. Confirm no selected feature, channel, band, threshold, or model choice was
   chosen from held-out test results.

Freeze-ready only if subject counts, label counts, train/test direction, unit
conversion, filter/scaling order, scaler fit scope, duplicate/repeated-recording
handling, and feature layout are recorded.

Stop and ask before changing preprocessing, labels, feature definitions, split
logic, metric definitions, thresholds, or clinical assumptions.

### Stage 1. Candidate Selection Rule Freeze

Use saved candidate tables first when available. Compare only train-CV-derived
fields:

- validation accuracy;
- train-validation gap;
- fold/seed stability when available;
- feature count/channel count/band count as a tie-breaker;
- model simplicity as a tie-breaker.

Candidate rules to compare:

- `additive_current`: current backward-compatible score.
- `gate_additive`: require minimum validation score, maximum gap, and optional
  minimum train score before applying additive score.
- `multiplicative`: require both validation and generalization to be strong by
  multiplying validation by gap/stability factors.
- Pareto/near-tie rule: shortlist high-validation candidates, then prefer lower
  gap and simpler settings inside a small tolerance region.

Recommended freeze rule unless results argue otherwise:

- Use `gate_additive` as the main ranking rule when reasonable gates can be set.
- Use `multiplicative` as a sensitivity analysis.
- If both pick the same or near-identical candidate, treat the choice as stable.
- If they disagree, inspect only train-CV behavior and prefer the candidate with
  lower gap and better seed/fold stability unless validation loss is clinically
  or practically large.

### Stage 2. Feature-Complexity Screening

Run feature-complexity choices before fine hyperparameter tuning, because model
regularization can hide feature-set problems.

For each track, use one-factor sweeps only as screening/diagnostic tools to
define a small set of plausible levels. Do not treat these one-factor winners as
the final pipeline if interactions are plausible.

1. Channel rule:
   - cumulative importance thresholds such as 50%, 60%, 70%, 80%;
   - elbow candidates, including early elbows, but mark extreme values such as
     very small channel counts as high biological-information-loss risk.
2. Band count:
   - manual clinically plausible choices such as 3/4/5;
   - elbow-derived choices;
   - avoid using held-out test to decide the count.
3. Adversarial channel-drop mode:
   - compare plausible drop modes such as drop4/drop5/drop6/drop7 when the
     institution classifier remains too strong;
   - avoid excessive drops that remove likely biological signal unless CV and
     domain review both support it.
4. Window/step:
   - avoid selecting very small steps solely because they create many segments;
   - prefer settings with good validation, smaller gap, and reasonable segment
     density.

Freeze a small candidate set, not a single final setting, before broad
hyperparameter fine tuning.

Stop before hyperparameter tuning if:

- the window/step winner mainly wins by creating many overlapping segments;
- channel selection chooses an extreme low-channel setting without biological
  review;
- adversarial drop count is chosen mainly from disease-CV improvement rather
  than domain-shift rationale;
- band count differs across near-tied candidates without a documented
  train-CV/clinical reason.

### Stage 2B. Constrained Pipeline-Level Inner-CV Search

After Stage 2 screening, evaluate a small pre-specified set of complete pipeline
combinations so interaction effects can be assessed without uncontrolled
parameter shopping.

Recommended structure:

- use subject-wise inner CV only;
- cap the search space before running it;
- keep each axis small:
  - 2-3 window/step candidates;
  - 2-3 adversarial drop levels;
  - 2-3 channel rules/counts;
  - 2-3 band counts;
  - 1-2 model-set/search-profile options;
- rank combinations using the frozen selection policy;
- record near-tie alternatives;
- do not use held-out test performance to break ties.

Freeze-ready only if:

- candidate axes and levels were listed before execution;
- total combination count is justified for the sample size and compute budget;
- the selected combination is stable or near-tied alternatives are documented;
- downstream hyperparameter tuning starts from this selected pipeline.

### Stage 3. Hyperparameter Fine Tuning

After Stage 1-2B are frozen for a track:

1. Start from the current best profile.
2. Adjust regularization in narrow bands rather than jumping between very strict
   and very loose ranges.
3. Tune one axis at a time when possible:
   - learning rate / estimator count or early stopping;
   - depth/leaves;
   - row/column subsampling;
   - L1/L2 or model-specific regularization;
   - class weighting only if approved and justified.
4. For all6 tracks, tune the added model families rather than forcing GB3-tuned
   assumptions onto RF/SVM/LogReg.
5. Keep the selection rule fixed while comparing parameter profiles.

#### Search-Space Adequacy Audit

Before accepting a hyperparameter profile as "tuned enough", run a train-CV-only
audit of whether the searched space gave each model family a fair chance.

This audit is especially important for all6 tracks because RF, SVM, LogReg, and
gradient boosting families can fail for different reasons under the same gates.

Required checks:

1. Candidate coverage:
   - confirm the number of candidates searched per model family;
   - confirm each model family has at least a few candidates near the accepted
     validation/gap region, or document why not.
2. Failure-mode table by model family:
   - fraction failing validation gate;
   - fraction failing gap gate;
   - fraction failing train-accuracy gate;
   - best validation accuracy;
   - minimum gap;
   - best selection score.
3. Boundary check:
   - inspect top candidates to see whether best values sit at the edge of the
     sampled parameter ranges;
   - if many best candidates are at boundaries, expand or shift that family
     search space before freezing.
4. Family-specific interpretation:
   - gap failures suggest overfitting or overly flexible ranges;
   - validation failures suggest underpowered ranges or a weak family for the
     current feature representation;
   - train-accuracy failures suggest underfitting or excessive regularization.
5. Minimum ensemble-pool health:
   - fewer than 3 passing candidates means the track is not freeze-ready;
   - a multi-family all6 track should not be described as a true all-family
     ensemble if only one family survives.

Stop search-space tuning only when one of these is true:

- At least 2-3 relevant families have viable candidates and repeated narrow
  sweeps no longer improve train-CV stability by about 0.5-1.0 percentage
  point; or
- One family remains dominant after a documented fair search-space audit; or
- A model family is excluded from the reportable ensemble with an explicit
  train-CV-based reason, not because its search range was never checked.

Suggested stop criteria for each track:

- Best candidate improves frozen train-CV selection score by less than about
  0.5-1.0 percentage point across a narrow sweep; or
- validation improvement comes with a clearly unacceptable gap increase; or
- seed stability does not improve; or
- two consecutive controlled sweeps do not change the chosen candidate class or
  validation range meaningfully.

### Stage 4. Ensemble Rule Freeze

Only after feature and hyperparameter settings are fixed:

- compare small ensemble sizes such as 3, 5, 7;
- decide whether to cap per model type;
- for all6, do not force one model from each family unless it wins under the
  same selection rule;
- prefer smaller ensembles when validation is near-tied and stability is not
  worse.
- if fewer than three candidates pass gates, mark the track as not freeze-ready;
- if a nominal all6 ensemble collapses to one family, report it as a selected
  single-family/all-model-pool outcome unless a fair search-space audit supports
  broader family exclusion.

### Stage 4B. Ablation Of The Selected Pipeline

After the final pipeline is selected by constrained inner-CV search, run an
ablation plan to explain the contribution of each component.

Recommended ablations:

- selected pipeline vs simple baseline;
- selected pipeline vs no adversarial drop;
- selected channel/band set vs all available channels/bands when feasible;
- selected window/step vs near-tie alternative;
- selected ensemble vs best single model.

Ablation is explanatory. Do not use ablation results after held-out testing to
reselect the final pipeline.

### Stage 5. Seed Stability and Final Freeze

For each track:

1. Run 3-5 seeds when compute budget allows.
2. Record mean, minimum, and standard deviation of subject-wise CV metrics.
3. Freeze:
   - preprocessing artifact;
   - adversarial drop mode;
   - band rule/count;
   - channel rule/count;
   - window/step;
   - candidate selection rule;
   - hyperparameter profile;
   - ensemble rule.
4. Record the CV-selected threshold before held-out testing.
5. Only then run held-out test for final reporting.

### Stage 6. Cross-Track Comparison

After all four tracks are frozen:

- compare validation first, held-out test second;
- separate dataset effect from model-set effect:
  - original GB3 vs original all6 estimates model-set effect on original data;
  - expanded GB3 vs expanded all6 estimates model-set effect on expanded data;
  - original GB3 vs expanded GB3 estimates dataset effect under GB3;
  - original all6 vs expanded all6 estimates dataset effect under all6.
- Do not reinterpret tuning choices after seeing final held-out test results.

## Literature-Informed Plan

### Batch T1. Freeze A Safer Candidate Selection Rule

Goal: compare selection-score rules using train-CV only.

Candidate rules:

- Existing additive score.
- Gate + additive score:
  - discard candidates with validation below a minimum;
  - discard candidates with gap above a maximum;
  - discard candidates with train accuracy below a minimum.
- Multiplicative score:
  - `score = val_acc * gap_factor * stability_factor * complexity_factor`.
- Pareto-style shortlist:
  - maximize validation accuracy;
  - minimize train-validation gap;
  - minimize fold/seed variance when available;
  - prefer simpler feature/model settings within a near-tie region.

Suggested first implementation:

1. Add rule options without changing defaults.
2. Re-score already saved candidate tables where possible.
3. Compare top candidates by validation accuracy, gap, selected model family,
   feature count, and stability.
4. Do not inspect held-out test results while choosing the rule.

### Batch T2. Search-Space Adequacy Before Fine Regularization

Goal: verify that the current model-family search spaces are not causing
artificial RF/CatBoost/LGBM/XGB/SVM/LogReg dominance or collapse.

Only after T1:

- Build the model-family failure-mode table from saved candidate scores.
- Check candidate coverage and parameter-boundary behavior by family.
- For all6 tracks, review RF/SVM/LogReg ranges separately from GB3 ranges.
- Decide whether a family-specific search-space adjustment is needed before
  running more expensive tuning.
- Do not use held-out test performance for this diagnosis.

### Batch T3. Fine Regularization After Search-Space Audit

Goal: reduce underfit/overfit oscillation with a narrow parameter-profile sweep.

Only after T1-T2:

- Tune gap/regularization around the currently best profile.
- Keep `n_candidates`, seed, drop mode, channel rule, band count, window/step,
  and model set fixed unless explicitly testing one of those factors.
- Compare using the frozen T1 rule.

### Batch T4. Seed Stability

Goal: check whether the selected candidate is stable.

- Run 3-5 seeds or reuse saved seed runs.
- Report mean, minimum, and standard deviation of subject-wise CV metrics.
- Prefer a slightly lower mean if minimum/variance is better.

### Batch T5. Final Freeze

Only after T1-T4:

- Freeze selection rule.
- Freeze hyperparameter profile.
- Freeze ensemble size/cap rule.
- Then run or report held-out test once.

## Proposed First Action

Implement a read-only/saved-output rescoring utility or extend existing candidate
evaluation code so that candidate tables can be ranked by:

- `additive_current`
- `gate_additive`
- `multiplicative`

Use train-CV fields only. If saved candidate tables lack fold-level variance,
start with validation accuracy, train-validation gap, feature count, and segment
density where available.

Status:

- Added candidate-selection rule options to candidate evaluation:
  - `additive_current`
  - `gate_additive`
  - `multiplicative`
- Preserved `additive_current` as the default for backward-compatible behavior.
- Added `scripts/rescore_candidate_scores.py` for read-only rescoring of saved
  `step4_candidate_scores_*.csv` files without retraining.
- Initial saved-output check on expanded `recdrop6_gb3_k4_chcum60_n25_seed42_ens3`:
  - `multiplicative` and `gate_additive` both kept `LGBM rank 18` as the top candidate;
  - multiplicative scoring slightly reordered candidates with similar validation accuracy by preferring smaller train-validation gaps;
  - no held-out test result was used in this rescoring.

Generated exploratory rescoring files:

- `reports/tuning_rescore_recdrop6_gb3_chcum60_multiplicative.csv`
- `reports/tuning_rescore_recdrop6_gb3_chcum60_gate_additive.csv`

## Open Decisions

- Exact validation minimum for the gate.
- Exact maximum allowed gap.
- Whether train accuracy minimum should be absolute or relative to validation.
- Whether model simplicity/feature count should be a gate or a tie-breaker.
- Whether seed stability should be required before or after narrowing the
  parameter profile.
- Whether original-track strict-gate ensemble collapse is acceptable or should
  trigger a controlled gate-relaxation pass before report figure regeneration.

## 2026-06-02 Four-Track Train-CV Freeze Snapshot

Detailed summary: `reports/four_track_train_cv_freeze_summary.md`

All reruns below skipped the held-out final test.

| Track | Dataset | Model set | Config | Channels | Bands | Threshold | Seed 42 CV | Seed 123 CV | Note |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `expanded_gb3` | Expanded Iowa/UI train, Jim/UNM held-out | GB3 | `w60_s45` | 10 | 3 | 1 | 0.7958 | 0.7958 | Stable compact GB3 ensemble |
| `expanded_all6` | Expanded Iowa/UI train, Jim/UNM held-out | all6 | `w40_s10` | 23 | 4 | 3 | 0.8163 | 0.8063 | Stable all-model pool, RF/XGB/CatBoost dominant |
| `orig_gb3` | Original/paper-like | GB3 | `w60_s15` | 31 | 3 | 1 | 0.7600 | 0.7764 | Seed 123 collapsed to CatBoost only |
| `orig_all6` | Original/paper-like | all6 | `w60_s30` | 34 | 3 | 1 | 0.7764 | 0.7782 | Both seeds collapsed to RF only |

Next controlled step:

1. Original all6 gate sensitivity was run with upstream choices fixed.
2. `candidate_max_gap=0.16` improved seed 42 but remained mostly RF-only.
3. `candidate_max_gap=0.18` selected `RF|RF|RF|RF|CatBoost|RF` in both seeds,
   with train-CV accuracy 0.7945 for both seed 42 and seed 123.
4. Next, inspect model-family search-space limits before accepting the RF-
   dominant original all6 candidate as final.

Original all6 gate sensitivity:

| Gate | Seed 42 CV | Seed 123 CV | Seed 42 models | Seed 123 models |
| --- | ---: | ---: | --- | --- |
| gap <= 0.14 | 0.7764 | 0.7782 | `RF` | `RF` |
| gap <= 0.16 | 0.7945 | 0.7764 | `RF|RF|RF|RF` | `RF|RF|RF|RF|CatBoost` |
| gap <= 0.18 | 0.7945 | 0.7945 | `RF|RF|RF|RF|CatBoost|RF` | `RF|RF|RF|RF|CatBoost|RF` |
