# EEG PD Hjorth Experiments

This repository contains notebooks and shared utilities for PD vs control EEG
classification using band-filtered Hjorth parameters.

## Current Baseline Assumptions

- The paper-like raw data lives under `data/raw/paper_original/`.
- The paper-like processed payload is `data/processed/paper_raw_standardized_data_v2.pkl`.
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
now lives in `src/eeg_pd_hjorth/`.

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
print(audit_raw_payload("data/processed/raw_standardized_data.pkl"))
print(audit_raw_payload("data/processed/paper_raw_standardized_data_v2.pkl"))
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

- `data/processed/paper_raw_standardized_data_v2.pkl` retains 54 UNM/Jim and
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
