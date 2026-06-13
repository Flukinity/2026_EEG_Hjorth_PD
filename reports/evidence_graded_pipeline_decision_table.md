# Evidence-Graded Pipeline Decision Table

Status: pre-formal-run decision table derived from the evidence-expansion policy.
No held-out final test, feature DB rebuild, or model training was run to produce
this table.

| Pipeline component | Revised decision | Distance tier | Evidence level | Status | Required implementation |
|---|---|---:|---:|---|---|
| 0.3-30 Hz filtering | Keep | 0-2 | B | Paper-faithful primary candidate | Preserve in primary feature extraction. |
| 0.3-40 Hz filtering | Keep only as sensitivity | 2-4 | C | Frequency-range sensitivity | Pre-register before running. |
| 0-30 Hz 2-Hz bins | Keep | 0-2 | B | Paper-faithful representation | Keep as `repr_2hz_0_30`. |
| Canonical EEG bands | Add | 1-3 | B | Comparator/sensitivity | Build `repr_canonical_bands` artifact. |
| Band-rule candidates | Keep bounded set | 3-7 | C | Bounded train-CV candidate | Compare `bandall`, `bandelbowmin3`, `bandk3`, `bandk4` inside train-CV only. |
| Train-fitted robust scaling | Promote | 5-8 | A/B | Primary preprocessing | Build `trainfit_robust` from unscaled filtered signals. |
| Global vs channel-wise robust scaling | Keep as bounded candidates | 5-8 | C | Bounded preprocessing candidate | Pre-specify `global` and `channelwise`; select via train-CV only. |
| Site-wise robust scaling | Demote | 5-8 | B if sensitivity; E if primary | Transductive sensitivity only | Rename/report as `transductive_sitewise`; block primary use. |
| No post-filter scaling | Add optional sensitivity | 5-8 | C | Sensitivity | Use only if `filtered_unscaled` diagnostics support plausibility. |
| Train-only ComBat/harmonization | Optional later | 5-7 | C | Bounded candidate only | Do not implement before current trainfit scaler unless separately approved. |
| Pooled/held-out-inclusive ComBat | Reject primary | 5-8 | E | Not primary | Block in primary pipeline. |
| No extra artifact rejection | Reframe | 0-4 | C | Paper-faithful minimal-QC baseline | Do not call clean; pair with QC sensitivity. |
| Window-level rejection | Add bounded QC | 3-4 | B/C | QC sensitivity / primary family candidate | Use train-fitted channel-wise thresholds; report rejected fraction. |
| Subject-channel QC | Add bounded QC | 3-4 | B/C | QC sensitivity / reporting | Report subject/channel removal or flag rates. |
| ICA/ASR/AutoReject | Sensitivity only | 3-4 | B/C | Artifact-correction sensitivity | Do not make primary unless fully pre-specified and approved. |
| Zeroing/replacement/concatenation before Hjorth | Reject | 3-8 | B | Hard guardrail | Assert no sample patching or fragment concatenation before Hjorth. |
| Window/step grid | Keep bounded | 3-8 | C | Bounded train-CV candidate | Select in subject-wise train-CV; log segment density/overlap. |
| Subject-wise grouping | Keep mandatory | 3-8 | A | Hard validation rule | Assert all windows from a subject remain in one fold/split. |
| Held-out-site isolation | Keep mandatory | 5-8 | A | Hard validation rule | No held-out use for tuning, thresholds, feature selection, model selection, or search revision. |
| Channel cumulative threshold | Keep bounded | 3-7 | C | Bounded candidate | Compare limited candidates; log stability. |
| Channel elbow/stability | Keep with stability check | 3-7 | B/C | Candidate generator + stability filter | Summarize fold/seed stability. |
| Minimum channel count | Keep as guardrail | 3-7 | C | Biological plausibility guardrail | Pre-specify min count; no held-out tuning. |
| Feature selection train-CV only | Keep mandatory | 6-8 | A | Hard leakage rule | Enforce fold-level feature logs. |
| Per-model pipeline selection | Promote | 6-8 | B | Primary selection design | Run each classifier with its own train-CV pipeline selection. |
| GB3 grouping | Demote | 0-8 | C/D | Historical/exploratory | Do not use as primary unless rerun model-wise. |
| all6 grouping | Demote | 6-8 | C/D | Historical/exploratory | Replace with model-wise table. |
| Ten-model candidate list | Keep | 6-8 | B/C | Pre-specified model pool | LR, shrinkage LDA, GNB, KNN, SVM, RF, ExtraTrees, LGBM, XGB, CatBoost. |
| KNN/GNB baseline | Keep but restrict | 6-8 | B/C | Baseline models | All-feature or bounded performance grids; no native-importance interpretation. |
| RF/ExtraTrees | Keep | 6-8 | B | Randomized tree comparator | Interpret ExtraTrees with RF family. |
| Cross-model ensemble | Secondary only | 8 | C | Sensitivity | Run after per-model freeze only. |
| RandomizedSearchCV | Keep | 8-9 | A/B | HPO method | Use pre-specified spaces and budgets. |
| Log-uniform scale parameters | Keep | 8-9 | B | HPO implementation rule | Use in `literature_bounded`. |
| `n_candidates=25` | Demote | 8-9 | C | Pilot/provisional only | Do not use for formal freeze. |
| `n_candidates=60` | Keep | 8-9 | C | Freeze-ready budget if feasible | Use for formal train-CV when feasible. |
| `n_candidates=50` | Reframe | 8-9 | C | Reduced-budget sensitivity | Label explicitly if used. |
| Boundary concentration check | Keep mandatory | 8 | B | Freeze diagnostic | Add pass/fail and boundary summary before freeze. |
| Seed stability | Keep mandatory if feasible | 6-8 | B | Freeze diagnostic | Run 3-5 seeds for final candidates or disclose limitation. |
| Balanced accuracy primary | Keep | 6-8 | B | Primary metric | Report with PD sensitivity, HC specificity, F1, CV variability. |
| Gate thresholds | Keep but downgrade | 6-8 | C | Project-specific overfit/underfit guard | Freeze before comparison; train-CV only. |
| `gate_additive` | Demote | 8 | C | Sensitivity/rescoring | Do not use as primary selector. |
| Multiplicative score | Keep only sensitivity | 8 | C | Sensitivity/rescoring | Robustness/rescoring only. |
| `gate_ba_parsimony` | Promote | 6-8 | B/C | Primary selector | Implement and store selected rule in output. |
| Train accuracy gate | Keep carefully | 8 | C | Underfit guard only | Minimum guard, not ranking bonus. |
| Final threshold | Freeze train-CV only | 6-8 | A | Hard validation rule | Save threshold table before held-out run. |
| Calibration | Add if probabilities used | 6-8 | B/C | Secondary/exploratory | Report Brier/calibration if feasible. |
| Best single vs ensemble | Promote best single | 8 | B/C | Primary comparison | Always output best-single result. |
| `ens3/ens5` | Demote | 8 | D/C | Fixed-size sensitivity point only | Replace with ensemble-size curve. |
| Ensemble-size curve | Add | 8 | B/C | Pruning sensitivity | Include k=1, pre-specify Kmax, choose smallest near-tied k. |
| No model-family cap/diversity cap | Keep unless pre-approved | 8 | C | Descriptive only | Report composition; do not force family balance post hoc. |

## Items Still Requiring Implementation Before Formal Run

- Canonical-band feature artifact.
- Formal `trainfit_robust` feature DBs using accepted QC/scaler candidates.
- `gate_ba_parsimony` runner usage as primary.
- `literature_bounded` search profile verification and boundary concentration summaries.
- Best-single candidate output.
- Ensemble-size curve output.
- Fold-level artifact threshold/scaler/feature-selection provenance.
