# Preprocessing Leakage Audit Checklist

Use this checklist for each outer fold and final held-out evaluation.

## Split Integrity

- [ ] Outer split is subject-level or site-level.
- [ ] No subject contributes windows to both train and validation/test in the same fold.
- [ ] Held-out site, if used, remains blind until final frozen evaluation.

## Artifact QC

- [ ] Artifact thresholds are fixed a priori or fitted only on the training split for the current fold.
- [ ] Inner-CV thresholds, if used, are fitted only on the inner-training fold.
- [ ] Held-out test data are not used for threshold fitting.
- [ ] Artifact thresholds are saved per fold.
- [ ] Rejected windows and bad channel-windows are saved per fold.

## Robust Scaling

- [ ] Robust scaler is fit only on retained training windows.
- [ ] Rejected windows are excluded from scaler fitting.
- [ ] Held-out test data are not used for robust-scaler fitting.
- [ ] Scaler median/IQR/epsilon handling are saved per fold.

## Feature Selection And Modeling

- [ ] Held-out test data are not used for feature selection.
- [ ] Held-out test data are not used for model or hyperparameter selection.
- [ ] Held-out test data are not used for threshold selection.
- [ ] Feature selectors and model hyperparameters are saved per fold.

## Reproducibility

- [ ] Fold assignment file is saved.
- [ ] Config file is saved.
- [ ] Random seeds are saved.
- [ ] Fitted preprocessing objects are saved per fold.
- [ ] QC summaries are saved by subject, group, site, channel, and fold.
