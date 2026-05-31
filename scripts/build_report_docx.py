from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(".")
FIG = ROOT / "reports" / "report_figures"
OUT = ROOT / "reports" / "eeg_pd_figures_methods.docx"


FIGURES = [
    (
        1,
        "Window-step selection using gradient boosting models",
        "figure1_gb3_window_step_heatmap.png",
        "Subject-wise cross-validation selection score for window/step settings using LGBM, XGBoost, and CatBoost. "
        "The selected operating point was w40_s20 because it balanced validation performance with lower overlap and fewer highly correlated windows than the shortest-step alternatives.",
    ),
    (
        2,
        "Band importance using gradient boosting models",
        "figure2_gb3_band_importance.png",
        "Band-level importance aggregated across the three gradient boosting models. The final bands were selected with an elbow-style rule with a minimum of three bands: 8-10 Hz, 6-8 Hz, and 22-24 Hz.",
    ),
    (
        3,
        "Window-step selection using the all-model candidate pool",
        "figure3_all6_window_step_heatmap.png",
        "Window/step search repeated after adding Random Forest, SVM, and Logistic Regression to the model pool. The all-model pool selected w60_s30, indicating a preference for longer and less densely overlapping windows in this setting.",
    ),
    (
        4,
        "Band importance using the all-model candidate pool",
        "figure4_all6_band_importance.png",
        "Band-level importance recomputed for the all-model pool. The selected top-three bands were 8-10 Hz, 2-4 Hz, and 4-6 Hz.",
    ),
    (
        5,
        "Performance comparison for the original split",
        "figure5_gb3_performance_table.png",
        "Subject-level performance comparison between the GB3 stability-selected ensemble and the tentative all-model-pool ens6_nocap ensemble. The held-out institution test set was used only for final reporting, not for model selection.",
    ),
    (
        6,
        "Expanded split GB3 window-step selection",
        "figure6_expanded_gb3_window_step_heatmap.png",
        "Window/step selection for the expanded Iowa/UI-train and Jim/UNM-test split using the three gradient boosting models. The frozen GB3 setting used w60_s45.",
    ),
    (
        7,
        "Expanded split GB3 band importance",
        "figure7_expanded_gb3_band_importance.png",
        "Band importance for the expanded split GB3 model. The frozen GB3 setting used 6-8 Hz, 8-10 Hz, 2-4 Hz, and 14-16 Hz.",
    ),
    (
        8,
        "Expanded split all-model window-step selection",
        "figure8_expanded_all6_window_step_heatmap.png",
        "Window/step selection recomputed for the expanded split after adding RF, SVM, and Logistic Regression to the model pool. The stability-selected all-model setting used w40_s10.",
    ),
    (
        9,
        "Expanded split all-model band importance",
        "figure9_expanded_all6_band_importance.png",
        "Band importance for the expanded all-model setting. The selected bands were 6-8 Hz, 8-10 Hz, 2-4 Hz, and 4-6 Hz.",
    ),
    (
        10,
        "Expanded split performance comparison",
        "figure10_expanded_performance_table.png",
        "Subject-level performance comparison between the frozen expanded-split GB3 ensemble and the all-model stability-selected ensemble.",
    ),
]


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_font(run, *, size: float | None = None, bold: bool | None = None, color: str | None = None) -> None:
    run.font.name = "Arial"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)


def style_paragraph(paragraph, *, before=0, after=6, line_spacing=1.15) -> None:
    paragraph.paragraph_format.space_before = Pt(before)
    paragraph.paragraph_format.space_after = Pt(after)
    paragraph.paragraph_format.line_spacing = line_spacing


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    p = doc.add_paragraph()
    style_paragraph(p, before=14 if level == 1 else 10, after=5)
    run = p.add_run(text)
    set_font(run, size=18 if level == 1 else 14, bold=True, color="1F4D78" if level == 1 else "2E74B5")


def add_body(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    style_paragraph(p, after=7)
    for idx, part in enumerate(text.split("`")):
        run = p.add_run(part)
        set_font(run, size=10.5)
        if idx % 2 == 1:
            run.italic = True


def add_bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    style_paragraph(p, after=4)
    run = p.add_run(text)
    set_font(run, size=10.5)


def add_caption(doc: Document, fig_no: int, title: str, caption: str) -> None:
    p = doc.add_paragraph()
    style_paragraph(p, before=4, after=10)
    r1 = p.add_run(f"Figure {fig_no}. {title}. ")
    set_font(r1, size=9.2, bold=True, color="243447")
    r2 = p.add_run(caption)
    set_font(r2, size=9.2, color="333333")


def add_figure(doc: Document, fig_no: int, title: str, filename: str, caption: str) -> None:
    path = FIG / filename
    if not path.exists():
        add_body(doc, f"[Missing figure file: {path}]")
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(6.65))
    add_caption(doc, fig_no, title, caption)


def add_summary_table(doc: Document) -> None:
    rows = [
        ("Original split GB3", "drop7, w40_s20, band_k=3", "GB3 stability-selected run"),
        ("Original split all-model", "drop7, w60_s30, band_k=3, ens6_nocap", "Tentative final all-model-pool ensemble"),
        ("Expanded split GB3", "drop6, chcum60, w60_s45, band_k=4", "Frozen expanded-split GB3 candidate"),
        ("Expanded split all-model", "drop6, chcum60, w40_s10, band_k=4", "All-model stability-selected candidate"),
    ]
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    headers = ["Analysis", "Frozen setting", "Role"]
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell_shading(cell, "E8EEF5")
        p = cell.paragraphs[0]
        r = p.add_run(header)
        set_font(r, size=9.5, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            p = cells[i].paragraphs[0]
            r = p.add_run(value)
            set_font(r, size=9)


def build_doc() -> None:
    doc = Document()
    section = doc.sections[0]
    section.orientation = WD_ORIENT.PORTRAIT
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Arial"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
    normal.font.size = Pt(10.5)

    title = doc.add_paragraph()
    style_paragraph(title, after=3)
    r = title.add_run("EEG PD Classification Figures and Methods")
    set_font(r, size=24, bold=True, color="0B2545")

    subtitle = doc.add_paragraph()
    style_paragraph(subtitle, after=12)
    r = subtitle.add_run("Hjorth-parameter pipeline, model-selection figures, and methods text for report drafting")
    set_font(r, size=11, color="555555")

    add_heading(doc, "Current Analysis Summary", 1)
    add_body(
        doc,
        "본 문서는 EEG 기반 PD/HC 분류 실험의 보고서용 Figure 1-10, 각 figure caption, 그리고 Methods 초안 두 버전을 모은 파일이다. "
        "원칙적으로 window/step, channel/band selection, ensemble size, hyperparameter setting은 training cohort의 subject-wise CV와 안정성 기준으로 결정했고, held-out institution test set은 최종 평가에만 사용했다.",
    )
    add_summary_table(doc)

    add_heading(doc, "Figures and Captions", 1)
    for item in FIGURES:
        add_figure(doc, *item)

    doc.add_page_break()
    add_heading(doc, "Methods: Simple Version", 1)
    add_body(
        doc,
        "Resting-state EEG data were analyzed to classify Parkinson's disease (PD) and healthy control (HC) subjects. "
        "Signals were harmonized to microvolt scale when necessary, band-pass filtered from 0.3 to 30 Hz, and then normalized using site-wise robust scaling. "
        "The filtered signals were divided into candidate window/step configurations, and Hjorth activity, mobility, and complexity were extracted for each channel and 2-Hz frequency band from 0 to 30 Hz.",
    )
    add_body(
        doc,
        "All model selection was performed using subject-wise cross-validation within the training institution. "
        "Window/step settings were selected using a score that combined validation accuracy with penalties for train-validation gap and overly dense overlapping segmentation. "
        "Frequency bands were selected from band-level feature importance using an elbow-style criterion with a minimum of three bands. "
        "Potential site-specific channel artifacts were examined with adversarial validation, and recursively selected site-discriminative channels were removed before final disease classification.",
    )
    add_body(
        doc,
        "Final classifiers were built from gradient boosting models (LGBM, XGBoost, and CatBoost) and, in a separate all-model-pool analysis, from LGBM, XGBoost, CatBoost, Random Forest, SVM, and Logistic Regression. "
        "Ensemble size and model-family repetition were tuned using training-cohort cross-validation. "
        "The held-out institution test set was used only once the analysis choices were fixed, and performance was reported at the subject level using accuracy, HC recall/specificity, PD recall/sensitivity, and class-wise F1 score.",
    )

    add_heading(doc, "Methods: Detailed Version with Step-by-Step Rationale", 1)
    add_heading(doc, "1. Data Harmonization and Preprocessing", 2)
    add_body(
        doc,
        "두 기관 EEG 자료는 원자료 형식과 단위가 달랐기 때문에 먼저 분석 가능한 공통 구조로 정리했다. "
        "추가 데이터에서 관찰된 scale 차이는 microvolt 단위로 통일한 뒤 비교했고, 이후 0.3-30 Hz band-pass filtering을 적용했다. "
        "30 Hz 상한은 참고 논문의 0-30 Hz band 구성과 맞추고, 고주파 잡음이 site 차이를 증폭시키는 것을 줄이기 위한 선택이다. "
        "Filtering 이후에는 site-wise robust scaling을 사용해 기관별 amplitude distribution 차이를 줄였다.",
    )
    add_bullet(doc, "선택 이유: filter 이전/이후 scale 차이가 크면 Hjorth activity가 기관 정보를 과도하게 반영할 수 있으므로, 단위 통일과 site-wise scaling을 먼저 고정했다.")
    add_bullet(doc, "주의점: preprocessing parameter는 test set 결과를 보고 조정하지 않아야 하며, 최종 보고에서는 site-wise scaling이 어떤 자료에 fit되었는지 명확히 써야 한다.")

    add_heading(doc, "2. Feature Extraction", 2)
    add_body(
        doc,
        "각 EEG segment에서 Hjorth activity, mobility, complexity를 추출했다. "
        "Feature는 channel x band x Hjorth parameter 구조로 구성했으며, band는 0-30 Hz 범위를 2-Hz 간격으로 나눈 뒤 후보 band selection에서 축소했다. "
        "Segment 단위 feature를 만들되, validation과 final voting은 subject 단위로 처리해 같은 피험자에서 나온 window가 train/validation에 동시에 들어가지 않도록 했다.",
    )
    add_bullet(doc, "선택 이유: Hjorth parameter는 계산이 단순하고 EEG amplitude 및 주파수 특성을 요약할 수 있어 작은 임상 EEG 데이터셋에서 baseline feature로 쓰기 적합하다.")
    add_bullet(doc, "주의점: 겹치는 window는 독립 샘플이 아니므로 subject-wise split과 subject-level aggregation이 필수다.")

    add_heading(doc, "3. Window and Step Selection", 2)
    add_body(
        doc,
        "여러 window/step 조합을 비교하되, 단순 CV accuracy만 보지 않고 train-validation gap과 평균 segment 수를 함께 고려했다. "
        "너무 짧은 window와 작은 step은 피험자당 segment 수를 크게 늘려 apparent sample size를 증가시키지만, 인접 window 간 상관이 커져 과적합이 생길 수 있다. "
        "따라서 최종 선택은 raw score 1위가 아니라 validation performance, gap, overlap, downstream stability를 함께 본 보수적 선택으로 정리했다.",
    )
    add_bullet(doc, "Original GB3: w40_s20을 선택했다. w20_s5는 높은 score를 보였지만 segment redundancy와 downstream gap 우려가 컸다.")
    add_bullet(doc, "Original all-model pool: 모델군을 확장한 뒤 window/step을 다시 계산했고, w60_s30을 사용했다.")
    add_bullet(doc, "Expanded GB3: unit-aligned expanded split에서 w60_s45를 frozen setting으로 사용했다.")
    add_bullet(doc, "Expanded all-model pool: all-model 조건에서 다시 계산해 w40_s10을 stability-selected setting으로 사용했다.")

    add_heading(doc, "4. Adversarial Channel Removal", 2)
    add_body(
        doc,
        "기관 구분 모델을 이용해 site-discriminative channel을 탐색했다. "
        "특정 channel이 disease label보다 기관 차이를 설명하는 데 과도하게 기여하면 held-out institution generalization을 해칠 수 있으므로, channel을 하나씩 recursive하게 제거하며 site classification AUC와 중요도 변화를 확인했다. "
        "다만 channel removal은 생체 신호 손실을 만들 수 있으므로, 제거 수는 adversarial reduction과 disease-classification CV를 함께 보고 제한했다.",
    )
    add_bullet(doc, "Original split: drop7 기반 결과를 사용했다.")
    add_bullet(doc, "Expanded split: recursive drop6를 사용했고, chcum60 channel selection과 결합해 최종 feature 공간을 줄였다.")

    add_heading(doc, "5. Channel and Band Selection", 2)
    add_body(
        doc,
        "Channel은 feature importance 누적 설명량 기준으로 선택했다. Expanded split에서는 chcum60이 성능과 feature 축소 사이의 균형이 좋아 frozen setting으로 사용됐다. "
        "Band는 importance curve에서 elbow-style 기준을 적용하되, 너무 적은 band만 남는 것을 막기 위해 최소 3개 band 조건을 두었다. "
        "Original all-model pool은 ens6_nocap 최종 후보에서 8-10 Hz, 2-4 Hz, 4-6 Hz를 사용했고, expanded all-model pool은 6-8 Hz, 8-10 Hz, 2-4 Hz, 4-6 Hz를 사용했다.",
    )
    add_bullet(doc, "선택 이유: channel/band를 줄이면 feature dimensionality가 감소해 작은 subject 수에서 과적합 위험을 줄일 수 있다.")
    add_bullet(doc, "주의점: 너무 공격적인 elbow는 임상적으로 의미 있는 EEG 정보를 버릴 수 있어 최소 band 수와 CV stability를 함께 확인했다.")

    add_heading(doc, "6. Model Tuning and Ensemble Selection", 2)
    add_body(
        doc,
        "먼저 LGBM, XGBoost, CatBoost 세 gradient boosting 모델을 중심으로 baseline ensemble을 만들었다. "
        "이후 Random Forest, SVM, Logistic Regression을 포함한 all-model candidate pool을 별도로 평가했다. "
        "All-model pool에서는 특정 모델군을 강제로 하나씩 넣는 방식 대신, ensemble size와 model-family repetition 여부를 subject-wise CV로 비교했다. "
        "Original split의 잠정 최종 all-model setting은 ens6_nocap이며, 이는 model family cap 없이 후보 점수순으로 6개 구성 요소를 선택한 방식이다.",
    )
    add_bullet(doc, "선택 이유: 모델군을 강제로 균등 배분하면 해석은 쉽지만, 실제 CV 기준으로 좋은 후보를 배제할 수 있다.")
    add_bullet(doc, "현재 잠정 결론: original all-model pool은 ens6_nocap을 잠정 최종으로 두고, expanded split은 all6_regularized ens6를 stability-selected comparator로 둔다.")

    add_heading(doc, "7. Evaluation and Reporting", 2)
    add_body(
        doc,
        "최종 평가는 subject-level hard voting으로 수행했다. 각 subject의 segment-level 예측을 모아 subject-level label을 결정했고, class-wise recall과 F1을 함께 보고했다. "
        "PD recall은 sensitivity, HC recall은 specificity로 해석했다. "
        "Held-out institution test set은 tuning, feature selection, threshold selection, debugging에 사용하지 않는 것을 원칙으로 했으며, 보고서에서는 CV와 external test 결과를 함께 제시해 internal selection performance와 cross-site generalization을 구분한다.",
    )
    add_bullet(doc, "남은 위험: subject 수가 작고 기관 차이가 크므로, 단일 held-out split의 test accuracy는 변동성이 클 수 있다.")
    add_bullet(doc, "보고 표현: 85% 이상의 성능을 재현했다고 단정하기보다는, 참고 논문 조건을 최대한 맞춘 pipeline과 expanded split에서의 일반화 성능을 비교했다고 쓰는 편이 안전하다.")

    add_heading(doc, "Short Caption Text for Word/Paper", 1)
    for fig_no, title, _, caption in FIGURES:
        add_body(doc, f"Figure {fig_no}. {title}. {caption}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    build_doc()
