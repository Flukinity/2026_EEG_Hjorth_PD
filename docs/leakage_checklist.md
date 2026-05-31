# Leakage Checklist

Use this checklist whenever data, labels, features, splits, preprocessing, model selection, or evaluation changes.

## Temporal Leakage

- Does every feature occur before the prediction/index time?
- Are future measurements, diagnoses, medications, outcomes, or follow-up information excluded?
- Is the prediction horizon defined before feature construction?
- Are repeated recordings ordered and assigned consistently?

## Patient Leakage

- Are all windows/segments from one subject kept in the same split?
- Are repeated recordings from the same subject kept in the same split unless explicitly approved?
- Are duplicates such as `REST1`, `_1`, `_2`, or copied exports handled consistently?
- Is cross-validation grouped by subject?

## Label Leakage

- Does any feature directly encode PD/control label, site-specific label file naming, or diagnostic status?
- Are labels derived independently of model features?
- Are label-cleaning decisions documented and frozen before final evaluation?

## Preprocessing Leakage

- Are preprocessing parameters fit only on training data where required?
- Are scalers, imputers, artifact thresholds, PCA, feature selectors, and calibration models fit without test data?
- If site-wise or transductive harmonization uses test-site distribution, is this explicitly documented and approved?
- Are filtering and unit conversion deterministic and independent of labels?

## Feature Selection Leakage

- Are channel, band, window/step, and hyperparameter choices made without using held-out test labels?
- Are adversarial/domain-removal decisions frozen before disease model selection?
- Are manual visual choices based only on training/CV artifacts unless explicitly marked exploratory?

## Note/Text Leakage

- Are filenames, free-text notes, folder names, manifests, or metadata that reveal label/site excluded from model features?
- Are any text-derived variables checked for direct mentions of diagnosis or cohort?

## Duplicate or Near-Duplicate Leakage

- Are duplicate recordings removed or assigned to the same split?
- Are near-identical recordings from the same visit/subject detected?
- Are repeated exports or regenerated files not counted as independent subjects?

## Evaluation Leakage

- Is the test set used exactly once after model selection is frozen?
- Are thresholds selected on training/CV/validation rather than test?
- Are report figures and final claims generated from frozen scripts?
- Are CV folds stratified and grouped appropriately?

## Test Set Contamination

- Did any debugging, feature engineering, channel selection, band selection, or threshold selection use test labels?
- Did any test performance result influence subsequent model choices?
- If yes, mark the result exploratory and reserve a fresh test or clearly disclose the limitation.

