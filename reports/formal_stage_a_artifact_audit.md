# Formal Stage A Artifact And Leakage Audit

Last updated: 2026-06-02

This audit starts the formal rewind experiment. It records artifacts and
leakage controls before expensive tuning. No held-out institution test
performance was inspected or used.

## Approved Formal Selection Policy

- Primary model-selection metric: subject-level balanced accuracy.
- Balanced accuracy definition:
  - sensitivity = TP / (TP + FN), where PD is the positive class;
  - specificity = TN / (TN + FP), where HC is the negative class;
  - balanced accuracy = (sensitivity + specificity) / 2.
- Secondary/report metrics: subject-level accuracy, PD sensitivity, HC
  specificity, F1, CV mean/std, and train-validation gap.
- Primary frequency condition: 0.3-30 Hz filtering and 0-30 Hz two-Hz bands.
- Sensitivity frequency candidate: 0.3-40 Hz. This artifact is not present yet
  and must be built before any 0.3-40 Hz comparison.
- First track to run: `expanded_gb3`.

## Stage A Verdict

`expanded_gb3` primary 0.3-30 Hz artifacts are suitable to enter Stage B/C
checkpoint work, with the cautions below:

- old notebooks and saved downstream outputs remain exploratory artifacts;
- held-out Jim/UNM test labels may exist in payloads but must not be used for
  tuning, feature selection, model selection, threshold selection, or debugging;
- `jim`/`iowa` split names inside feature DBs are compatibility aliases and do
  not match the current expanded train/test direction literally;
- 0.3-40 Hz sensitivity artifacts need to be generated before that sensitivity
  arm can be evaluated.

## Track: expanded_gb3

### Dataset And Split

- Dataset condition: expanded Iowa/UI train, Jim/UNM held-out test.
- Raw payload:
  `data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl`
- Payload snapshot:
  `reports/payload_snapshots/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.json`
- Feature DB:
  `data/processed/unified_features_cut_bands_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz.pkl`
- Train site: Iowa expanded rebuilt.
- Held-out test site: Jim/UNM expanded rebuilt.
- Train subjects: 98 total, PD=49, HC=49.
- Held-out test subjects: 56 total, PD=28, HC=28.
- Sampling rate: 500 Hz.
- Common channels: 59.

### Preprocessing Artifact

Recorded payload notes:

- input unit alignment scales: Iowa=1e6, Jim=1;
- MNE FIR 0.3-30 Hz filter;
- site-wise channel-wise robust scaling;
- Iowa is train and Jim/UNM is held-out test.

This is documented as site-wise harmonization, not as a deployment-only
train-fitted scaler.

### Raw Payload Shape Check

Lightweight payload audit:

| Split | Subjects | PD | HC | Channels | Min samples | Median samples | Max samples |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| train | 98 | 49 | 49 | 59 | 60,280 | 75,700 | 171,350 |
| held-out test | 56 | 28 | 28 | 59 | 36,501 | 97,001 | 302,001 |

The audit script emitted expected-count warnings because its default expected
counts are for the paper/original dataset, not for the expanded dataset. The
expanded counts above match the intended expanded split.

### Feature Layout Check

Feature DB layout:

- window/step configs: 20;
- first config checked: `w20_s5`;
- bands: 15;
- channels: 59;
- Hjorth parameters per band/channel: 3;
- flattened features per segment: 15 * 59 * 3 = 2,655;
- band names: `0-2Hz`, `2-4Hz`, `4-6Hz`, `6-8Hz`, `8-10Hz`, `10-12Hz`,
  `12-14Hz`, `14-16Hz`, `16-18Hz`, `18-20Hz`, `20-22Hz`, `22-24Hz`,
  `24-26Hz`, `26-28Hz`, `28-30Hz`.

Compatibility alias note:

- feature DB key `jim` contains the expanded train split, 98 subjects;
- feature DB key `iowa` contains the held-out test split, 56 subjects.

### Leakage Controls For Stage A

- No held-out test performance was read.
- No test-set metric was used to choose any setting.
- Labels, feature definitions, split logic, preprocessing behavior, metric
  definitions, thresholds, and model behavior were not changed.
- Subject-level split is preserved.
- Future selection steps must use subject-wise train-CV only.
- Feature selection and adversarial channel removal must be fixed before final
  held-out test evaluation.

## Original/Paper Dataset Reference Audit

The paper/original payload exists and is retained for later `orig_gb3` and
`orig_all6` tracks:

- Raw payload: `data/processed/paper_raw_standardized_data_0p3_30.pkl`
- Payload snapshot:
  `reports/payload_snapshots/paper_raw_standardized_data_0p3_30.json`
- Train subjects: 54 total, PD=27, HC=27.
- Held-out test subjects: 28 total, PD=14, HC=14.
- Common channels: 62.
- Sampling rate: 500 Hz.

This reference audit did not inspect held-out test performance.

## Stage A Freeze

The `expanded_gb3` primary 0.3-30 Hz artifact is frozen for the next formal
checkpoint. The 0.3-40 Hz sensitivity arm is approved as a candidate but remains
unbuilt.

Next checkpoint:

1. Stage B baseline/leakage table for `expanded_gb3`.
2. Stage C window/step candidate review under subject-wise train-CV.
3. Stage D recursive adversarial drop review before disease-model tuning.
