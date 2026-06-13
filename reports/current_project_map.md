# Current Project Map

Generated during the overnight refactor safety pass. This file documents the current repository shape without changing preprocessing, feature extraction, split, model, or metric behavior.

Status note: this map describes repository structure at the time of the
refactor pass. Some policy statements below are historical. For active
experiment policy, prefer `docs/decisions.md`,
`reports/experiment_design_guideline_audit.md`,
`reports/pipeline_literature_alignment_check.md`, and
`reports/model_wise_execution_plan.md`.

## Entry Points

- `preprocess.ipynb`: interactive preprocessing notebook for raw EEG loading, filtering, scaling, and payload creation.
- `Adversarial_Validatio.ipynb`: older interactive adversarial/site validation notebook.
- `tune2.ipynb`: current main interactive tuning notebook for feature extraction, window/step analysis, channel/band selection, model candidate scoring, ensembles, and held-out testing.
- `tune3.ipynb`: secondary/refinement tuning notebook.
- `report_figures.ipynb`: notebook wrapper for report figures.
- `scripts/run_drop_mode_comparison.py`: automated comparison pipeline for drop modes, window/channel/band selection, candidate scoring, ensemble CV, and final test evaluation.
- `scripts/run_adversarial_channel_ranking.py`: adversarial channel ranking and recursive channel removal.
- `scripts/build_unified_features_from_payload.py`: feature DB builder from a saved raw payload.
- `scripts/make_report_figures.py`: regenerates Figures 1-10 and `figure_captions.md`.
- `scripts/build_report_docx.py`: builds the Word draft with figures, captions, and Methods text.

## Data Files and Data Loading

- Raw/local data are under `data/`; this directory is ignored by git.
- Paper-like raw data are documented as `data/raw/paper_original/`.
- Expanded raw data include UNM-style `.mat` files and UI/BrainVision `.vhdr/.vmrk/.eeg` sets.
- `src/eeg_pd_hjorth/raw_readers.py` contains shared raw readers, including BrainVision/MNE handling.
- `src/eeg_pd_hjorth/payload.py` normalizes old and new payload schemas and preserves legacy `jim/iowa` aliases.
- Important saved processed artifacts are in `data/processed/`, including raw payloads, feature DBs, selected channels/bands, candidate scores, and summary CSV files.

## Preprocessing

- Historical paper-faithful preprocessing artifacts used 0.3-30 Hz filtering
  followed by site-wise robust scaling.
- Current planning treats site-wise robust scaling as transductive sensitivity
  if held-out-site distribution statistics are used. The preferred
  deployment-style primary direction is train-fitted robust scaling, pending
  scaling diagnostics after microvolt unit alignment.
- Expanded BrainVision data must be converted from volts to microvolts before mixed-source scale comparisons or preprocessing.
- Preprocessing behavior was not changed during this refactor pass.
- Potentially sensitive logic lives in notebooks and payload rebuild scripts; do not alter without explicit user approval.

## Feature Extraction

- Feature family: band-wise Hjorth Activity, Mobility, and Complexity.
- Current frequency range: 0-30 Hz split into 2-Hz bands after 0.3-30 Hz filtering.
- Feature layout utilities live in `src/eeg_pd_hjorth/feature_layout.py`.
- Hjorth utilities live in `src/eeg_pd_hjorth/features.py` and legacy `src/hjorth.py`.
- Feature extraction behavior was not changed during this refactor pass.

## Models

- Historical grouped model sets included GB3 (LGBM, XGBoost, CatBoost) and an
  all-model pool.
- Current planning uses model-wise selection for the pre-specified classifier
  list: Logistic Regression, shrinkage LDA, GaussianNB, KNN, SVM, Random
  Forest, ExtraTrees, LGBM, XGBoost, and CatBoost.
- Candidate generation and parameter profiles are in `scripts/run_drop_mode_comparison.py`.
- Saved candidate variant evaluation is in `scripts/evaluate_saved_ensemble_variants.py`.
- No model architecture, hyperparameter range, early stopping, threshold, or ensemble voting behavior was changed during this refactor pass.

## Evaluation

- Required evaluation unit: subject level.
- Segment-level predictions are aggregated to subject-level votes for final reporting.
- Subject-wise cross-validation is used for model selection.
- Institution-held-out test sets are reserved for final evaluation only.
- Metrics include accuracy, HC recall/specificity, PD recall/sensitivity, and class-wise F1. Some config templates mention ROC AUC as a potential metric, but no metric formulas were changed.

## Results and Figures

- `reports/report_figures/figure1_gb3_window_step_heatmap.png` through `figure5_gb3_performance_table.png`: original/paper-like split figures.
- `reports/report_figures/figure6_expanded_gb3_window_step_heatmap.png` through `figure10_expanded_performance_table.png`: expanded split figures.
- `reports/report_figures/figure_captions.md`: caption and methods wording source.
- `reports/eeg_pd_figures_methods.docx`: Word draft for handoff.
- `reports/document_editing_handoff.md`: document-editing handoff for GPT/Word editing.

## Original Dataset vs Expanded Dataset

- Figures 1-5 correspond to the original/paper-like dataset and should not be mixed with expanded split results.
- Figures 6-10 correspond to the expanded Iowa/UI-train and Jim/UNM-test split.
- The expanded split uses a different cohort size and class ratio handling; it should not be presented as a direct paper reproduction unless that distinction is stated.
- Legacy `jim/iowa` keys may mean train/test aliases in scripts; check the payload tag and figure number before interpreting them as actual institutions.

## Config / Parameters / Seeds

- Existing scripts rely on command-line arguments and filename tags more than central config files.
- Important recorded seeds include 42 and 123 for candidate stability checks.
- Important frozen/tentative settings are recorded in `docs/project_status.md` and `docs/decision_log.md`.
- Config templates were added in `configs/` during this pass but are not wired into active execution code.

## Potential Risks

- Notebooks contain historical exploratory cells and may not be linear from top to bottom.
- Many generated files have similar names; exact tags matter.
- Test-set leakage risk exists if held-out test metrics are used to choose models, bands, channels, thresholds, or hyperparameters.
- Segment-level leakage risk exists if windows from the same subject are split across train/validation folds.
- Adversarial channel removal uses site labels and must remain frozen before disease-model selection.
- Site-wise scaling protocol must be clearly stated because train-only fitting vs transductive harmonization changes interpretation.
