# Literature Search Expansion Policy

Status: repository-local copy of the evidence-expansion policy applied to the
EEG-PD Hjorth pipeline. Use this file before freezing preprocessing, feature
selection, HPO, model selection, thresholds, or ensemble policy.

## Evidence Ladder

When direct EEG-Hjorth-PD evidence is absent, expand outward and explicitly
downgrade indirect evidence:

1. EEG-Hjorth-PD direct evidence.
2. EEG-PD or Parkinson resting-state EEG ML evidence.
3. Clinical EEG diagnosis / neurodegenerative EEG evidence.
4. General EEG classification / BCI / sleep / emotion / pain / seizure EEG evidence using similar features or preprocessing.
5. EEG preprocessing / artifact handling / referencing / channel-selection reviews or guidelines.
6. Multi-site neurophysiology / MEG / qEEG harmonization evidence.
7. Medical ML / diagnostic AI reporting, validation, leakage, and model-selection guidance.
8. Similar small-n, high-dimensional, tabular biomedical ML.
9. General ML / HPO / ensemble / feature-selection literature.
10. Official implementation documentation.
11. Preprints, blogs, tutorials, or project-internal experience.

## Evidence Levels

| Level | Meaning | Allowed use |
|---|---|---|
| A | Direct and strong evidence, peer-reviewed/guideline, no leakage risk | Primary protocol, required reporting rule |
| B | Indirect but defensible evidence from EEG, clinical EEG, medical ML, or adjacent neurophysiology | Primary for general validity rules; bounded/sensitivity for signal-specific choices |
| C | Heuristic or resource-bounded choice | Pre-specified bounded candidate, train-CV-selected sensitivity |
| D | Weak evidence, arXiv/internal/project-experience dominated | Exploratory only |
| E | Dangerous/post-hoc/leakage-prone | Reject as primary; rerun or reframe |

## Wording Rules

- A/B: may support primary if no leakage risk and claim is not over-specific.
- C: do not write "standard", "validated", or "optimal"; write "pre-specified bounded candidate".
- D: exploratory only.
- E: not primary.
- Project-internal results may support train-CV-selected choices, never field-standard claims.

## Immediate Consequences For This Project

- Formal primary preprocessing must use train-fitted robust scaling artifacts built from unscaled filtered signals.
- Site-wise scaling using held-out-site distribution is transductive sensitivity only.
- No-channel-drop is primary; recursive/adversarial channel drop is exploratory domain-shift sensitivity only.
- `0.3-30 Hz / 2-Hz bins` is paper-faithful primary; canonical EEG bands should be built as comparator.
- Formal model selection is model-wise, not grouped `GB3`/`all6`.
- Primary selector is `gate_ba_parsimony`: pre-specified gates -> balanced accuracy -> near-tie parsimony.
- `gate_additive` and multiplicative scores are sensitivity/rescoring only.
- Best single candidate is primary; ensembles are sensitivity via an ensemble-size curve after candidate freeze.
- Held-out final test runs only once after protocol freeze.
