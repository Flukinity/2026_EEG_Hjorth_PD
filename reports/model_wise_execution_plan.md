# Model-Wise Execution Plan

Last updated: 2026-06-13

This plan describes how to run the revised model-wise train-CV experiments.
It is not approval to run the held-out final test.

HPO budget, ensemble-size, and search-space policy are defined in
`reports/hpo_ensemble_search_space_policy.md`. If the two documents disagree,
pause before training and update the execution plan.

## Primary Dataset Conditions

Status after scaling diagnostics and QC-retention stop-rule review:

- The payloads and feature DBs listed below are existing site-wise-scaled
  artifacts. They are retained as transductive sensitivity/provenance inputs,
  not formal primary inputs.
- Formal primary model-wise runs require train-fitted robust-scaling payloads
  and QC-retention-feasible feature DBs built from those payloads.
- Do not start formal model-wise train-CV until the script-alignment checklist
  passes and the user confirms restart.
- Train-fitted payload builder:
  `scripts/rebuild_trainfit_scaling_payload.py`.
  - Supports `--dataset original|expanded`.
  - Supports `--scaler-scope global|channel`.
  - Refuses to overwrite existing outputs unless `--overwrite` is passed.
  - Saves `scaling_protocol`, `scaling_scope`, and
    `scaler_fit_provenance` metadata in the payload.
- Approved preprocessing candidates:
  - train-fitted global robust scaling;
  - train-fitted channel-wise robust scaling.
- Required pre-scaling diagnostic:
  - record train/test `filtered_unscaled` distribution summaries during payload
    rebuild;
  - use this to check whether microvolt unit alignment plus fixed filtering
    leaves severe residual site shift before formal feature extraction.
- Artifact-QC branch selection:
  - use the pre-specified retention ladder, not classifier performance:
    `robust_window_qc_standard` -> `robust_window_qc_mild` ->
    `robust_window_qc_retention_rescue` -> `minimal_no_extra_rejection`;
  - thresholds are fitted on train windows only and applied unchanged to train
    and held-out test windows;
  - the same retained-window mask is applied across all 2-Hz bands for the same
    window/step config;
  - current stop-rule result: paper/original uses mild QC; expanded uses
    retention-rescue QC after label-blind catastrophic QC-failed exclusion.

1. `original`
   - Current transductive/site-wise payload:
     `data/processed/paper_raw_standardized_data_0p3_30.pkl`
   - Current transductive/site-wise features:
     `data/processed/unified_features_cut_bands_0p3_30hz_0_30hz.pkl`
   - Candidate train-fitted payload paths:
     - `data/processed/paper_raw_trainfit_global_0p3_30.pkl`
     - `data/processed/paper_raw_trainfit_channel_0p3_30.pkl`
   - Current formal feature DBs:
     - `data/processed/unified_features_cut_bands_paper_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl`
     - `data/processed/unified_features_cut_bands_paper_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl`
   - Selected retention-feasible config for current formal rerun: `w20_s5`.
   - GNB/KNN feature settings:
     - `data/processed/modelwise_feature_settings_paper_global_qc_w20_s5_all_all.csv`
     - `data/processed/modelwise_feature_settings_paper_channel_qc_w20_s5_all_all.csv`

2. `expanded`
   - Current transductive/site-wise payload:
     `data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl`
   - Current transductive/site-wise features:
     `data/processed/unified_features_cut_bands_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz.pkl`
   - Candidate train-fitted payload paths:
     - `data/processed/expanded_iowa_train_jim_test_raw_trainfit_global_0p3_30_uv_aligned.pkl`
     - `data/processed/expanded_iowa_train_jim_test_raw_trainfit_channel_0p3_30_uv_aligned.pkl`
   - Current formal QC-failed-excluded payloads:
     - `data/processed/expanded_iowa_train_jim_test_raw_trainfit_global_0p3_30_uv_aligned_qcfail_excluded.pkl`
     - `data/processed/expanded_iowa_train_jim_test_raw_trainfit_channel_0p3_30_uv_aligned_qcfail_excluded.pkl`
   - Current formal feature DBs:
     - `data/processed/unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_rescueqc_sos_qcfail_excluded.pkl`
     - `data/processed/unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_rescueqc_sos_qcfail_excluded.pkl`
   - Selected retention-feasible config for current formal rerun: `w20_s5`.
   - GNB/KNN feature settings:
     - `data/processed/modelwise_feature_settings_expanded_global_qc_w20_s5_all_all.csv`
     - `data/processed/modelwise_feature_settings_expanded_channel_qc_w20_s5_all_all.csv`

## Model Groups By Runner

### Native-Importance-Compatible Path

Use `scripts/run_model_wise_no_drop_grid.py`.

Models:

- `LogReg`
- `LDA`
- `SVM`
- `RF`
- `ExtraTrees`
- `LGBM`
- `XGB`
- `CatBoost`

This path uses the existing native feature-importance channel/band selection
inside the no-channel-drop primary pipeline. For the current QC-retention
rerun, use the stop-rule-selected `w20_s5` config. Do not use `auto` until
zero-window handling is integrated into the upstream window/step search.

### Explicit All-Feature Grid Path

Use `scripts/run_model_wise_feature_grid.py`.

Models:

- `GNB`
- `KNN`

This path uses `channels=all` and `bands=all` for every available window/step
config in the active formal feature-setting CSV. For the current QC-retention
rerun, that CSV is restricted to the stop-rule-selected `w20_s5` config. It
does not perform channel/band feature selection in the primary analysis.

## Recommended Execution Order

Precondition:

0. Build and validate train-fitted robust-scaling primary artifacts. Keep
   current site-wise artifacts as transductive sensitivity only.
   - Build both `global` and `channel` variants as bounded preprocessing
     candidates and choose only inside train-CV/diagnostic policy, never from
     held-out final test performance.
   - Before applying robust scaling, save `filtered_unscaled` diagnostics so
     unit alignment plus filtering can be evaluated directly.
   - Build feature DBs with `robust_window_qc_standard` as the primary
     artifact-QC branch. Minimal/no-extra-QC, mild, and strict branches remain
     sensitivity/diagnostic only.

Run cheap/simpler models first to validate outputs before expensive tree/boosting
models.

1. Original GNB and KNN all-feature grids.
2. Expanded GNB and KNN all-feature grids.
3. Original native-compatible classical models:
   - LogReg, LDA, SVM, RF, ExtraTrees.
4. Expanded native-compatible classical models:
   - LogReg, LDA, SVM, RF, ExtraTrees.
5. Original boosted models:
   - LGBM, XGB, CatBoost.
6. Expanded boosted models:
   - LGBM, XGB, CatBoost.

After each block:

- confirm output summary files exist;
- confirm `final_test_skipped=True`;
- confirm no `test_subject_predictions_*modelwise*` files were created;
- record top train-CV settings before continuing.

## Default Settings

Use these unless explicitly changed before running:

- Primary metric: balanced accuracy.
- Drop mode: none.
- Final test: skipped.
- Candidate rule:
  - implement and use `gate_ba_parsimony` for formal primary selection;
  - keep `gate_additive` and `multiplicative` as sensitivity/rescoring only.
- Candidate gates: validation >= 0.76, gap <= 0.12, train >= 0.84.
- Candidate budget:
  - `n_candidates=25` for pilot/provisional runs only.
  - `n_candidates=60` for freeze-ready formal model-wise runs when feasible.
  - `n_candidates=50` is an acceptable reduced-budget sensitivity if compute is
    constrained, but should be explicitly labeled.
- Parameter profile:
  - use `literature_bounded` after implementation;
  - do not freeze from legacy `current`/manual strict-relax profiles unless the
    reason is documented.
- Seeds: start with seed 42; run seed stability only after provisional
  per-model winners are selected.
- Native-compatible model grid:
  - windows: `w20_s5` for the current QC-retention-feasible rerun.
    - `auto` is retained only as a future option after the window/step search
      can explicitly exclude zero-window-infeasible configs.
  - channel rules: `chcum60min10,chcum80min10,chelbowmin10`
    - cumulative-importance candidates provide bounded feature-set sizes;
    - elbow is retained as a data-driven diagnostic candidate;
    - selected channel sets require seed/near-tie stability review before
      freeze.
  - band rules: `bandelbowmin3,bandk3,bandk4,bandall`
    - `bandelbowmin3`: data-driven elbow over ranked 2-Hz bins, with at least
      three bins retained;
    - `bandk3`/`bandk4`: bounded compact top-k subband candidates;
    - `bandall`: no band selection baseline.
- GNB/KNN all-feature grid:
  - `w20_s5` only for the current QC-retention-feasible rerun;
  - all channels;
  - all bands.

## Policy Rationale Snapshot

- Channel rules (`chcum60min10`, `chcum80min10`, `chelbowmin10`) combine
  bounded cumulative-importance candidates with an elbow diagnostic. They are
  not universal EEG thresholds. Elbow-derived candidates may be selected only if
  they are not extreme low-channel solutions and pass stability review.
- Band rules combine a no-selection baseline (`bandall`), an elbow candidate
  (`bandelbowmin3`), and compact top-k candidates (`bandk3`, `bandk4`). The
  rationale is EEG/DSP subband selection, not a claim that exactly 3 or 4 bands
  are field-standard.
- Gate values are project-specific overfit/underfit guards and must remain
  frozen before comparing final candidates.
- Parameter search spaces should use the `literature_bounded` policy and should
  be checked for boundary concentration before freeze.
- Ensemble size is not governed by a universal 2-3 model guideline. Primary
  reporting is per-model; within-model ensembling should be evaluated as a
  small train-CV ensemble-size curve after the per-model candidate pool is
  frozen. Choose the smallest near-tied `k`, with `k=1` as the best-single
  baseline. Cross-model ensembling is secondary after per-model candidates are
  frozen.

## Representative Dry-Run Commands

Original GNB:

```bash
MPLCONFIGDIR=/private/tmp .venv/bin/python scripts/run_model_wise_feature_grid.py \
  --feature-settings data/processed/modelwise_feature_settings_original_all_all.csv \
  --model-set gnb \
  --base-tag 0p3_30hz_0_30hz \
  --run-tag modelwise_original_gnb_all_all_seed42 \
  --dry-run
```

Expanded KNN:

```bash
MPLCONFIGDIR=/private/tmp .venv/bin/python scripts/run_model_wise_feature_grid.py \
  --feature-settings data/processed/modelwise_feature_settings_expanded_all_all.csv \
  --model-set knn \
  --base-tag expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz \
  --run-tag modelwise_expanded_knn_all_all_seed42 \
  --dry-run
```

Original LogReg native-compatible path:

```bash
MPLCONFIGDIR=/private/tmp .venv/bin/python scripts/run_model_wise_no_drop_grid.py \
  --dry-run \
  --datasets original \
  --models LogReg \
  --windows auto \
  --channel-rules chcum60min10,chcum80min10,chelbowmin10 \
  --band-rules bandelbowmin3,bandk3,bandk4,bandall \
  --n-candidates 25 \
  --base-seed 42 \
  --tag-suffix grid
```

## Stop Conditions

Stop before continuing to the next block if:

- any command creates held-out test prediction files;
- any summary does not explicitly show final test skipped;
- a model produces no eligible candidate under the configured gates;
- a native-compatible model unexpectedly uses the GNB/KNN all-feature path or
  vice versa;
- output tags collide with existing formal outputs.

## Required Before Candidate Freeze

Before any per-model candidate is frozen:

1. Run or generate an HPO coverage diagnostic for that model and dataset:
   - number of sampled candidates;
   - number passing validation/gap/train gates;
   - top-candidate parameter values;
   - whether top candidates sit at lower/upper search-space boundaries.
2. If boundary concentration or model-family-wide gate failure appears, pause
   and revise the search-space plan before final comparison.
3. Run the HPO adequacy loop defined in
   `reports/hpo_ensemble_search_space_policy.md`:
   - n=25 pilot/provisional only;
   - n=60 freeze-ready when feasible;
   - n=50 only as explicitly labeled reduced-budget sensitivity.
4. Run seed stability on provisional winners.
5. Confirm no held-out test outputs were created.

## Important Consistency Note

Earlier exploratory grouped runs used a small manual set of window/step
candidates such as `w30_s15,w40_s20,w60_s60`. For formal model-wise reruns,
that restriction is not used as the primary policy because it could inherit
decisions from prior exploratory results. Manual window overrides remain
available only for labeled sensitivity or debugging runs.
