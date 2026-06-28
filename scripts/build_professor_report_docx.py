from __future__ import annotations

from pathlib import Path

import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reports" / "professor_report_final_results_methods.md"
OUTPUT = ROOT / "reports" / "professor_report_final_results_methods.docx"


TOKEN_RE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")


def _add_runs_from_inline_markup(paragraph, text: str) -> None:
    pos = 0
    for match in TOKEN_RE.finditer(text):
        if match.start() > pos:
            paragraph.add_run(text[pos : match.start()])
        token = match.group(0)
        run = paragraph.add_run(token.strip("*`"))
        if token.startswith("**"):
            run.bold = True
        elif token.startswith("*"):
            run.italic = True
        pos = match.end()
    if pos < len(text):
        paragraph.add_run(text[pos:])


def _iter_markdown_blocks(lines: list[str]) -> list[str]:
    blocks: list[str] = []
    current: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            if current:
                blocks.append(" ".join(current))
                current = []
            continue
        if stripped.startswith("#"):
            if current:
                blocks.append(" ".join(current))
                current = []
            blocks.append(stripped)
            continue
        if re.match(r"^\d+\.\s", stripped) or stripped.startswith("- "):
            if current:
                blocks.append(" ".join(current))
            current = [stripped]
            continue
        current.append(stripped)
    if current:
        blocks.append(" ".join(current))
    return blocks


def build_docx() -> None:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)

    styles = doc.styles
    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(10.5)
    for style_name, size in [("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)]:
        style = styles[style_name]
        style.font.name = "Arial"
        style.font.size = Pt(size)
        style.font.bold = True

    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    for stripped in _iter_markdown_blocks(lines):
        if not stripped:
            continue
        if stripped.startswith("# "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(stripped[2:])
            run.bold = True
            run.font.name = "Arial"
            run.font.size = Pt(18)
            continue
        if stripped.startswith("## "):
            doc.add_paragraph(stripped[3:], style="Heading 1")
            continue
        if stripped.startswith("### "):
            doc.add_paragraph(stripped[4:], style="Heading 2")
            continue
        if stripped.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            _add_runs_from_inline_markup(p, stripped[2:])
            continue
        if re.match(r"^\d+\.\s", stripped):
            p = doc.add_paragraph(style="List Number")
            _add_runs_from_inline_markup(p, stripped.split(". ", 1)[1])
            continue

        p = doc.add_paragraph()
        _add_runs_from_inline_markup(p, stripped)

    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build_docx()
