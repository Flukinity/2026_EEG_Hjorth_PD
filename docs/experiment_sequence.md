# Proposed Experiment Sequence

Clinical/research decisions requiring user input are marked with **User decision required**.

1. Data inventory and schema audit
   - Confirm raw formats, subject IDs, recordings, labels, sessions, sample rates, units, and channel names.

2. Cohort and label definition review
   - **User decision required:** clinical cohort definition.
   - **User decision required:** label/outcome definition.
   - **User decision required:** inclusion/exclusion criteria.

3. Prediction time and observation window confirmation
   - **User decision required:** index/prediction time.
   - **User decision required:** prediction horizon if applicable.
   - **User decision required:** observation window and recording condition.

4. Leakage risk review
   - Apply `docs/leakage_checklist.md`.
   - Freeze known leakage controls before modeling.

5. Patient-level split validation
   - Confirm all windows/segments from one subject remain in the same split.
   - Confirm repeated recordings are not split across train/test.
   - **User decision required:** split strategy if ambiguous.

6. Majority-class or simple heuristic baseline
   - Establish a transparent baseline before complex models.
   - Record subject-level metrics.

7. Logistic regression or interpretable baseline
   - Use simple regularized model with grouped CV.
   - Compare to majority/heuristic baseline.

8. Tree-based baseline if tabular data is available
   - Use Random Forest or gradient boosting as a controlled next step.
   - Use one-factor changes for diagnostics, but reserve final model selection
     for a pre-specified constrained pipeline-level inner-CV search when
     interaction effects are plausible.

9. Metric table generation
   - **User decision required:** primary metric priority.
   - Report accuracy, sensitivity/PD recall, specificity/HC recall, F1, and CV variance.

10. Calibration analysis
   - Check probability calibration if probabilities are used clinically.
   - Do not calibrate on held-out test.

11. Subgroup analysis
   - **User decision required:** clinically meaningful subgroups.
   - Check minimum subgroup sizes.

12. Controlled pipeline improvements
   - First screen individual factors: window/step, channel removal, band count, model family, hyperparameters, threshold.
   - Then evaluate a small pre-specified factorial/pipeline-level search inside
     subject-wise inner CV before final selection.
   - Preserve experiment logs and exact file tags.
   - Before moving downstream, confirm the current stage is freeze-ready:
     artifact/split audit, window/step segment-density check, adversarial drop
     rationale, channel/band biological plausibility, search-space adequacy,
     ensemble-pool health, and seed stability.
   - After selecting the final pipeline, run ablations for explanation rather
     than for re-selection.

13. Final test evaluation only after model selection is frozen
   - **User decision required:** final threshold choice.
   - **User decision required:** final claim strength.
   - Confirm exact artifact paths, selected settings, CV threshold, and
     reportable metric priority are locked before running the held-out test.
   - Generate frozen tables/figures and limitations.
