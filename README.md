# EEG PD Hjorth Experiments

This repository contains notebooks and shared utilities for PD vs control EEG
classification using band-filtered Hjorth parameters.

## Project Overview

This project studies EEG-based Parkinson's disease (PD) vs healthy control (HC)
classification using Hjorth Activity, Mobility, and Complexity features. The
current workflow emphasizes subject-level validation, institution-held-out test
sets, and explicit separation between original/paper-like results and expanded
Iowa/UI-train vs Jim/UNM-test results.

## Dataset Description

Two analysis groups are currently documented:

- Original/paper-like split: planned for model-wise train-CV and final
  held-out summaries.
- Expanded split: Iowa/UI training cohort and Jim/UNM held-out test cohort,
  planned for model-wise train-CV and final held-out summaries.

Raw data are local and ignored by git. Important generated artifacts live under
`data/processed/`, also ignored by git.

## Original Dataset vs Expanded Dataset

Do not mix original and expanded outputs. The expanded dataset differs in cohort
composition, train/test direction, and class-ratio handling. Report captions,
filenames, metrics, and claims should state which dataset group is being used.

## Pipeline

The active analysis pipeline is:

1. Raw EEG loading and unit harmonization where needed.
2. 0.3-30 Hz filtering.
3. Site-wise robust scaling.
4. 0-30 Hz 2-Hz band layout.
5. Hjorth feature extraction.
6. Window/step selection using subject-wise CV.
7. Adversarial/site-dependence review as a diagnostic only for the primary
   pipeline.
8. Channel and band selection.
9. Subject-level model training, ensemble voting, and held-out testing.

## Current Script-First Workflow

The notebooks remain useful for visual inspection and manual choices, but the
current reproducible workflow is script-first:

1. Rebuild a raw payload only when needed:
   - Paper-like: `scripts/rebuild_paper_payload.py`
   - Expanded Iowa-train/Jim-test: `scripts/rebuild_expanded_iowa_train_payload.py`
2. Build unified Hjorth feature DBs with `scripts/build_unified_features_from_payload.py`.
3. Run adversarial/site channel ranking with `scripts/run_adversarial_channel_ranking.py`.
4. Run no-channel-drop window/channel/band/model comparisons with
   `scripts/run_drop_mode_comparison.py`. Non-empty drop/recdrop modes are
   exploratory sensitivity only.
5. Reuse saved outputs for manual band-k or ensemble checks with:
   - `scripts/rerun_manual_band_k_from_auto.py`
   - `scripts/evaluate_saved_ensemble_variants.py`
6. Generate report figures with `scripts/make_report_figures.py`.

For exact script responsibilities, see `docs/script_map.md`.

## Reproducing Experiments

The full experiments can be expensive and should not be rerun casually. Use saved
outputs for report editing when possible. Lightweight checks:

```bash
.venv/bin/python scripts/check_pipeline_sanity.py
.venv/bin/python -m py_compile scripts/*.py
pytest
```

Report artifacts can be regenerated with:

```bash
.venv/bin/python scripts/make_report_figures.py
/Users/flukinity/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 scripts/build_report_docx.py
```

## Results Structure

- `reports/revised_figure_plan.md`: current planned model-wise figure structure.
- `reports/report_figures/figure1_...` through `figure10_...`: legacy figure
  outputs from the previous GB3/all6 structure; regenerate after the revised
  model-wise tracks are frozen.
- `reports/report_figures/figure_captions.md`: caption source text.
- `reports/eeg_pd_figures_methods.docx`: Word draft for report editing.
- `reports/document_editing_handoff.md`: handoff file for continuing report editing.
- `reports/current_project_map.md`: repository map created during refactor documentation.
- `reports/refactor_baseline.md`: saved-output baseline for refactor safety.

## Notes on Reproducibility

- Do not use the held-out institution test set for tuning, feature selection,
  threshold selection, model selection, or debugging.
- Keep validation subject-wise.
- Preserve exact filename tags when tracing a result.
- Mark uncertain details as unknown rather than inferring them.

## Current Baseline Assumptions

- The paper-like raw data lives under `data/raw/paper_original/`.
- The current paper-like processed payload is
  `data/processed/paper_raw_standardized_data_0p3_30.pkl`.
- `data/processed/paper_raw_standardized_data_v2.pkl` is a legacy artifact and
  should not be treated as the active baseline without auditing it first.
- The current expanded processed payload for report experiments is
  `data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl`.
- The working experiment in the project root may use the larger site as train
  and the smaller site as test. Do not compare that run directly with Lee et al.
  unless the split is explicitly documented.
- New code should use `train/test` names. Old notebooks can still use
  `jim/iowa`, but those keys are compatibility aliases only:
  - `X_jim/y_jim` means `X_train/y_train`
  - `X_iowa/y_iowa` means `X_test/y_test`
- For paper reproduction, audit that the raw payload contains:
  - UNM/Jim train: 27 PD + 27 HC
  - Iowa test: 14 PD + 14 HC
- UNM exports are ambiguous in the local files. Keep the selected variant
  explicit:
  - `OFF_REST`: `EEG_Jim_rest_OFF_Unsegmented_WithAllChannels.mat`
  - `EYES_CLOSED`: `EEG_Jim_rest_Unsegmented_WithAllChannelsEYESCLOSED.mat`

## Notebook Flow

The notebooks are intentionally organized so manual choices can be made after
visual inspection:

1. `preprocess.ipynb`: build `raw_standardized_data.pkl`.
2. `tune2.ipynb`: extract band-wise Hjorth features and run window/step,
   channel, and band analyses.
3. `tune3.ipynb`: refine window/step, channel count, band count, early stopping,
   and ensemble choices.
4. `Adversarial_Validatio.ipynb`: check institution/domain separability.

Prefer keeping this order. Shared code that used to be repeated in notebooks
now lives in `src/eeg_pd_hjorth/` and `scripts/`.

Several notebooks contain historical exploratory cells and old outputs. Treat
them as review workspaces unless the first markdown cell says otherwise. Do not
delete or reorder executable cells without a separate reproducibility pass.

## Useful Imports For Notebooks

```python
from eeg_pd_hjorth.notebook_api import (
    audit_raw_payload,
    filter_subject_features,
    infer_feature_layout,
    load_raw_payload,
    load_pickle,
    save_pickle,
    split_xy,
)
from eeg_pd_hjorth.features import compute_hjorth_params, segment_and_extract
from eeg_pd_hjorth.feature_layout import FeatureLayout
```

Example raw-data audit:

```python
print(audit_raw_payload("data/processed/paper_raw_standardized_data_0p3_30.pkl"))
print(audit_raw_payload("data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl"))
```

Example split loading without caring whether the file is old or new schema:

```python
payload = load_raw_payload("data/processed/raw_standardized_data.pkl")
X_train, y_train = split_xy(payload, "train")
X_test, y_test = split_xy(payload, "test")

# Legacy aliases still work while old notebooks are being cleaned:
X_train_again, y_train_again = split_xy(payload, "jim")
X_test_again, y_test_again = split_xy(payload, "iowa")
```

Example channel/band filtering with explicit indexing:

```python
layout = infer_feature_layout(unified_db, "w60_s30", channels=common_channels)
X_jim_filtered = filter_subject_features(
    unified_db["w60_s30"]["jim"],
    layout=layout,
    selected_channels=["Channel_6", "Channel_43"],
    selected_bands=["4-6Hz"],
)
```

## Notes From The 2026-05-26 Audit

- `data/processed/paper_raw_standardized_data_0p3_30.pkl` retains 54 UNM/Jim and
  28 Iowa subjects.
- The abandoned `eeg_pd_newdata` folder was removed after moving its paper raw
  `.mat` files and manifests into `data/raw/paper_original/`.
- Old experimental notebooks in that removed folder included per-subject robust
  scaling before feature extraction. That can erase Activity-related variance
  and should only be reintroduced as a deliberate ablation.

## Raw Data Formats

Two raw formats are present and should stay supported in one project:

- Paper-style bundled `.mat` files under `data/raw/paper_original/interim/`.
  These are MATLAB v7.3/HDF5 collections containing all subjects in one file.
- Expanded raw files under `data/interim/raw/`.
  UNM-style records are `.mat`; BrainVision records are three-file sets:
  `.vhdr`, `.vmrk`, and `.eeg`. Read the `.vhdr`; it points to the paired files.

Inventory the mixed raw folder:

```bash
PYTHONPATH=src .venv/bin/python scripts/inventory_raw_data.py data/interim/raw
```

Upgrade an old payload so new notebooks can use `train/test` names while old
cells keep working:

```bash
PYTHONPATH=src .venv/bin/python scripts/upgrade_payload_schema.py \
  data/processed/raw_standardized_data.pkl \
  data/processed/raw_standardized_data_v2.pkl \
  --dataset-version expanded \
  --train-site expanded-train \
  --test-site expanded-test
```

## Payload Refactor Safety

Payload rebuild internals were refactored with read-only snapshots under
`reports/payload_snapshots/`. The rebuild scripts intentionally keep paper and
expanded preprocessing modes separate:

- Paper-like payload: MNE FIR filter, then site-wise global robust scaling.
- Expanded payload: unit alignment, MNE FIR filter, then site-wise channel-wise
  robust scaling.

Use `scripts/snapshot_raw_payload.py` for future behavior-preserving checks.
