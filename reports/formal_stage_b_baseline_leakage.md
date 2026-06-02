# Formal Stage B Baseline And Leakage Check

Last updated: 2026-06-02

This checkpoint follows Stage A for the formal `expanded_gb3` rewind
experiment. It uses the expanded Iowa/UI train split only. No held-out Jim/UNM
test performance was inspected or used.

## Track And Artifact

- Track: `expanded_gb3`
- Raw payload:
  `data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl`
- Primary metric: subject-level balanced accuracy.
- Positive class: PD.
- Negative class: HC.
- Train subjects: 98 total, PD=49, HC=49.

## Baseline Table

| Baseline | Accuracy | Balanced accuracy | PD sensitivity | HC specificity | F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Predict all HC | 0.500 | 0.500 | 0.000 | 1.000 | 0.000 |
| Predict all PD | 0.500 | 0.500 | 1.000 | 0.000 | 0.667 |
| Alternating deterministic labels | 0.490 | 0.490 | 0.490 | 0.490 | 0.490 |
| Expected random/chance balanced classifier | Unknown | 0.500 | Unknown | Unknown | Unknown |

Interpretation:

- Because the train split is class-balanced, trivial all-one-class baselines
  have 0.5 accuracy and 0.5 balanced accuracy.
- Formal disease-model selection should exceed 0.5 balanced accuracy under
  subject-wise train-CV and should report PD sensitivity and HC specificity,
  not only a single aggregate score.

## Leakage Checklist

| Check | Stage B status |
| --- | --- |
| Patient/subject leakage | Controlled by using subject-level labels and requiring subject-wise CV downstream. |
| Segment/window leakage | Must be controlled in Stage C+ by grouping all windows from the same subject in the same fold. |
| Label leakage | No label-derived features were introduced in this checkpoint. |
| Preprocessing leakage | Stage A records site-wise harmonization. It must be described as harmonization, not as a train-fitted deployment scaler. |
| Feature-selection leakage | No feature selection was performed in Stage B. Future channel/band selection must use train-CV only. |
| Evaluation leakage | Held-out Jim/UNM test performance was not inspected. |
| Test-set contamination | Held-out labels exist in payloads for final evaluation but were not used for this checkpoint. |
| Duplicate/near-duplicate leakage | Needs continued tracking from preprocessing metadata and subject IDs; no new duplicate handling change was made here. |

## Stage B Freeze

Stage B is frozen for the primary 0.3-30 Hz `expanded_gb3` track.

Next checkpoint:

1. Run Stage C window/step selection using subject-wise train-CV and primary
   balanced accuracy.
2. Record segment density and reject tiny-step winners unless they are strongly
   justified.
3. Do not inspect held-out test performance.
