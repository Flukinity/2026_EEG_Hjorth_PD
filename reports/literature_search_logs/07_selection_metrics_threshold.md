# Literature Search Log: Selection Metrics And Thresholds

Status: scaffold.

## Current Status

- Primary metric: subject-wise train-CV balanced accuracy.
- Required secondary metrics: PD sensitivity/recall, HC specificity/recall, F1,
  CV variability.
- Primary selector: pre-specified gates -> balanced accuracy -> near-tie
  parsimony.
- Final threshold: train-CV only, frozen before held-out test.

## Required Next Detail

Add source-level evidence from diagnostic AI reporting, medical prediction model
guidelines, and general model-selection literature.
