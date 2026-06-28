# EEG–GSP AD/PD Literature Pack for Codex Handoff

> Purpose: This file summarizes method-relevant EEG–GSP / graph-based AD and PD papers so Codex does **not** need to spend the next session doing broad literature search.  
> Intended use: paste this file into the project or provide it as context, then ask Codex to create/update the project design document for a **GSP extension / phase 2** after the current EEG–PD Hjorth/GDBM project finishes.

---

## 0. Scope and guardrails

Current project context assumed by the user:

- Current target: EEG–Parkinson's disease classification.
- Current feature direction: Hjorth parameters and related handcrafted features.
- Current model direction: GDBM and other classifiers/models.
- This literature pack is **not** a command to rewrite the current project.
- The next step should be a design document only: no code changes, no experiment execution, no result file edits.

This pack focuses on method components that can inform an interpretable EEG–GSP extension:

- EEG graph construction
- Graph Fourier Transform (GFT)
- Graph Wavelet Transform (GWT)
- graph spectral energy / graph smoothness / graph total variation
- graph construction ablations
- subject-wise validation and leakage control
- comparison/fusion with existing Hjorth/PSD features

---

## 1. Executive summary for the project

### 1.1 What to take from the literature

1. **Start with classical baselines.**  
   Do not jump directly to GNNs. First compare:
   - Hjorth only
   - PSD/bandpower only
   - GSP only
   - Hjorth + GSP
   - Hjorth + PSD + GSP

2. **Use GSP as an interpretable feature layer.**  
   The main advantage is not simply higher accuracy. The useful outputs are graph-frequency energy, low/high graph-frequency ratios, graph smoothness, graph total variation, and spatial-frequency signatures by disease group.

3. **Treat AD papers as feature-engineering references.**  
   AD has more direct EEG–GSP feature papers. Use them to design GFT/GWT feature extractors, but do not let AD become the main project target unless AD data is actually available and compatible.

4. **Treat PD graph papers as validation and task-design references.**  
   PD-specific EEG–GSP work is thinner and often graph-learning/GNN rather than pure GSP. PD studies emphasize task-related EEG, voice-related EEG, graph learning, subject-wise validation, and the risk that realistic performance may be far below 99%.

5. **Subject-level split is non-negotiable.**  
   Segment-wise random split can produce inflated results if epochs from the same subject appear in train and test. Use subject-wise split / GroupKFold / leave-one-subject-out CV when possible.

---

## 2. AD / Alzheimer's disease EEG–GSP references

### Paper AD-1. Graph based novel features for detection of Alzheimer's disease using EEG signals

**Citation**  
Ramnivas Sharma, Hemant Kumar Meena. *Graph based novel features for detection of Alzheimer's disease using EEG signals*. Biomedical Signal Processing and Control, Volume 103, May 2025, 107380. DOI: 10.1016/j.bspc.2024.107380.  
Source: https://www.sciencedirect.com/science/article/pii/S1746809424014381

**Source status**  
Official ScienceDirect page found. Abstract/highlights available; full implementation details may require full-text access.

**What the paper claims**

- Uses graph signal processing concepts for EEG-based AD detection.
- Evaluates GFT and GWT graph-based features.
- Compares ML classifiers and deep learning.
- Reports very high classification performance in the paper abstract/highlights.

**Method elements to extract**

- EEG to graph signal representation.
- GFT-based features.
- GWT-based features.
- Statistical summaries of graph spectral/wavelet coefficients:
  - mean
  - max
  - min
  - median
  - standard deviation
  - kurtosis
  - skewness, if available
- Classifier comparison:
  - RF
  - SVM
  - CNN/deep model, depending on details

**Project translation**

Use this paper as the main reference for a **minimal GSP feature baseline**:

```text
EEG epoch
→ optional frequency-band filtering
→ channel graph or graph representation
→ graph Laplacian
→ GFT coefficients
→ graph-frequency energy/statistical features
→ classical classifier
```

Recommended first implementation for the current project:

```text
GFT features only first:
- low graph-frequency energy
- mid graph-frequency energy
- high graph-frequency energy
- low/high ratio
- graph spectral entropy
- graph smoothness xᵀLx
- graph total variation
```

GWT should be marked as **Phase 2 / optional** because it adds implementation burden.

**Cautions**

- Do not set 99% accuracy as the target just because this paper reports high values.
- Check whether the paper used subject-wise validation. If unclear, mark as a limitation.
- Small EEG datasets and segment-level leakage can inflate results.

---

### Paper AD-2. Flexible and Explainable Graph Analysis for EEG-based Alzheimer's Disease Classification

**Citation**  
Jing Wang, Jun-En Ding, Feng Liu, Elisa Kallioniemi, Shuqiang Wang, Wen-Xiang Tsai, Albert C. Yang. *Flexible and Explainable Graph Analysis for EEG-based Alzheimer's Disease Classification*. arXiv:2504.01329, 2025.  
Source: https://arxiv.org/abs/2504.01329

**Source status**  
arXiv preprint and HTML available. Good for method structure and graph construction ideas.

**What the paper does**

- Proposes a Flexible and Explainable Gated Graph Convolutional Network (GGCN) with MOTPE hyperparameter tuning.
- Uses PSD features across EEG frequency bands.
- Constructs graphs using PLI and PLV connectivity, followed by nearest-neighbor sparse graph construction.
- Reports ROC/AUC above 0.9 for moderate-to-severe dementia classification and interprets adjacency matrices, especially frontal/parietal differences.

**Method elements to extract**

Pipeline described in the paper:

```text
EEG preprocessing / cleaning
→ PSD calculation for each time window and band
→ PSD standardization
→ connectivity matrix using PLI or PLV
→ unsupervised nearest-neighbor sparse graph
→ one or several GGCN blocks
→ pooling
→ classification layer
→ adjacency interpretation
```

Graph construction details to borrow:

- PLI graph
- PLV graph
- nearest-neighbor sparse graph
- band-specific graph construction
- adjacency-based explainability

**Project translation**

Use this paper for **graph construction design**, not as the first model target.

Recommended graph ablation candidates:

```text
1. electrode distance graph
2. Pearson correlation graph
3. coherence graph
4. PLV graph
5. PLI graph
6. kNN sparsified graph
7. thresholded weighted graph
8. learned graph, optional/future
```

Recommended caution language:

- PLI can reduce zero-lag coupling / volume conduction effects compared with simple correlation.
- Correlation graph is easy but vulnerable to common reference and volume conduction.
- kNN/threshold parameters must be chosen inside the train fold only.

**Cautions**

- This is GNN/GGCN, not pure GSP.
- Use for graph construction/explainability ideas, not as the first GSP baseline.

---

### Paper AD-3. Balancing Spectral, Temporal and Spatial Information for EEG-based Alzheimer's Disease Classification

**Citation**  
Stephan Goerttler, Fei He, Min Wu. *Balancing Spectral, Temporal and Spatial Information for EEG-based Alzheimer's Disease Classification*. EMBC 2024 / arXiv:2402.13523. DOI listed by EMBC sources: 10.1109/EMBC53108.2024.10782936.  
Sources:  
- https://arxiv.org/abs/2402.13523  
- https://pureportal.coventry.ac.uk/en/publications/balancing-spectral-temporal-and-spatial-information-for-eeg-based/

**Source status**  
arXiv and conference metadata available.

**What the paper does**

- Studies the relative importance of spectral, temporal, and spatial information for EEG-based AD classification.
- Finds spatial information more important than temporal information and roughly as important as spectral information in their setup.
- On the larger second dataset, replacing part of spectral information with spatial information increased accuracy by about 1.1%.

**Project translation**

Use this as the rationale for **feature ablation** rather than a model recipe.

Recommended ablations:

```text
- temporal/Hjorth only
- PSD/bandpower only
- GSP spatial feature only
- Hjorth + GSP
- PSD + GSP
- Hjorth + PSD + GSP
```

For the current project, Hjorth features can play the role of a time-domain handcrafted baseline, while GSP features add spatial graph-frequency information.

---

## 3. PD / Parkinson's disease EEG graph/GSP references

### Paper PD-1. Advancing EEG Analysis: A Novel Graph Signal Processing Approach for Optimal Feature Extraction in Parkinson's Disease Detection

**Citation**  
Anuraj K., Vivek Menon. *Advancing EEG Analysis: A Novel Graph Signal Processing Approach for Optimal Feature Extraction in Parkinson's Disease Detection*. IEEE Sensors Journal, 2025. DOI: 10.1109/JSEN.2025.3618310.  
Sources found:  
- https://www.researchgate.net/publication/396553524_Advancing_EEG_Analysis_A_Novel_Graph_Signal_Processing_Approach_for_Optimal_Feature_Extraction_in_Parkinson%27s_Disease_Detection  
- https://www.semanticscholar.org/paper/a1884275c5f409472df4e416b5defd3c77e3ddf2

**Source status**  
Official IEEE full text was not directly verified here. ResearchGate/Semantic Scholar metadata found. Treat implementation details as **lower confidence until the official paper/PDF is obtained**.

**What appears to be proposed**

- Single-channel EEG is transformed into a graph via a visibility graph approach.
- Pooling is used in the graph construction/representation pipeline.
- A GSP-based vertex-frequency representation is used as a discriminative feature representation.
- ResNet-50 / Vision Transformer classifiers are reportedly used for PD detection.

**Project translation**

This is not the same as electrode-channel GSP. It should be a separate optional branch:

```text
single-channel EEG segment
→ visibility graph or horizontal visibility graph
→ graph representation
→ vertex-frequency representation
→ classifier
```

Recommended status in project:

- Mark as `optional PD branch`.
- Do not mix with electrode graph GFT features.
- Only explore after the simpler electrode-graph GFT baseline is documented and implemented.

**Cautions**

- Lower source confidence until official IEEE paper/PDF is checked.
- May require image-like feature maps and deep classifiers, which could distract from interpretable GSP baseline.

---

### Paper PD-2. An interpretable model based on graph learning for diagnosis of Parkinson's disease with voice-related EEG

**Citation**  
Shuzhi Zhao, Guangyan Dai, Jingting Li, et al. *An interpretable model based on graph learning for diagnosis of Parkinson's disease with voice-related EEG*. npj Digital Medicine 7, Article 3, 2024. DOI: 10.1038/s41746-023-00983-9.  
Sources:  
- https://www.nature.com/articles/s41746-023-00983-9  
- https://pubmed.ncbi.nlm.nih.gov/38182737/

**Source status**  
Official Nature/npj Digital Medicine article available.

**What the paper does**

- Uses event-related / voice-related EEG from a vocal pitch regulation task, rather than only resting-state EEG.
- Proposes GSP-GCNs: graph signal processing + graph convolutional networks.
- Incorporates local and global graph information from single-hop and multi-hop networks.
- Uses PCC and PLV graph variants.
- Reports average classification accuracy around 90.2% and improved performance over non-graph deep learning models.
- Provides interpretability via large-scale EEG network distributions and microstate/topographic analysis, highlighting left ventral premotor cortex, superior temporal gyrus, and Broca's area.

**Method elements to extract**

- PCC graph and PLV graph construction.
- Single-hop and multi-hop networks.
- k-nearest-neighbor graph generation.
- GSP module to collect collaborative graph information.
- GCN module to learn graph structure / aggregate neighboring nodes.
- 5-fold CV evaluation.
- Interpretability via saliency/topographic maps and microstate correspondence.

**Project translation**

Use this paper for PD-specific graph intuition, but do not copy the full deep GSP-GCN architecture at first.

Useful ideas for the current project:

```text
- PD may benefit from task-related EEG more than resting-state EEG.
- PLV/PCC graph variants are plausible graph construction candidates.
- single-hop vs multi-hop graph information can become a later extension.
- interpretability should connect graph patterns to neurophysiological regions or networks, not only accuracy.
```

Recommended status:

- `reference for PD graph-learning and interpretability`
- `not first-phase implementation target`

---

### Paper PD-3. Parkinson's Disease Detection from Resting State EEG using Multi-Head Graph Structure Learning with Gradient Weighted Graph Attention Explanations

**Citation**  
Christopher Neves, Yong Zeng, Yiming Xiao. *Parkinson's Disease Detection from Resting State EEG using Multi-Head Graph Structure Learning with Gradient Weighted Graph Attention Explanations*. arXiv:2408.00906, 2024; later conference version in MLCN 2024 / LNCS 15266.  
Sources:  
- https://arxiv.org/abs/2408.00906  
- https://link.springer.com/chapter/10.1007/978-3-031-78761-4_1

**Source status**  
arXiv and Springer metadata found.

**What the paper does**

- Uses resting-state EEG for PD detection.
- Proposes a GNN with structured global convolutions, contrastive learning, multi-head graph structure learning, and gradient-weighted graph attention explanations.
- Evaluated on the UC San Diego PD EEG dataset.
- Reports 69.40% detection accuracy in subject-wise leave-one-out cross-validation.

**Project translation**

This is very useful as a **realistic validation benchmark**.

Key takeaway:

- If subject-wise validation is strict, PD EEG graph classification may produce modest performance, not 99%.
- Use this to discipline expectations and avoid overfitting/leakage.
- Subject-wise leave-one-out CV should be considered for small PD datasets.

Recommended status:

- `reference for subject-wise evaluation and explainability`
- `future GNN baseline only after simple GSP feature baselines`

---

### Paper PD-4. Machine Learning-Based Detection of Parkinson's Disease From Resting-State EEG: A Multi-Center Study

**Citation**  
Anna Kurbatskaya, Alberto Jaramillo-Jiménez, John Fredy Ochoa-Gómez, Kolbjørn Brønnick, Alvaro Fernandez-Quilez. *Machine Learning-Based Detection of Parkinson's Disease From Resting-State EEG: A Multi-Center Study*. EMBC 2023; arXiv:2303.01389. DOI: 10.1109/EMBC40787.2023.10340700.  
Sources:  
- https://arxiv.org/abs/2303.01389  
- https://pubmed.ncbi.nlm.nih.gov/38083565/

**Source status**  
arXiv and PubMed metadata available.

**What the paper does**

- Uses resting-state EEG from 84 PD and 85 non-PD subjects pooled from four centers/datasets.
- Pipeline: preprocessing → PSD features from clinically validated frequency bands → feature selection → ML classifiers.
- Evaluates harmonization due to multi-center acquisition differences.
- Reports logistic regression performance improving from about 69.6% to 75.5% accuracy with harmonization + univariate feature selection, and final average global accuracy around 72.2%; center-wise balanced accuracies varied.

**Project translation**

This is one of the most important cautionary references for the current project.

Use it to justify:

```text
- PSD baseline must be included.
- Center effect can strongly affect PD EEG classification.
- Harmonization may matter if datasets come from multiple institutions.
- Accuracy in realistic PD rs-EEG settings may be around 70% rather than near-perfect.
- Patient/subject-level validation is more important than segment-level accuracy.
```

Recommended status:

- `reference for realistic PD EEG baseline`
- `reference for multi-center caution and harmonization`

---

### Paper PD-5. Phase synchronization analysis of EEG functional connectivity in Parkinson's disease

**Citation**  
Karthikeyan Rajagopal, Nafise Naseri, Fatemeh Parastesh, Farnaz Ghassemi, Sajad Jafari. *Phase synchronization analysis of EEG functional connectivity in Parkinson's disease*. Journal of Theoretical Biology, 598, 111997, 2025 / online 2024. DOI: 10.1016/j.jtbi.2024.111997.  
Source: https://www.sciencedirect.com/science/article/abs/pii/S0022519324002820

**Source status**  
ScienceDirect abstract/metadata found.

**What the paper contributes**

- Not a GSP classification paper, but useful for PD EEG graph construction and biomarker hypotheses.
- Uses phase synchronization / functional connectivity analysis in PD EEG.
- Graph-theory metrics include altered clustering/path-length/global network properties in PD vs control contexts.

**Project translation**

Use as hypothesis support for:

```text
- PLI/PLV/coherence graphs may be meaningful for PD.
- Graph metrics can be added as non-GFT graph features.
- PD analysis should consider band-specific connectivity differences.
```

Recommended status:

- `hypothesis/reference for PD functional connectivity graph features`
- `optional graph metrics baseline`

---

## 4. Recommended feature plan for the current EEG–PD Hjorth/GDBM project

### 4.1 Phase 1: no deep graph model, no GWT

Priority:

```text
1. PSD/bandpower baseline
2. Electrode distance graph GFT features
3. Pearson correlation graph GFT features
4. PLI/PLV graph feasibility check
5. Hjorth vs GSP vs Hjorth+GSP ablation
```

Do **not** implement GCN/GAT/GSP-GCN first. Those can obscure whether simple interpretable graph-frequency features help.

### 4.2 Minimal GFT feature extractor

Pipeline:

```text
EEG epoch or segment
→ bandpass filtering: delta / theta / alpha / beta / gamma
→ choose graph adjacency A
→ graph Laplacian L = D - A or normalized Laplacian
→ eigen-decomposition L = UΛUᵀ
→ GFT x_hat = Uᵀx
→ graph-frequency binning: low / mid / high
→ feature summary
→ classifier
```

Candidate features:

```text
- low graph-frequency energy
- mid graph-frequency energy
- high graph-frequency energy
- low/high energy ratio
- graph spectral entropy
- graph smoothness xᵀLx
- graph total variation
- per-band graph-frequency energy
- per-band graph smoothness
- optional region-level aggregation
```

### 4.3 GWT feature extractor

Status: **Phase 2 / optional**

```text
graph signal
→ graph wavelet transform
→ scale-wise coefficients
→ summary statistics
→ classifier
```

Do not start here unless the GFT baseline is stable.

### 4.4 Visibility graph PD branch

Status: **optional / separate branch**

```text
single-channel EEG segment
→ visibility graph or horizontal visibility graph
→ vertex-frequency representation or graph-level features
→ classifier
```

Keep this separate from electrode-graph GSP.

---

## 5. Recommended ablation matrix

### A. Existing baseline

```text
- Hjorth only
- current feature set only
- Hjorth + current feature set
- current GDBM setup
```

### B. GSP feature baseline

```text
- PSD only
- GSP only
- Hjorth + GSP
- PSD + GSP
- Hjorth + PSD + GSP
```

### C. Graph ablation

```text
- electrode distance graph
- Pearson correlation graph
- coherence graph
- PLV graph
- PLI graph
- kNN sparse graph
- thresholded weighted graph
```

### D. Frequency ablation

```text
- delta only
- theta only
- alpha only
- beta only
- gamma only
- full band
- band combinations
```

### E. Graph-frequency ablation

```text
- low graph frequency
- mid graph frequency
- high graph frequency
- low/high ratio
- graph spectral entropy
- graph smoothness
- graph total variation
```

### F. Disease extension

```text
- PD vs HC first
- AD vs HC later only if compatible AD data exists
- AD vs PD only if recording condition, channel montage, preprocessing, and label schema are compatible
```

---

## 6. Leakage and validation rules

### 6.1 Avoid

```text
- same subject's epochs in both train and test
- segment-wise random split as the main result
- computing adjacency on the entire dataset before split
- feature selection before split
- normalization before split
- choosing graph parameters using test fold information
- reporting accuracy only
```

### 6.2 Prefer

```text
- subject-wise split
- GroupKFold
- leave-one-subject-out CV for small datasets
- nested CV if tuning graph parameters
- patient-level aggregation metric
- accuracy, balanced accuracy, AUC, sensitivity, specificity, F1
- confusion matrix
- center effect check if center/site information exists
```

---

## 7. How Codex should use this file

Codex should not re-do broad literature search unless explicitly instructed. Codex should:

1. Read the current repository and session handoff.
2. Read this literature pack.
3. Create/update `docs/project_design_eeg_gsp_extension.md`.
4. Keep the current Hjorth/GDBM project untouched.
5. Mark unknown repository-specific details as `TBD` or `[MISSING: 확인 필요]`.
6. Propose GSP extension points and ablations only.
7. Report the generated/updated document path and immediate TODOs.

---

## 8. References list for citation in project docs

1. Sharma R, Meena HK. Graph based novel features for detection of Alzheimer's disease using EEG signals. Biomedical Signal Processing and Control. 2025;103:107380. DOI: 10.1016/j.bspc.2024.107380.  
   https://www.sciencedirect.com/science/article/pii/S1746809424014381

2. Wang J, Ding J-E, Liu F, Kallioniemi E, Wang S, Tsai W-X, Yang AC. Flexible and Explainable Graph Analysis for EEG-based Alzheimer's Disease Classification. arXiv:2504.01329.  
   https://arxiv.org/abs/2504.01329

3. Goerttler S, He F, Wu M. Balancing Spectral, Temporal and Spatial Information for EEG-based Alzheimer's Disease Classification. EMBC 2024 / arXiv:2402.13523. DOI: 10.1109/EMBC53108.2024.10782936.  
   https://arxiv.org/abs/2402.13523

4. Anuraj K, Menon V. Advancing EEG Analysis: A Novel Graph Signal Processing Approach for Optimal Feature Extraction in Parkinson's Disease Detection. IEEE Sensors Journal. 2025. DOI: 10.1109/JSEN.2025.3618310.  
   https://www.semanticscholar.org/paper/a1884275c5f409472df4e416b5defd3c77e3ddf2

5. Zhao S, Dai G, Li J, et al. An interpretable model based on graph learning for diagnosis of Parkinson's disease with voice-related EEG. npj Digital Medicine. 2024;7:3. DOI: 10.1038/s41746-023-00983-9.  
   https://www.nature.com/articles/s41746-023-00983-9

6. Neves C, Zeng Y, Xiao Y. Parkinson's Disease Detection from Resting State EEG using Multi-Head Graph Structure Learning with Gradient Weighted Graph Attention Explanations. arXiv:2408.00906.  
   https://arxiv.org/abs/2408.00906

7. Kurbatskaya A, Jaramillo-Jiménez A, Ochoa-Gómez JF, Brønnick K, Fernandez-Quilez A. Machine Learning-Based Detection of Parkinson's Disease From Resting-State EEG: A Multi-Center Study. EMBC 2023 / arXiv:2303.01389. DOI: 10.1109/EMBC40787.2023.10340700.  
   https://arxiv.org/abs/2303.01389

8. Rajagopal K, Naseri N, Parastesh F, Ghassemi F, Jafari S. Phase synchronization analysis of EEG functional connectivity in Parkinson's disease. Journal of Theoretical Biology. 2025;598:111997. DOI: 10.1016/j.jtbi.2024.111997.  
   https://www.sciencedirect.com/science/article/abs/pii/S0022519324002820
