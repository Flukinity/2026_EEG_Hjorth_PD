# Near-Tie and Seed-Stability Policy

Status: draft policy for user review before running additional stability jobs.

## Why This File Exists

The formal model-wise train-CV aggregation is complete, but the final model is
not frozen. Existing project documents already require balanced accuracy,
pre-specified gates, near-tie parsimony, and seed-stability review. They do not
fully specify the execution rule for the near-tie set after aggregation. This
file records the proposed rule before any additional stability runs or held-out
final-test evaluation.

## Local Policy Alignment Check

Already documented:

- `docs/decisions.md`: use balanced accuracy with pre-specified gates and
  near-tie parsimony as the preferred formal selection policy.
- `reports/model_wise_execution_plan.md`: start with seed 42 and run seed
  stability only after provisional per-model winners are selected.
- `reports/model_wise_execution_plan.md`: choose simpler near-tied candidates
  after the per-model candidate pool is frozen.
- `docs/project_status.md`: next phase is near-tie/stability review, not
  held-out final testing.

Gap found:

- The exact near-tie/stability target rule was not sufficiently specified.
- This must be fixed before additional stability jobs to avoid post-hoc
  target selection.

## Evidence Snapshot

| Methodological point | Supporting source | Evidence role | Caveat |
|---|---|---|---|
| Hyperparameter/model selection using the same CV score used for final evaluation can be optimistic. | scikit-learn nested-vs-non-nested CV example; Cawley and Talbot 2010 as cited there | Supports keeping held-out test blind and treating train-CV selection as model-selection evidence, not final unbiased performance. | Our current workflow uses held-out institution final test after freeze rather than fully nested CV for every comparison. |
| Cross-validation score uncertainty can make top-ranked models practically tied. | Bates, Hastie, and Tibshirani 2021; Yates et al. 2022 CV primer | Supports near-tie/parsimony instead of blindly selecting the numerically highest mean CV score. | CV fold scores are correlated, so uncertainty estimates should be treated as selection heuristics, not formal p-values. |
| Parsimonious selection rules such as modified one-standard-error rules are used to mitigate overfitting from score-estimation uncertainty. | Yates et al. 2022 CV model-selection primer; classic one-standard-error rule tradition from statistical learning | Supports a one-SE-style near-tie set followed by simpler/stabler candidate preference. | Not EEG-specific; use as general model-selection methodology. |
| Custom selection strategies can balance cross-validated score against other criteria. | scikit-learn `refit=callable` / custom refit strategy documentation | Supports explicit rule-based selection rather than ad hoc manual picking. | Software documentation, not biomedical evidence. |
| Random seed can affect ML results; repeated-seed checks are useful in unstable small-sample settings. | Random-seed stability literature and small-sample scientific ML stability-selection work | Supports seed-stability checks after provisional winner selection. | No universal number of seeds is established for this EEG-Hjorth-PD setting. |

Reference links used for this policy draft:

- scikit-learn nested vs non-nested CV:
  <https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html>
- scikit-learn custom refit strategy:
  <https://scikit-learn.org/stable/auto_examples/model_selection/plot_grid_search_digits.html>
- Bates, Hastie, Tibshirani 2021, cross-validation uncertainty:
  <https://arxiv.org/abs/2104.00673>
- Yates et al. 2022, CV model-selection primer and modified one-SE rule:
  <https://arxiv.org/abs/2203.04552>

## Proposed Near-Tie Rule

Apply separately within each formal comparison condition:

- paper/original global scaling
- paper/original channel-wise scaling
- expanded global scaling
- expanded channel-wise scaling

Candidate universe:

- Only rows from `reports/formal_modelwise_train_cv_aggregate.csv`.
- Only `result_status == "completed"`.
- Only rows with `final_test_skipped == True`.
- Do not include invalidated, recursive-channel-drop, grouped GB3/all6, or
  pre-alignment outputs.

Primary near-tie screen:

1. Identify the highest mean subject-level CV balanced accuracy within the
   condition.
2. Estimate score uncertainty from the recorded CV standard deviation. If the
   number of CV folds is explicitly available, use:

   `near_tie_margin = cv_std_best / sqrt(n_folds)`

   If the fold count is not encoded in the aggregate, compute the table using
   a clearly labeled assumed fold count from the runner configuration and flag
   it in the output.
3. Include rows with:

   `best_cv_ba - row_cv_ba <= near_tie_margin`

4. If no additional row is selected by the one-SE-style rule, keep the top row
   only and report that there was no near-tie under the pre-specified screen.

Secondary reporting sensitivity, not primary:

- Also produce a descriptive `delta_0p01` column showing whether a row is
  within 0.01 balanced accuracy of the condition winner.
- This 0.01 threshold is not a field-standard rule and should not override the
  one-SE-style primary screen.

Parsimony order inside the near-tie set:

1. Lower CV standard deviation.
2. Lower train-validation gap.
3. Simpler feature setting:
   - fewer bands if balanced accuracy is near-tied;
   - fewer channels if biologically plausible and not extreme low-channel;
   - `bandall` may be favored only if performance is near-tied and it avoids
     unstable band-selection claims.
4. Simpler model family when performance/stability is near-tied.

This parsimony rule is a selection heuristic, not a claim that one model is
statistically significantly better than another.

## Proposed Seed-Stability Target Rule

Run seed stability only for the near-tie set, not for every completed row.

Minimum stability run:

- Keep seed 42 as the already completed base run.
- Add two pre-specified seeds, e.g. 123 and 2026, for each near-tie target.
- Report mean CV balanced accuracy, seed SD, min/max, mean CV fold SD, and
  whether the selected feature/model setting changes.

Escalation rule:

- If the top candidate remains best or practically tied and seed SD is small
  relative to the near-tie margin, freeze can be proposed.
- If the winner changes across seeds or seed SD is larger than the observed
  top-vs-runner-up margin, either:
  - expand to a pre-specified 5-seed check if compute allows, or
  - report the result as unstable and avoid a strong model-family claim.

Do not:

- Choose seeds after seeing held-out final-test performance.
- Add or remove targets based on held-out final-test performance.
- Relax gates based on seed-stability results without a new user-approved
  policy note.

## Current Aggregate Implication

From the current aggregate, expected stability targets are likely to include:

- paper/original global and channel:
  - LDA `chelbowmin10/bandk4`;
  - LogReg rows tied in mean CV balanced accuracy but with larger CV SD.
- expanded global:
  - CatBoost `chcum60min10/bandk4`;
  - ExtraTrees near-tie rows should be checked by the one-SE-style rule.
- expanded channel:
  - ExtraTrees `chcum60min10/bandk3`;
  - CatBoost candidates should be included only if they fall inside the
    one-SE-style near-tie screen.

The exact target list should be generated by script from the aggregate, not
manually typed from the report.

## Decision Needed Before Running

Approve or revise this policy:

- Primary near-tie screen: one-SE-style margin from the condition winner's CV
  score uncertainty.
- Descriptive sensitivity only: within 0.01 balanced accuracy.
- Initial seed-stability set: base seed 42 plus seeds 123 and 2026.
- Escalate to 5 seeds only if the 3-seed check is unstable or rank-flipped.

