# Figure Captions

## Figure 1. Original / paper-like model-wise pipeline selection

Heatmap of the train-CV balanced accuracy for eligible model-wise candidates in
the original paper-like split. Each cell reports the frozen window/step
configuration, channel-selection rule, and band-selection rule for the
corresponding model and train-fitted scaler scope. Blank cells indicate models
that did not pass the pre-specified selection gates and were therefore retained
only as ineligible audit rows.

## Figure 2. Original / paper-like channel and band selection summary

Summary of selected channel counts and selected 2-Hz frequency bands among
eligible original-split candidates. The figure is descriptive: channel and band
selection were performed inside the train-CV pipeline and were not changed after
held-out test results were observed.

## Figure 3. Original / paper-like train-CV freeze table

Train-CV freeze table for all original-split model/scaler candidates. Eligible
rows show the selected pipeline configuration and CV balanced accuracy;
ineligible rows document model families that were evaluated but did not satisfy
the pre-specified gates. This preserves the model-comparison audit trail rather
than silently omitting failed model families.

## Figure 4. Original / paper-like within-model ensemble size-curve table

Train-CV-only ensemble size-curve summary for eligible original-split
per-model candidate pools. The smallest-within-one-standard-error parsimony rule
selected `k=1` for all eligible candidates, so the final test used best-single
per-model candidates rather than within-model ensembles.

## Figure 5. Original / paper-like held-out final-test performance

Held-out institution final-test performance for the approved original-split
per-model best-single candidates. Balanced accuracy, accuracy, HC recall
(specificity), and PD recall (sensitivity) are reported at the subject level.
The row set was fixed before final-test execution.

## Figure 6. Expanded model-wise pipeline selection

Heatmap of the train-CV balanced accuracy for eligible model-wise candidates in
the expanded split, where the larger Iowa/UI cohort was used for training and
the Jim/UNM cohort was held out for final testing. Each cell reports the frozen
window/step, channel-selection, and band-selection rule.

## Figure 7. Expanded channel and band selection summary

Summary of selected channel counts and selected 2-Hz frequency bands among
eligible expanded-split candidates. The selected bands concentrated mainly in
low-frequency and alpha-range bins, but the figure should be interpreted as a
train-CV feature-selection summary rather than a disease-biomarker claim.

## Figure 8. Expanded train-CV freeze table

Train-CV freeze table for all expanded-split model/scaler candidates. Eligible
and ineligible rows are both retained to show which model families passed the
pre-specified gates under the expanded training cohort.

## Figure 9. Expanded within-model ensemble size-curve table

Train-CV-only within-model ensemble size-curve summary for eligible
expanded-split candidate pools. As in the original split, the parsimony rule
selected `k=1` for every eligible pool, supporting best-single per-model final
testing.

## Figure 10. Expanded held-out final-test performance

Held-out Jim/UNM final-test performance for the approved expanded-split
per-model best-single candidates. The expanded split reached the highest
held-out balanced accuracy with CatBoost under both global and channel-wise
train-fitted scaling. These results are reported as external-site performance
for the pre-approved target set, not as a post-hoc model-selection step.

