# Codex Prompt: Prepare EEG–GSP Extension Design After Current Hjorth/GDBM Project

지금 이 저장소에는 이미 EEG–Parkinson's disease(PD) classification 프로젝트가 진행 중이다.  
현재 프로젝트에서는 EEG에서 **Hjorth parameter 등 기존 feature를 추출하고, GDBM 및 다른 방식들**을 실험 중이다.

이번 작업의 목적은 기존 프로젝트를 갈아엎거나 바로 코드 변경하는 것이 아니다.  
현재 진행 중인 실험이 끝난 뒤 이어서 시도할 수 있도록, **EEG–GSP 기반 feature extension / phase 2 실험 설계 문서**를 준비하는 것이다.

이 프롬프트와 함께 제공된 문헌 정리 파일을 먼저 읽어라.

```text
/mnt/data/eeg_gsp_ad_pd_literature_pack.md
```

만약 위 경로가 저장소 안에서 다르다면, 사용자가 제공한 `eeg_gsp_ad_pd_literature_pack.md` 파일을 찾아 읽어라.  
문헌 검색을 새로 넓게 수행하지 말고, 우선 이 문헌 정리 파일에 기반해 저장소 맞춤 설계문서를 작성하라.  
단, 문헌 정리 파일에 `lower confidence`, `TBD`, `official source not verified`로 표시된 항목은 그대로 주의 표시를 유지하라.

---

## 0. 절대 원칙

1. 현재 돌아가고 있는 실험, 코드, 설정, 결과 파일을 수정하지 마라.
2. 코드 변경, 실험 실행, 결과 파일 수정은 절대 하지 마라.
3. 기존 Hjorth/GDBM 기반 파이프라인을 대체하려 하지 마라.
4. 먼저 저장소 구조와 기존 문서를 읽고, 현재 프로젝트의 방향을 파악하라.
5. 특정 파일, 세션 문서, 데이터셋 정보, split 방식, 모델 구조가 확인되지 않으면 절대 추측하지 말고 `[MISSING: 확인 필요]` 또는 `TBD`로 명시하라.
6. 이번 작업은 **설계 md 파일 작성/갱신**에 집중한다.
7. 기존 프로젝트와 충돌하지 않도록 “GSP extension / phase 2”로 설계하라.
8. 이 프로젝트의 1차 목표는 GNN 최고성능이 아니라 **interpretable GSP baseline**을 기존 Hjorth/GDBM 실험과 비교할 수 있게 준비하는 것이다.

---

## 1. 현재 프로젝트 상태 파악

먼저 저장소 루트에서 다음을 확인하라.

```text
- README / docs
- 세션 인수인계 문서 또는 handoff 문서
- EEG preprocessing 코드
- Hjorth parameter 추출 코드
- GDBM 또는 기타 classifier/model 코드
- experiment config
- results / logs / reports 디렉터리
- 현재 실행 중이거나 완료 대기 중인 실험의 흔적
```

파악한 뒤, 현재 프로젝트를 다음 관점으로 요약하라.

```text
1. 현재 목표
2. 사용 중인 데이터셋
3. 현재 preprocessing 방식
4. 현재 epoching/windowing 방식
5. 현재 feature extraction 방식, 특히 Hjorth parameter
6. 현재 classifier/model 방식, 특히 GDBM 관련 부분
7. 현재 evaluation/split 방식
8. 현재 output/results format
9. 현재 진행 중이거나 완료 대기 중인 실험
10. GSP extension이 끼어들면 안 되는 부분
```

확인되지 않는 항목은 추측하지 말고 `TBD`로 남겨라.

---

## 2. 생성/갱신할 문서

기존 설계 문서가 있으면 새 파일을 난립시키지 말고 관련 섹션을 추가하라.  
적절한 문서가 없으면 아래 파일을 생성하라.

```text
docs/project_design_eeg_gsp_extension.md
```

필요하면 보조 문서로 아래 파일을 만들 수 있다.

```text
docs/references_eeg_gsp_ad_pd.md
docs/experiment_plan_gsp_extension.md
```

단, 핵심 설계는 반드시 `docs/project_design_eeg_gsp_extension.md`에 모아라.

---

## 3. 문서의 기본 입장

문서 첫머리에 다음 입장을 명확히 써라.

```text
이 문서는 현재 진행 중인 EEG–PD Hjorth/GDBM 프로젝트를 대체하기 위한 것이 아니다.
현재 파이프라인이 완료된 뒤, 후속 실험으로 EEG–GSP feature를 추가하거나 비교하기 위한 extension 설계 문서다.
```

또한 다음 구분을 명확히 하라.

```text
현재/기존 pipeline:
EEG preprocessing
→ Hjorth parameter 및 기존 feature extraction
→ GDBM / 기타 classifier
→ PD classification

후속 GSP extension:
기존 EEG preprocessing 결과를 재사용
→ EEG channel graph 또는 visibility graph 구성
→ GFT / GWT / graph smoothness / graph spectral energy feature 추출
→ 기존 Hjorth feature와 비교 또는 fusion
→ 동일한 subject-wise evaluation으로 평가
```

---

## 4. 문헌 정리 반영 방식

`eeg_gsp_ad_pd_literature_pack.md`의 내용을 기반으로 다음을 문서에 반영하라.

### 4.1 AD 문헌은 feature 설계 참고용

AD 문헌은 현재 프로젝트의 1차 대상이 아니다.  
다만 EEG–GSP feature extraction 논문이 상대적으로 직접적이므로 다음을 참고하라.

```text
- GFT feature extractor 설계
- GWT feature extractor는 Phase 2 / optional로 정리
- GFT/GWT coefficient의 통계 feature summary
- spectral / temporal / spatial feature ablation 설계
- PLI/PLV graph construction 및 sparse graph construction
```

### 4.2 PD 문헌은 현재 프로젝트 연결용

PD 문헌은 현재 프로젝트의 중심 대상이므로 다음을 직접 연결하라.

```text
- resting-state PD EEG에서는 현실적 성능이 70%대일 수 있다는 점
- subject-wise / LOSO evaluation의 중요성
- multi-center / center effect / harmonization 경고
- task-related 또는 voice-related EEG가 더 유리할 수 있다는 점
- PLV/PCC/PLI/coherence graph construction 후보
- visibility graph branch는 electrode graph GSP와 별도 optional branch로 둘 것
```

---

## 5. 기존 Hjorth/GDBM 프로젝트와의 연결 설계

문서에 반드시 아래 섹션을 만들라.

### 5.1 Existing Pipeline Summary

현재 저장소를 읽고 실제 내용에 맞춰 작성하라.

```text
- Dataset
- Preprocessing
- Epoching/windowing
- Current features, including Hjorth parameters
- Current model/classifier, including GDBM if present
- Current evaluation scheme
- Current outputs/results format
- Known limitations
```

모르는 것은 절대 추측하지 말고 `TBD` 또는 `[MISSING: 확인 필요]`로 표시하라.

### 5.2 GSP Extension Point

기존 파이프라인에서 GSP feature를 어디에 붙일지 설계하라.

다음 option별로 장단점과 구현 난이도를 적어라.

```text
Option 1. Feature-level comparison
기존 Hjorth feature와 GSP feature를 별도로 추출하고 같은 classifier로 비교한다.

Option 2. Feature-level fusion
Hjorth + PSD + GSP feature를 concat해서 기존 classifier 또는 classical ML에 넣는다.

Option 3. Late fusion
Hjorth/GDBM branch와 GSP branch를 따로 학습하고 score-level ensemble을 한다.

Option 4. Separate exploratory analysis
분류 성능보다 graph-frequency signature 해석에 집중한다.
```

권장 우선순위도 적어라.

```text
1순위: Feature-level comparison
2순위: Hjorth + PSD + GSP feature-level fusion
3순위: Separate exploratory analysis
4순위: Late fusion 또는 GNN/GDBM hybrid
```

---

## 6. GSP feature 후보 설계

### 6.1 Electrode graph 기반 GSP

다음 pipeline을 설계하라.

```text
EEG epoch
→ bandpass filtering: delta / theta / alpha / beta / gamma
→ channel graph construction
→ graph Laplacian L
→ eigen-decomposition L = UΛUᵀ
→ GFT: x_hat = Uᵀx
→ graph-frequency feature extraction
→ classifier
```

후보 feature:

```text
- low graph-frequency energy
- mid graph-frequency energy
- high graph-frequency energy
- low/high graph-frequency energy ratio
- graph spectral entropy
- graph total variation
- graph smoothness xᵀLx
- band별 graph-frequency energy
- band별 graph smoothness
- region-level aggregated graph feature
```

가능하면 현재 Hjorth feature table과 결합 가능한 shape를 문서에 명시하라.

```text
expected unit:
one row per subject / epoch / segment, depending on existing pipeline

required keys:
subject_id, epoch_id or segment_id, label, feature columns
```

확인되지 않으면 `TBD`.

### 6.2 GWT feature

문헌 정리 파일의 AD-1을 참고해서 다음을 Phase 2 후보로 적어라.

```text
graph signal
→ graph wavelet transform
→ scale별 coefficient
→ mean / std / median / max / min / kurtosis / skewness
→ classifier
```

GWT는 처음부터 구현하지 않는다.  
문서에는 `Phase 2 / optional`로 명시하라.

### 6.3 Visibility graph 기반 PD feature

문헌 정리 파일의 PD-1을 참고해 다음을 별도 후보로 설계하라.

```text
single-channel EEG segment
→ visibility graph 또는 horizontal visibility graph
→ graph-level feature 또는 vertex-frequency representation
→ classifier
```

이 방법은 electrode graph GSP와 다르므로 같은 feature branch에 섞지 말고, 별도 branch로 둬라.  
또한 PD-1은 공식 full text 확인이 필요할 수 있으므로 `lower confidence until official source checked`로 표시하라.

---

## 7. Graph construction 후보

문서에 graph construction 비교표를 작성하라.

포함할 graph:

```text
1. Electrode distance graph
2. Pearson correlation graph
3. Coherence graph
4. PLV graph
5. PLI graph
6. kNN sparsified graph
7. thresholded weighted graph
8. learned graph, optional
```

각 graph에 대해 다음 항목을 정리하라.

```text
- 정의
- 입력 데이터
- train/test leakage 위험
- volume conduction / reference artifact 민감도
- PD 프로젝트에 적합한지
- AD 확장에 적합한지
- 구현 난이도
```

주의 사항을 반드시 명시하라.

```text
- correlation graph는 쉽지만 공통참조와 volume conduction에 취약하다.
- PLI는 zero-lag coupling 영향을 줄이는 데 유리할 수 있다.
- distance graph는 안정적이지만 disease-specific functional connectivity를 반영하지 못한다.
- graph parameter는 오직 train fold 안에서만 선택해야 한다.
- 전체 데이터로 adjacency를 먼저 계산한 뒤 split하면 leakage가 발생할 수 있다.
```

---

## 8. Evaluation / leakage 방지 설계

현재 프로젝트의 split 방식을 우선 확인하라.  
그 후 GSP extension 문서에 다음 원칙을 강하게 규정하라.

### 금지 또는 주의

```text
- 같은 subject의 epoch가 train/test에 섞이는 segment-wise random split
- 전체 데이터 기준 사전 adjacency 계산 후 split
- 전체 데이터 기준 사전 feature selection
- 전체 데이터 기준 normalization 후 split
- graph parameter를 test fold 정보를 보고 선택하는 것
- accuracy만 보고 sensitivity/specificity/AUC를 생략하는 것
```

### 권장

```text
- subject-wise split
- GroupKFold
- leave-one-subject-out CV
- nested CV, 가능하면
- train fold 안에서 graph parameter tuning
- patient-level aggregation metric
- accuracy, balanced accuracy, AUC, sensitivity, specificity, F1
- confusion matrix 저장
- center 정보가 있으면 center effect 확인
- multi-center 데이터라면 leave-one-center-out 가능성 메모
```

PD는 데이터셋이 작고 center effect가 있을 수 있으므로, 99%대 accuracy를 목표로 삼기보다 leakage 없는 평가 설계를 우선하라.

---

## 9. Ablation 설계

기존 Hjorth/GDBM 실험과 비교 가능하도록 ablation matrix를 설계하라.

### A. Existing feature baseline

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
- distance graph
- correlation graph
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
- AD vs HC later, only if compatible AD dataset is available
- AD vs PD only if dataset compatibility, recording condition, channel montage, preprocessing, and label schema are valid
```

AD 확장은 후순위다.  
현재 프로젝트의 중심은 PD vs HC이다.

---

## 10. 코드 구조 제안

현재 저장소 구조를 최우선 존중하라.  
새 구조를 강제로 만들지 말고, 기존 구조에 맞춰 GSP extension이 들어갈 자리를 제안하라.

만약 명확한 구조가 없다면 다음 식으로 제안하라.

```text
src/
  features/
    hjorth_features.py          # existing or current
    graph_construction.py       # future
    gft_features.py             # future
    gwt_features.py             # phase 2 / optional
    visibility_graph.py         # optional PD branch
  experiments/
    run_pd_current_baseline.py  # existing or current
    run_pd_gsp_extension.py     # future
    run_gsp_ablation.py         # future
  evaluation/
    splits.py                   # must preserve subject_id grouping
    metrics.py
    reports.py
configs/
  pd_current_baseline.yaml
  pd_gsp_extension.yaml         # future
  graph_ablation.yaml           # future
```

지금 당장 구현하지 않을 파일은 반드시 `(future)` 또는 `(phase 2)`로 표시하라.  
`evaluation/splits.py` 같은 검증 모듈을 제안할 경우, `subject_id`가 train/test에 섞이지 않게 해야 한다는 TODO를 명시하라.

---

## 11. Immediate TODO after current run finishes

문서 마지막에 다음 제목으로 체크리스트를 작성하라.

```markdown
## Immediate TODO after current run finishes
```

반드시 포함할 항목:

```text
- [ ] 현재 Hjorth/GDBM 실험 결과 요약
- [ ] 현재 split 방식이 subject-wise인지 확인
- [ ] 현재 feature output shape 확인
- [ ] 데이터 테이블에 subject_id가 보존되는지 확인
- [ ] EEG channel montage 확인
- [ ] sampling rate 확인
- [ ] epoch length / window step 확인
- [ ] PSD baseline 추가 여부 결정
- [ ] distance graph baseline 설계
- [ ] correlation graph baseline 설계
- [ ] PLI/PLV graph 구현 가능성 확인
- [ ] Laplacian + GFT feature extractor 설계
- [ ] Hjorth only vs GSP only vs Hjorth+GSP ablation config 설계
- [ ] leakage checklist 추가
```

---

## 12. 작업 완료 후 보고 형식

작업이 끝나면 다음 포맷으로 최종 요약 보고하라.

```text
1. 생성/수정한 문서 경로
2. 기존 프로젝트 파이프라인 요약
3. GSP extension이 붙을 위치
4. 참고한 AD/PD 논문 목록
5. 설계한 GSP feature 후보
6. 기존 Hjorth/GDBM baseline과 비교할 ablation 계획
7. 현재 실험 완료 후 바로 할 TODO 5개
8. 불확실하거나 추가 확인이 필요한 점
```

다시 강조한다.  
이번 작업은 현재 진행 중인 실험을 절대로 방해하지 않는 **설계 문서 준비**다.  
코드 변경, 실험 실행, 결과 파일 수정은 절대 하지 마라.
