# Hjorth QC Citation Map

| Methodological claim | Primary citation keys | Secondary citation keys | Strength | Notes |
|---|---|---|---|---|
| Clinical resting-state EEG analysis should include artifact identification before feature extraction. | Babiloni2020_IFCN_rsEEG | BigdelyShamlo2015_PREP | Very high | Main clinical EEG justification. |
| Bad-channel and bad-epoch handling are standard components of scalable EEG preprocessing. | BigdelyShamlo2015_PREP; Jas2017_Autoreject | Nolan2010_FASTER | High | Supports subject-channel QC and window rejection. |
| Peak-to-peak or amplitude-based bad-window rejection is a defensible EEG artifact handling strategy. | Jas2017_Autoreject | Nolan2010_FASTER | High | Especially useful for window-level QC. |
| Artifact thresholds should be estimated inside training/CV rather than using held-out test data. | Jas2017_Autoreject; Sklearn_CommonPitfalls_DataLeakage | Moons2025_PROBAST_AI | High | Autoreject supports CV-based thresholding; scikit-learn supports train-only fitting. |
| Channel-wise train-derived artifact thresholds are the primary threshold-family candidate. | Jas2017_Autoreject; Nolan2010_FASTER | BigdelyShamlo2015_PREP | Moderate-high | The threshold family is defensible; exact quantile/MAD constants are bounded candidates, not field standards. |
| Exact artifact threshold constants should be treated as bounded candidates rather than universal standards. | Jas2017_Autoreject; Nolan2010_FASTER | Sklearn_CommonPitfalls_DataLeakage | Moderate | EEG methods support thresholding, but exact constants vary by data and must be pre-specified or selected within train-CV. |
| Transient or large-amplitude artifacts are not guaranteed to be removed by band-pass filtering alone. | Chang2020_ASR; Babiloni2020_IFCN_rsEEG | Nolan2010_FASTER | High | ASR addresses transient/large-amplitude artifacts. |
| Hjorth features are sensitive to variance and temporal derivatives. | Hjorth1970_TimeDomain; Hjorth1973_PhysicalSignificance | Vidaurre2009_TDP_BCI | High | Follows from the mathematical definition of Hjorth features. |
| Complete-window rejection is preferable to local spike replacement for derivative-based Hjorth features. | Hjorth1970_TimeDomain; Vidaurre2009_TDP_BCI; Jas2017_Autoreject | Nolan2010_FASTER | Moderate | Design rationale inferred from derivative dependence plus established bad-window rejection practice. Do not overstate as universal proof. |
| ASR/ICA/AutoReject can be used as sensitivity analyses. | Chang2020_ASR; Jas2017_Autoreject | Nolan2010_FASTER | High | Do not make correction-based methods primary unless explicitly selected before formal evaluation. |
| Parkinson's disease EEG classification using Hjorth features has direct precedent. | Coelho2023_PD_Hjorth | Safi2021_AD_Hjorth; Cecchin2010_HjorthSeizure | Medium | Feature-family precedent, not artifact-policy authority. |
| Held-out test data must remain blind to preprocessing, feature selection, model selection, and hyperparameter selection. | Sklearn_CommonPitfalls_DataLeakage; Moons2025_PROBAST_AI | Jas2017_Autoreject | High | Central to clinical ML validity. |

## Reference-Priority Rules

- Do not cite low-quality Hjorth classification papers as if they establish preprocessing consensus.
- Use Hjorth clinical classification papers mainly to justify the feature family.
- Use clinical EEG guidelines and EEG preprocessing methods papers to justify artifact/QC policy.
- Mark inferred claims explicitly. Complete-window rejection over local sample replacement is a conservative design rationale, not a universal theorem.
- Treat arXiv/preprints as optional background only, not as primary methodological support.
