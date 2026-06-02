# Project Status

Last updated: 2026-06-02

## Current Goal

Build and document an EEG Parkinson's disease vs healthy control classifier based on 0.3-30 Hz filtered EEG, site-wise normalization, Hjorth parameters, adversarial channel removal, band/channel/window selection, and subject-level evaluation.

## Current Experiment Phase

All four main tracks now have train-CV-only provisional freeze summaries under the shared `gate_additive` policy. The active expanded split uses Iowa/UI as training data and Jim/UNM as held-out test data after unit alignment to microvolts. Original all6 strict-gate collapse was checked with gap sensitivity; `gap <= 0.18` restored a stable RF-dominant 6-member pool across seeds 42/123. The next phase is to inspect model-family search-space limits, then regenerate report figures/Word content from the frozen train-CV candidates.

## Repository Structure Summary

- `preprocess.ipynb`: raw data loading, filtering, site-wise scaling, payload creation.
- `Adversarial_Validatio.ipynb`: older notebook for domain/adversarial channel analysis.
- `tune2.ipynb`, `tune3.ipynb`: main interactive tuning notebooks.
- `src/eeg_pd_hjorth/`: shared utilities for payloads, features, feature layout, readers, and audits.
- `scripts/`: reproducible command-line helpers for payload rebuilds, feature extraction, adversarial ranking, drop-mode comparison, and report figures.
- `tests/`: lightweight tests for payload/feature/layout helpers.
- `reports/report_figures/`: report figure outputs.
- `data/processed/`: large generated payloads, feature DBs, CSV summaries, and selected channel/band artifacts.

## Important Files

- `1-s2.0-S1353802022000190.pdf`: primary referenced paper.
- `data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl`: expanded Iowa-train/Jim-test raw payload after BrainVision V to microvolt alignment, 0.3-30 Hz filtering, and site-wise scaling.
- `data/processed/unified_features_cut_bands_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz.pkl`: expanded split feature DB.
- `data/processed/adversarial_recursive_drop_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_recursive_7.csv`: recursive one-by-one adversarial channel drop order.
- `data/processed/recdrop4567_gb3_bandk_summary.csv`: GB3 comparison for recursive drop4/5/6/7 and selected band-k variants.
- `data/processed/expanded_final_gb3_all6_summary.csv`: final expanded split GB3/all-model comparison summary.
- `data/processed/channel_rule_sweep_recdrop6_gb3_k4_summary.csv`: expanded split GB3 channel-selection sweep.
- `data/processed/chcum60_early_param_profile_summary.csv`: expanded split GB3 early-stopping and parameter-profile comparison.
- `data/processed/step4_candidate_scores_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_top10_k3_gate_trainonly.csv`: current provisional expanded GB3 train-CV candidate table.
- `data/processed/step4_ensemble_candidates_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_drop6_recdrop6_top10_k3_gate_trainonly.csv`: current provisional expanded GB3 ensemble candidates; all candidates passed the configured gates.
- `data/processed/drop_compare_summary_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_recdrop6_top10_k3_gate_trainonly.csv`: current provisional expanded GB3 train-only summary; held-out final test skipped.
- `data/processed/drop_compare_summary_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_recdrop6_all6_policy_threshold3_trainonly.csv`: expanded all6 seed 42 train-only freeze summary with final threshold 3.
- `data/processed/drop_compare_summary_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz_recdrop6_all6_policy_seed123_trainonly.csv`: expanded all6 seed 123 train-only stability summary.
- `reports/four_track_train_cv_freeze_summary.md`: current four-track train-CV-only freeze summary covering original/expanded GB3 and all6 tracks.
- `reports/gate_search_space_diagnostic.md`: gate/search-space diagnostic showing original all6 strict-gate collapse and gap-sensitivity reruns.
- `reports/publication_sanity_check.md`: publication-oriented leakage, validation, threshold, and reporting sanity check.
- `reports/report_figures/figure6_expanded_gb3_window_step_heatmap.png` through `figure10_expanded_performance_table.png`: expanded split report figures.
- `reports/report_figures/figure1_gb3_window_step_heatmap.png` through `figure5_gb3_performance_table.png`: original/paper-like split report figures.
- `reports/report_figures/figure_captions.md`: figure captions and report wording notes.
- `reports/eeg_pd_figures_methods.docx`: Word draft containing Figures 1-10, captions, and simple/detailed Methods sections.
- `reports/document_editing_handoff.md`: handoff summary for continuing document editing in ChatGPT or another writing environment.
- `expanded_band_selection_review.ipynb`: visual review notebook for expanded split band selection.
- `scripts/run_adversarial_channel_ranking.py`: adversarial channel ranking, including recursive one-by-one greedy removal.
- `scripts/run_drop_mode_comparison.py`: automated window/channel/band/model comparison pipeline.
- `scripts/build_unified_features_from_payload.py`: feature DB builder with memory-conscious cleanup.
- `scripts/rebuild_expanded_iowa_train_payload.py`: expanded split payload rebuilder.

## Frozen Decisions

- Task: binary PD vs healthy control classification.
- Feature family: band-wise Hjorth Activity, Mobility, Complexity.
- Frequency range currently used for paper-faithful experiments: 0.3-30 Hz filtered EEG and 0-30 Hz 2 Hz bands.
- Evaluation must be subject-level, not segment-leaking random segment splits.
- Institution-held-out test set must not be used for model selection or tuning.
- Legacy `jim/iowa` names in feature DBs are compatibility aliases for train/test in some scripts.
- BrainVision data read via MNE must be converted from volts to microvolts before raw-scale comparisons or mixed-source preprocessing.
- Paper-like/original split all-model-pool tentative candidate: `drop7`, `w60_s30`, `band_k=3`, `ens6_nocap_majority`; this uses all-model candidate scoring without forcing one member from each model family.
- Expanded split GB3 provisional train-CV freeze candidate: recursive `drop6`, top 10 channels, `band_k=3`, `w60_s45`, current parameter profile, `n_candidates=25`, seed 42, `early=45`, `ens_num=3`, `gate_additive` with validation >= 0.76, gap <= 0.12, train >= 0.84, and final held-out test skipped.
- Expanded split all-model provisional train-CV freeze candidate: recursive `drop6`, `chcum60`, `band_k=4`, `w40_s10`, `all6_regularized` parameter profile, `n_candidates=25`, seeds 42/123 checked, `early=45`, `ens_num=6`, no model-family cap, final threshold 3 from train-CV.
- Original/paper-like GB3 provisional train-CV candidate: `drop7`, `w60_s15`, 31 channels, `band_k=3`, final threshold 1 from train-CV; seed 123 collapsed to a single CatBoost candidate under strict gates.
- Original/paper-like all6 gate-sensitivity candidate: `drop7`, `w60_s30`, 34 channels, `band_k=3`, `all6_regularized`, `candidate_max_gap=0.18`; seeds 42/123 both selected `RF|RF|RF|RF|CatBoost|RF` with CV accuracy 0.7945 and held-out final test skipped.

## Open Decisions Requiring User Input

- Final clinical claim strength.
- Final metric priority: accuracy vs PD sensitivity vs balanced sensitivity/specificity.
- Final threshold choice for reportable model.
- Whether to accept the original all6 `gap <= 0.18` RF-dominant candidate or continue into model-family search-space tuning before report regeneration.
- Whether any channel removal should be justified by domain-AUC target, elbow point, or combined clinical/technical rationale.

## Current Best Result

Paper-like split:

- Previously observed best held-out test accuracy around 0.8214 for both GB3 and all-six variants under selected drop/band/window settings.
- Tentative all-model-pool `ens6_nocap_majority` over seeds 42 and 123: mean CV accuracy 0.8218, minimum CV accuracy 0.8127, mean test accuracy 0.7500, mean HC recall 0.7143, mean PD recall 0.7857.

Expanded Iowa-train/Jim-test split, GB3:

- Provisional train-CV freeze GB3: ensemble CV accuracy 0.7958, CV std 0.1097, best candidate validation accuracy 0.8163, best candidate gap 0.0995. Held-out final test was intentionally skipped.
- Previous report-pass frozen GB3: CV accuracy 0.8058, test accuracy 0.8036, HC recall 0.9286, PD recall 0.6786. Treat this as superseded for next tuning/report updates unless explicitly restored.
- Stability-selected all-model: CV accuracy 0.8268, test accuracy 0.7679, HC recall 0.8929, PD recall 0.6429.
- Provisional all6 train-CV freeze with threshold 3:
  - seed 42 CV accuracy 0.8163, CV std 0.0928;
  - seed 123 CV accuracy 0.8063, CV std 0.0857;
  - mean CV accuracy 0.8113, max-min spread 0.0100;
  - final held-out test intentionally skipped.

Current four-track train-CV-only freeze snapshot:

- `expanded_gb3`: seed 42/123 CV accuracy 0.7958/0.7958, threshold 1.
- `expanded_all6`: seed 42/123 CV accuracy 0.8163/0.8063, threshold 3.
- `orig_gb3`: seed 42/123 CV accuracy 0.7600/0.7764, threshold 1; seed 123 selected one CatBoost candidate.
- `orig_all6`: seed 42/123 CV accuracy 0.7764/0.7782, threshold 1; both seeds selected RF only.
- `orig_all6 gap18 sensitivity`: seed 42/123 CV accuracy 0.7945/0.7945; both seeds selected `RF|RF|RF|RF|CatBoost|RF`; held-out final test skipped.
- All-model regularized ensemble with 4 members had higher internal CV accuracy but lower held-out-site performance: CV accuracy 0.8368, test accuracy 0.7321, HC recall 0.8571, PD recall 0.6071.

## Experiments Run So Far

- Paper-like split using UNM/Jim train and Iowa test, with recursive/adversarial channel removal and GB3/all-six comparisons.
- Expanded Iowa-train/Jim-test payload rebuilt after unit alignment.
- Expanded split feature DB generated for 0-30 Hz bands and 20 window/step configs.
- Expanded split recursive adversarial drop order: `[42, 43, 44, 52, 46, 45, 36]` corresponding to `P1, P2, P3, POz, P5, P4, Fp1`.
- Expanded split GB3 drop4/5/6/7 with `band_k=3`.
- Expanded split GB3 drop5 and drop6 with `band_k=4` and `band_k=5`.
- Expanded split GB3 channel selection sweep for cumulative and elbow-style rules; `chcum60` was selected as the reportable rule.
- Expanded split GB3 early stopping, parameter profile, and ensemble-size tuning; `ens_num=3` was frozen.
- Expanded split GB3 feature complexity was revised after balanced rescoring to avoid extreme 3-channel underfit-risk candidates; the current provisional train-CV freeze uses recursive `drop6`, top 10 channels, `band_k=3`, and `w60_s45`.
- Expanded split GB3 train-only rerun enforced gate-passed-only ensemble selection; final held-out test was skipped.
- Expanded split all-model run recomputed window/step, channel, and band selection using the all-model family; `w40_s10`, 23 channels, and bands `6-8Hz`, `8-10Hz`, `2-4Hz`, `4-6Hz` were selected.
- Expanded split all-model RF/SVM/LogReg regularization profile was tested; current provisional all6 freeze uses all6-specific `w40_s10`, 23 channels, 4 bands, `all6_regularized`, `ens6`, no family cap, and threshold 3 selected from train-CV.
- Expanded all6 seed stability was checked with seeds 42 and 123 without held-out final test use.
- Original/paper-like GB3 and all6 seed stability were checked with seeds 42 and 123 without held-out final test use.
- Original/paper-like all6 gate sensitivity was checked at `candidate_max_gap=0.16` and `0.18`; `gap <= 0.18` stabilized CV at 0.7945 across seeds and avoided one-model collapse, but remained RF-dominant.
- Figures 6-10 were generated for the expanded split.
- Original/paper-like all-model ensemble-size/model-family-cap variants were evaluated from saved candidates; `ens6_nocap_majority` was selected as the tentative all-model-pool candidate for Figure 5.
- Figures 1-10, figure captions, and two Methods drafts were packaged into `reports/eeg_pd_figures_methods.docx`.
- A document-editing handoff was created at `reports/document_editing_handoff.md` for continuing report writing outside this session.
- Behavior-preserving refactor split the drop-mode comparison pipeline into helper modules through `param/model/evaluate/ensemble/final_test/drop runner/drop comparison/CLI args`.
- `rerun_manual_band_k_from_auto.py` was split into manual-band rerun helpers and CLI args; baseline `manualk_refactor_baseline` and check `manualk_refactor_check` matched.
- `evaluate_saved_ensemble_variants.py` was split into saved-ensemble evaluation helpers and CLI args; baseline `savedensemble_refactor_baseline` and check `savedensemble_refactor_check` matched for 41 CSV outputs.
- `make_report_figures.py` was split into report plotting and caption helpers; 10 figure PNG files and `figure_captions.md` matched SHA-256 snapshots after refactor.
- Runtime warning/output setup was centralized in `scripts/pipeline_runtime.py`.
- Active script CLI argument parsing was centralized in `scripts/pipeline_cli_args.py` and checked with before/after `--help` diffs.
- Lightweight checks now cover active CLI scripts and pipeline helper imports.
- Payload rebuild internals were refactored through signal-processing helper extraction with temporary rebuild + snapshot validation.
- Notebook markdown workflow notes were added to `preprocess.ipynb`, `Adversarial_Validatio.ipynb`, `tune2.ipynb`, and `tune3.ipynb` without deleting or reordering executable cells.

## Known Leakage Risks

- Test set must not influence window/step, band count, channel count, hyperparameters, ensemble membership, or threshold.
- Adversarial validation uses train/test site labels to identify domain-separating channels. This must be framed as domain-harmonization/channel-removal analysis and frozen before disease model selection.
- Segment-level data from the same subject are highly correlated; all validation must split by subject.
- Repeated measurements such as `REST1` and `_1/_2` require careful subject identity handling.
- Site-wise scaling must not use held-out test information to tune training transformations unless explicitly defined as a transductive harmonization protocol.

## Known Reproducibility Risks

- Several notebooks contain historical exploratory cells and may not be linear/reproducible end-to-end.
- Some scripts still use legacy `jim/iowa` keys as train/test aliases.
- Large generated files in `data/processed/` may have similar names; use exact tags.
- Some experiments were run with manual band count decisions based on visual review.
- Random seeds and candidate counts affect model selection stability.
- Local raw-data variants for UNM/Jim include OFF, eyes-open, and eyes-closed ambiguity.

## Known Maintainability Issues

- `run_drop_mode_comparison.py` accepts one custom drop list per invocation, so custom drop4/drop5/drop6/drop7 comparisons require separate runs.
- Preset drop-mode names do not include `drop5`; workarounds currently use `drop4` mode name with custom indices and run tags.
- Notebooks contain old outputs and historical exploratory logic.
- Some output filenames encode legacy drop names that do not exactly match recursive drop count.
- Report figure generation and expanded split figure numbering should be kept synchronized.
- `all6_regularized ens6` has higher CV accuracy than frozen GB3 but lower held-out test performance; report wording should describe this as an internal-CV vs external-site generalization tradeoff.
- Payload rebuild internals remain behavior-sensitive even after refactor; future changes still require payload snapshot/schema/count checks and user approval if preprocessing or split assumptions could be touched.

## Next 3 Recommended Actions

1. Inspect model-family search-space limits for all6, especially why SVM/LogReg rarely pass and why original all6 remains RF-dominant after gate relaxation.
2. Decide whether to accept original all6 `gap <= 0.18` or run one controlled model-family search-space adjustment.
3. Regenerate Figures 1-10 and run held-out final tests once only after the freeze decision is locked.

## Do Not Do / Caution List

- Do not use held-out test performance to tune thresholds or select models without explicitly labeling the result as exploratory.
- Do not change labels, split logic, Hjorth feature definition, frequency range, scaling protocol, or metric definitions without user approval.
- Do not run expensive training unless explicitly requested.
- Do not silently substitute batch top-k channel removal for recursive one-by-one removal.
- Do not compare expanded split directly to the paper without stating that the train/test direction and cohort sizes differ.
- Do not treat `ens6_nocap_majority` as fully final without noting that it is currently tentative and checked over limited seeds.
