# Decision Log

This log records human-controlled clinical/research decisions. If uncertain, keep the item under Open Decisions.

## Decisions

### 2026-06-10

- **Decision:** Replace the legacy `all6` final-comparison plan with three model-pool tracks per dataset condition: `GB3`, `ClassicalML`, and `FullConventional`.
- **Reason:** The previous all6 pool was partly ad hoc and omitted common small-sample tabular baselines; adding a classical-only track improves interpretability and methodological defensibility.
- **Owner:** User
- **Impact:** The final experiment and figure plan changes from four tracks to six tracks and from `(2 + 2 + 1) x 2` figures to `(2 + 2 + 2 + 1) x 2`.
- **Status:** Superseded the same day by the model-wise pipeline decision below.

### 2026-06-10

- **Decision:** Use model-wise pipeline selection for the final comparison.
- **Reason:** Grouping models before window/channel/band selection can force
  different classifiers to inherit feature settings optimized for other model
  families. A model-wise design is more defensible for handcrafted Hjorth
  tabular features.
- **Owner:** User
- **Impact:** Each pre-specified classifier should select window/step,
  channel rule/count, band count, hyperparameters, and optional within-model
  ensemble inside subject-wise train-CV before final per-model ranking.
- **Status:** Active

### 2026-06-10

- **Decision:** Do not pursue capped/diversity ensemble sensitivity for now.
- **Reason:** Model-family caps are not a standard primary ensemble-selection rule and add an arbitrary constraint without strong external justification.
- **Owner:** User
- **Impact:** Broad model-pool comparisons should use no-cap selection unless a capped/diversity analysis is explicitly re-approved.
- **Status:** Active

### 2026-06-10

- **Decision:** Include ExtraTrees in the primary model-wise candidate list.
- **Reason:** ExtraTrees is a standard randomized tree-ensemble comparator in tabular ML toolkits/benchmarks and can be interpreted with RF as the bagged/randomized tree family.
- **Owner:** User/Codex
- **Impact:** The revised primary model-wise list has ten classifiers: LogReg, shrinkage LDA, GaussianNB, KNN, SVM, RF, ExtraTrees, LGBM, XGBoost, and CatBoost.
- **Status:** Active

### 2026-06-10

- **Decision:** Use bounded train-CV feature-setting grids for KNN/GaussianNB instead of native feature-importance extraction.
- **Reason:** These models are useful small-sample baselines but do not expose stable native channel/band importance in the current pipeline.
- **Owner:** User/Codex
- **Impact:** KNN/GaussianNB can participate in model-wise selection without adding permutation importance as a new feature-selection method.
- **Status:** Active

### 2026-06-10

- **Decision:** Run cross-model ensemble only as secondary/sensitivity after per-model candidates are frozen.
- **Reason:** Per-model ranking should remain the primary result; cross-model ensembling can test whether combining frozen per-model candidates improves robustness.
- **Owner:** User
- **Impact:** Cross-model ensemble must not influence upstream per-model feature or hyperparameter selection.
- **Status:** Active

### 2026-05-30

- **Decision:** Use binary PD vs healthy control classification as the primary task.
- **Reason:** This is the stated project target and matches the referenced EEG PD classifier workflow.
- **Owner:** User
- **Impact:** Defines outcome structure, metrics, and classifier framing.
- **Status:** Active

### 2026-05-30

- **Decision:** Use subject-level validation and held-out institution testing.
- **Reason:** EEG windows from the same subject are correlated; segment-level random splits would leak subject identity.
- **Owner:** User/Codex
- **Impact:** All CV and final reporting must aggregate/evaluate at subject level.
- **Status:** Active

### 2026-05-30

- **Decision:** Use 0.3-30 Hz preprocessing and 0-30 Hz 2 Hz bands for paper-faithful experiments.
- **Reason:** The project is trying to align more closely with the referenced paper and avoid the previous 30-40 Hz ambiguity.
- **Owner:** User
- **Impact:** Feature DBs and band importance are tied to this range.
- **Status:** Active unless changed by user

### 2026-05-30

- **Decision:** Convert BrainVision/MNE data from volts to microvolts for mixed-source raw-scale consistency.
- **Reason:** BrainVision headers declare microvolt units, while MNE `get_data()` returns volts; UNM/Jim `.mat` values are microvolt-scale.
- **Owner:** Codex, with user approval to check and proceed
- **Impact:** Expanded payload was rebuilt as `expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl`.
- **Status:** Active

### 2026-05-30

- **Decision:** Use recursive one-by-one greedy adversarial channel removal for reportable channel-drop ordering.
- **Reason:** It matches the earlier notebook logic and is methodologically cleaner than dropping top-k batches.
- **Owner:** User
- **Impact:** Expanded recursive drop order is `[42, 43, 44, 52, 46, 45, 36]`.
- **Status:** Superseded for the primary pipeline by the 2026-06-09 no-channel-drop primary harmonization decision; recdrop may remain exploratory sensitivity/diagnostic only.

### 2026-05-30

- **Decision:** Tentatively use `ens6_nocap_majority` as the paper-like/original split all-model-pool candidate.
- **Reason:** Ensemble size and model-family repetition were compared using subject-wise cross-validation over saved all-model candidates. The `ens6_nocap_majority` setting avoids artificially forcing one model from each family and had the highest mean CV accuracy tied with `ens7_cap2` across the two checked seeds, with lower mean CV standard deviation.
- **Owner:** User/Codex
- **Impact:** Figure 5 and the Word report now use this all-model-pool candidate instead of the earlier all-six-one-each setting.
- **Status:** Tentative; additional seeds or `n30` repeats would make the stability claim stronger.

### 2026-05-30

- **Decision:** Freeze the expanded split GB3 candidate as recursive `drop6`, `chcum60`, `band_k=4`, `w60_s45`, current parameter profile, `n_candidates=25`, seed 42, `early=45`, and `ens_num=3`.
- **Reason:** This setting balanced subject-wise CV performance, low train-validation gap, compact model-family ensemble, and held-out site performance without selecting directly on the test set.
- **Owner:** User
- **Impact:** This is the GB3 candidate for expanded split report Figures 6, 7, and 10.
- **Status:** Superseded for the primary pipeline by later train-CV-only and no-channel-drop policy resets; retain only as historical exploratory context.

### 2026-05-30

- **Decision:** For the expanded split all-model comparison, recompute window/step, channel, and band selection using the all-model family rather than reusing GB3-selected features.
- **Reason:** Reusing GB3-selected conditions would disadvantage the added RF/SVM/LogReg models and would be a controlled ablation rather than the main all-model comparison.
- **Owner:** User
- **Impact:** All-model expanded split selected `w40_s10`, 23 channels, and bands `6-8Hz`, `8-10Hz`, `2-4Hz`, `4-6Hz`.
- **Status:** Active

### 2026-05-30

- **Decision:** Use `all6_regularized ens6` as the expanded split all-model stability-selected candidate.
- **Reason:** The 4-member all-model variant had higher internal CV accuracy, but the 6-member all-model ensemble had better held-out-site accuracy and PD recall while retaining higher CV accuracy than the frozen GB3 ensemble.
- **Owner:** User/Codex
- **Impact:** This is the all-model row for expanded split Figure 10.
- **Status:** Superseded for the primary pipeline by later train-CV-only and no-channel-drop policy resets; retain only as historical exploratory context.

### 2026-06-01

- **Decision:** Move report/document polishing to a separate ChatGPT editing flow using a Word draft, figure captions, and a document-editing handoff.
- **Reason:** The current Codex session/context was near its limit, and document editing can proceed from prepared artifacts without running additional experiments.
- **Owner:** User
- **Impact:** Continue from `reports/eeg_pd_figures_methods.docx`, `reports/report_figures/figure_captions.md`, and `reports/document_editing_handoff.md`.
- **Status:** Active

### 2026-06-02

- **Decision:** Use `gate_additive` as the primary candidate-selection rule and `multiplicative` as a sensitivity check for the next tuning pass.
- **Reason:** Threshold/gate-based selection is common in small-sample EEG/clinical ML feature/model selection, and this policy makes validation performance, train-validation gap, and underfitting guards explicit without using the held-out test set.
- **Owner:** User
- **Impact:** The four tuning tracks should use the same selection policy while allowing track-specific window/step, channel, band, hyperparameter, and ensemble choices.
- **Status:** Active for next tuning pass; exact gate values still need train-CV-only review per track.

### 2026-06-02

- **Decision:** Provisionally freeze expanded split GB3 as recursive `drop6`, top 10 channels, `band_k=3`, `w60_s45`, current parameter profile, `n_candidates=25`, seed 42, `early=45`, `ens_num=3`, and `gate_additive` gates of validation >= 0.76, gap <= 0.12, train >= 0.84.
- **Reason:** Balanced rescoring excluded extreme 3-channel candidates as likely underfit/biological-information-loss risks while preserving a compact 10-channel candidate. The train-only rerun produced ensemble CV accuracy 0.7958, best candidate validation accuracy 0.8163, and best candidate gap 0.0995 without using the held-out final test.
- **Owner:** User
- **Impact:** Historical exploratory expanded GB3 baseline for the old drop-based branch. Held-out test remained unused for this provisional freeze.
- **Status:** Superseded for the primary pipeline by the 2026-06-09 no-channel-drop primary harmonization decision; retain as exploratory drop-based sensitivity only.

### 2026-06-02

- **Decision:** Provisionally freeze expanded split all6 as recursive `drop6`, `w40_s10`, cumulative 0.60 channel selection, `band_k=4`, `all6_regularized`, `n_candidates=25`, `early=45`, `ens_num=6`, no model-family cap, and final threshold 3 PD votes.
- **Reason:** The all6 pipeline recomputed upstream choices with all six model families rather than reusing GB3-selected features. Threshold 3 was selected from train-CV threshold analysis before held-out test use. Seed 42 and seed 123 both selected the same upstream feature settings and threshold, with ensemble CV accuracies 0.8163 and 0.8063.
- **Owner:** User
- **Impact:** This is the current expanded all6 comparator for figure/report regeneration. The ensemble is RF/XGB/CatBoost-dominant under an unconstrained all-model pool and should be described that way.
- **Status:** Superseded for the primary pipeline by the 2026-06-09 no-channel-drop primary harmonization decision; retain as exploratory drop-based sensitivity only.

### 2026-06-02

- **Decision:** Provisionally freeze original/paper-like GB3 as `drop7`, `w60_s15`, 31 selected channels, `band_k=3`, current parameter profile, `n_candidates=25`, `early=45`, `ens_num=3`, and final threshold 1 from train-CV.
- **Reason:** The same `gate_additive` train-CV-only policy was applied to the original GB3 track. Seed 42 and seed 123 produced CV accuracies of 0.7600 and 0.7764, respectively, without held-out test use.
- **Owner:** User/Codex
- **Impact:** Historical exploratory original GB3 candidate for the old drop-based branch; seed 123 collapsed to a single CatBoost model under strict gates.
- **Status:** Superseded for the primary pipeline by the 2026-06-09 no-channel-drop primary harmonization decision; retain as exploratory drop-based sensitivity only.

### 2026-06-02

- **Decision:** Provisionally freeze original/paper-like all6 as `drop7`, `w60_s30`, 34 selected channels, `band_k=3`, `all6_regularized`, `n_candidates=25`, `early=45`, no model-family cap, and final threshold 1 from train-CV.
- **Reason:** The same `gate_additive` train-CV-only policy was applied to the original all6 track. Seed 42 and seed 123 produced CV accuracies of 0.7764 and 0.7782, respectively, without held-out test use.
- **Owner:** User/Codex
- **Impact:** Historical exploratory original all6 candidate for the old drop-based branch; both checked seeds collapsed to RF only under strict gates.
- **Status:** Superseded for the primary pipeline by the 2026-06-09 no-channel-drop primary harmonization decision; retain as exploratory drop-based sensitivity only.

## Open Decisions

### 2026-05-30

- **Decision:** Primary metric priority.
- **Reason:** Accuracy, PD sensitivity, specificity, and balanced reporting favor different candidates.
- **Owner:** User
- **Impact:** Determines model selection and final threshold rationale.
- **Status:** Open

### 2026-05-30

- **Decision:** Final threshold choice.
- **Reason:** Threshold affects PD sensitivity/specificity tradeoff and must not be tuned on held-out test.
- **Owner:** User
- **Impact:** Determines final reportable confusion matrix and performance claims.
- **Status:** Open

### 2026-06-02

- **Decision:** Whether to accept original-track strict-gate ensemble collapse or approve a controlled gate-relaxation pass.
- **Reason:** Original GB3 seed 123 and original all6 seeds 42/123 select a single model under the current gates. This may be conservative, but it weakens claims about ensemble behavior.
- **Owner:** User
- **Impact:** Historical decision point from the old drop-based branch; superseded by the front-of-pipeline/no-drop reset.
- **Status:** Superseded by gap-sensitivity diagnostic; see the next open decision.

### 2026-06-02

- **Decision:** Whether to accept original all6 `candidate_max_gap=0.18` as the provisional all6 gate setting or continue into model-family search-space tuning.
- **Reason:** Relaxing the original all6 gap gate from 0.14 to 0.18 avoided one-model collapse and selected `RF|RF|RF|RF|CatBoost|RF` for both seeds 42 and 123, with train-CV accuracy 0.7945 in both runs. However, the candidate remains RF-dominant and SVM/LogReg/LGBM/XGB still do not contribute.
- **Owner:** User
- **Impact:** Determines whether original all6 can proceed to figure regeneration or needs one more controlled search-space diagnostic.
- **Status:** Superseded by the front-of-pipeline rewind decision.

### 2026-06-02

- **Decision:** Rewind tuning from the front of the pipeline using literature-aligned checkpoints before accepting any downstream candidate as final.
- **Reason:** Downstream gate/search-space instability showed that patching later-stage parameters can look like unsupported parameter shopping. A front-to-back checkpoint policy better matches clinical ML and EEG leakage-control expectations.
- **Owner:** User
- **Impact:** Recorded prior downstream candidates and development-stage choices are exploratory until reproduced under the new checkpoint policy. Unsaved Colab-era trials should not be cited as stored results. Next work should start from artifact/leakage/baseline/window/drop/channel/band stage locks before model-family search-space tuning.
- **Status:** Proposed; awaiting user approval to execute as the next tuning protocol.

### 2026-06-02

- **Decision:** Use a constrained pipeline-level inner-CV search after one-factor screening, rather than final one-factor-at-a-time tuning.
- **Reason:** Window/step, adversarial channel removal, channel selection, band selection, and model family may interact. A small pre-specified factorial search is more defensible than ad hoc downstream tuning while avoiding an uncontrolled full-grid/AutoML search.
- **Owner:** User
- **Impact:** Final pipeline selection should be based on pre-specified subject-wise inner-CV combinations, followed by ablation for explanation only.
- **Status:** Approved

### 2026-06-02

- **Decision:** Report accuracy/balanced subject-level performance together with PD recall/sensitivity, HC recall/specificity, F1, and CV variability.
- **Reason:** EEG diagnostic ML studies commonly report accuracy with sensitivity and specificity; accuracy alone is not sufficient for a clinical binary classifier.
- **Owner:** User
- **Impact:** Model selection and final reporting should not optimize or present accuracy alone.
- **Status:** Approved; exact metric ordering still to be finalized before expensive tuning.

### 2026-06-02

- **Decision:** Treat robust site-wise scaling as a fixed harmonization step for the rewind protocol, while treating the upper frequency cutoff as a candidate/sensitivity axis.
- **Reason:** Site-wise scaling is methodologically more defensible for cross-site EEG feature comparison than no scaling or subject-wise scaling, but the development history included exploratory preprocessing changes after viewing test performance. The final rewind protocol should therefore fix harmonization before model selection and label earlier development-stage choices and remaining artifacts as exploratory. The 0.3-30 Hz / 0-30 Hz condition remains paper-faithful, but upper cutoff choices vary across EEG studies and should not be silently fixed from earlier development history.
- **Owner:** User
- **Historical impact:** At the time, Methods text was expected to describe
  robust site-wise scaling as pre-specified harmonization for the rewind
  protocol. This is no longer the active primary policy after the 2026-06-13
  scaling diagnostic update.
- **Status:** Superseded by the 2026-06-13 scaling diagnostic/policy update.
  Current active policy treats existing site-wise scaled artifacts as
  transductive sensitivity and requires train-fitted robust-scaling artifacts
  before formal primary model-wise training.

### 2026-06-02

- **Decision:** Start the formal rewind experiment with `expanded_gb3`, using subject-level balanced accuracy as the primary model-selection metric and 0.3-40 Hz as the single approved frequency sensitivity candidate.
- **Reason:** Balanced accuracy directly averages PD sensitivity and HC specificity, reducing the chance that one class dominates selection. The 0.3-30 Hz condition remains paper-faithful, while one 0.3-40 Hz sensitivity arm checks whether the upper cutoff materially changes train-CV conclusions without reverting to the earlier 60 Hz exploratory route.
- **Owner:** User
- **Impact:** Stage A artifact/leakage audit starts from `expanded_gb3`. Report tables should still include accuracy, PD sensitivity, HC specificity, F1, CV variability, and train-validation gap. The 0.3-40 Hz artifact must be built before that sensitivity arm can be compared.
- **Status:** Approved

### 2026-06-02

- **Decision:** Cap the constrained pipeline search budget.
- **Reason:** The sample size is small, so the search must remain pre-specified and limited to avoid unsupported parameter shopping.
- **Owner:** User
- **Impact:** Initial pass should target no more than 36 combinations per track; expanded/all6 tracks may use up to 72 pre-specified combinations if compute permits.
- **Status:** Approved

### 2026-06-09

- **Decision:** Use bounded train-CV candidate rules for exact channel threshold, band count, gates, and ensemble size rather than claiming universal EEG standards.
- **Reason:** EEG-specific exact thresholds are not standardized. Broader biomedical feature-selection, clinical ML reporting, and HPO literature support pre-specified bounded candidates, train-CV-only selection, stability/near-tie checks, and transparent caveats rather than post-hoc threshold claims.
- **Owner:** User
- **Impact:** Channel thresholds should be treated as bounded candidates such as cumulative 0.60/0.80 plus elbow diagnostics; band counts as bounded top-k candidates such as 3/4; gates as project-specific overfit/underfit guards; ensemble sizes as pre-specified small candidates with simpler near-tied models preferred.
- **Status:** Approved

### 2026-06-09

- **Decision:** Run GBDT-only `bounded_mild` search-space sensitivity as the next controlled train-CV experiment.
- **Reason:** The prior n=50 sensitivity varied search budget only. Broader HPO literature indicates that search-space adequacy is a separate design issue, especially for tunable model families such as GBDT. The `bounded_mild` profile is documented before result review and keeps all non-search-space factors fixed.
- **Owner:** User
- **Impact:** Next run changes only `param_profile` for GB3 provisional winner settings. Held-out final test remains skipped.
- **Status:** Superseded by the 2026-06-09 no-channel-drop primary harmonization decision; rerun only after no-drop primary artifacts/settings are identified.

### 2026-06-02

- **Decision:** Keep all four report tracks: `orig_gb3`, `orig_all6`, `expanded_gb3`, and `expanded_all6`.
- **Reason:** Original tracks support paper-like comparison, while expanded tracks evaluate the larger/newer data condition. They should be reported as distinct cohort/split conditions.
- **Owner:** User
- **Impact:** The report must not treat original and expanded results as interchangeable.
- **Status:** Approved

### 2026-06-02

- **Decision:** Continue recursive one-by-one adversarial channel removal and evaluate drop candidates using domain-shift reduction, train-CV stability, and biological signal-loss risk.
- **Reason:** Recursive removal matches the current method and is more defensible than batch deletion. Biological signal-loss review should be framed as a pre-specified signal-preservation criterion, not a post-test justification.
- **Owner:** User
- **Impact:** Drop selection should be documented before disease-model tuning and before final held-out testing.
- **Status:** Superseded for the primary pipeline by the 2026-06-09 no-channel-drop primary harmonization decision; recdrop may remain exploratory sensitivity/diagnostic only.

### 2026-06-09

- **Decision:** Move adversarial recursive channel drop out of the primary pipeline.
- **Reason:** Standardization + harmonization + site-aware validation is more mainstream for small multi-site biomedical data. EEG channels carry spatial biological signal, so removing site-discriminative channels risks deleting disease-relevant or physiologic information. Adversarial validation remains useful as a domain-shift diagnostic, but channel removal should be exploratory sensitivity only.
- **Owner:** User
- **Impact:** Primary experiments should use no-channel-drop artifacts/settings with unit alignment, fixed filtering, site/input-space harmonization, subject-wise train-CV, and held-out-site validation. Any recdrop results should be labeled exploratory sensitivity or domain-shift diagnostic.
- **Status:** Approved

### 2026-06-13

- **Decision:** Promote `robust_window_qc_standard` to the primary artifact-QC branch.
- **Reason:** The branch was pre-specified from the evidence-expanded artifact-QC policy as the central leakage-safe, channel-wise train-derived threshold candidate. The minimal/no-extra-QC, mild, and strict branches remain available as sensitivity or diagnostic comparisons.
- **Owner:** User
- **Impact:** The next formal preprocessing rebuild should use `robust_window_qc_standard` as the primary QC setting before model-wise train-CV. Held-out test data must remain blind to QC threshold fitting, scaler fitting, feature selection, model selection, and hyperparameter tuning.
- **Status:** Superseded / under retention-feasibility review as of 2026-06-14

### 2026-06-14

- **Decision:** Put the exact `robust_window_qc_standard` constants under pre-model retention-feasibility review.
- **Reason:** Formal SOS feature rebuilds using `robust_window_qc_standard` produced at least one zero-retained subject in every checked feature DB/configuration. The threshold family remains literature-grounded, but exact constants are bounded candidates rather than EEG standards.
- **Owner:** User / Codex
- **Impact:** Do not proceed to model-wise training on standard-QC feature DBs until the user approves either QC-failed subject handling, a milder pre-specified QC branch, or another leakage-safe preprocessing policy. Compare standard and mild using QC retention diagnostics only, not held-out classifier performance.
- **Status:** Needs user input

### 2026-06-14 — Artifact-QC retention ladder

- **Decision:** Use an ordered pre-model retention-feasibility ladder for artifact QC: `robust_window_qc_standard` -> `robust_window_qc_mild` -> `robust_window_qc_retention_rescue` -> `minimal_no_extra_rejection`.
- **Reason:** EEG methods literature supports bounded, data-specific artifact threshold selection but does not provide universal constants for this EEG-Hjorth-PD setting. A small ordered ladder with a stop rule is more defensible than ad hoc loosening or a large unconstrained performance-tuned grid.
- **Owner:** User / Codex
- **Impact:** QC looseness is selected before model training using retained-window diagnostics only. Stop at the first branch with zero training subjects having zero retained windows and acceptable group/site retention balance. Held-out classifier performance cannot be used to select the QC branch.
- **Status:** Approved

### 2026-05-30

- **Decision:** Final clinical claim strength.
- **Reason:** External held-out performance is modest and domain shift remains.
- **Owner:** User
- **Impact:** Determines report wording and limitations.
- **Status:** Superseded by the closed 2026-06-28 report package wording; reopen only in a new manuscript/report phase.

### 2026-06-28

- **Decision:** Close the current EEG-Hjorth-PD report package.
- **Reason:** User requested that this project be wrapped up here, with markdown/memory files cleaned enough for future understanding and no refactoring or additional training.
- **Owner:** User
- **Impact:** The final Word report, EPS figures, final held-out result table, and reference-paper alignment audit are the final artifacts for this phase. Future tuning, new final-test targets, new feature representations, GSP extensions, or manuscript-scope changes require a new approved phase.
- **Status:** Approved
