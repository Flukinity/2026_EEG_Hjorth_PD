# QC Reporting Template

Use this template after running the Hjorth QC pipeline.

## Run Metadata

- Dataset:
- Dataset direction:
- Outer fold:
- Preprocessing config:
- Artifact threshold mode:
- Artifact threshold scope:
- Robust scaler scope:
- Random seed:

## Rejection Summaries

### By Group

| Group | Subjects before QC | Subjects after QC | Candidate windows | Rejected windows | Rejection rate | Retained duration |
|---|---:|---:|---:|---:|---:|---:|

### By Subject

| Subject ID | Site | Group | Candidate windows | Rejected windows | Retained windows | Retained duration | QC failed |
|---|---|---|---:|---:|---:|---:|---|

### By Channel

| Channel | Candidate channel-windows | Bad channel-windows | Bad rate | Median artifact score | Max artifact score |
|---|---:|---:|---:|---:|---:|

### By Site

| Site | Subjects before QC | Subjects after QC | Candidate windows | Rejected windows | Rejection rate | Retained duration |
|---|---:|---:|---:|---:|---:|---:|

## Subject-Channel QC

| Subject ID | Channel | Bad channel-window rate | Retained windows | Persistent flatline rate | Flagged |
|---|---|---:|---:|---:|---|

## QC-Failed Subjects

| Subject ID | Site | Group | Reason | Candidate windows | Retained windows |
|---|---|---|---|---:|---:|

## Feature Distribution Checks

- Activity distribution before QC:
- Activity distribution after QC:
- Mobility distribution before QC:
- Mobility distribution after QC:
- Complexity distribution before QC:
- Complexity distribution after QC:
- Group-wise distribution notes:
- Channel-wise distribution notes:

## Sensitivity Analysis Results

| Pipeline | Threshold mode | Threshold scope | Retained subjects | Retained windows | CV metric | Notes |
|---|---|---|---:|---:|---:|---|

## Leakage Confirmation

- [ ] Held-out test was not used for artifact-threshold fitting.
- [ ] Held-out test was not used for robust-scaler fitting.
- [ ] Held-out test was not used for feature selection.
- [ ] Held-out test was not used for model or hyperparameter selection.
- [ ] All fitted preprocessing objects were saved per fold.
