# EEG PD Hjorth Experiments

This repository contains notebooks and shared utilities for PD vs control EEG
classification using band-filtered Hjorth parameters.

## Current Baseline Assumptions

- The paper-like dataset lives under `eeg_pd_newdata/`.
- The working experiment in the project root may intentionally reverse the
  institution direction when additional Iowa data are used. Do not compare that
  run directly with Lee et al. unless the split is explicitly documented.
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
    load_pickle,
    save_pickle,
)
from eeg_pd_hjorth.features import compute_hjorth_params, segment_and_extract
from eeg_pd_hjorth.feature_layout import FeatureLayout
```

Example raw-data audit:

```python
print(audit_raw_payload("data/processed/raw_standardized_data.pkl"))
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

- `eeg_pd_newdata/data/processed*.pkl` and `processed_1/2` retain 54 UNM/Jim and
  28 Iowa subjects.
- `processed_3/4` contain 52 UNM/Jim subjects because one condition/subject pair
  was removed for short signal length. That is balanced but no longer an exact
  27/27 reproduction.
- The old `eeg_pd_newdata/tune2.ipynb` contains per-subject robust scaling before
  feature extraction. That can erase Activity-related variance and should be
  treated as an abandoned experimental branch unless deliberately tested.
