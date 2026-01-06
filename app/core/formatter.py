import re
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Cm

HEADING_RE = re.compile(r"^(\d+(\.\d+)*)\s+.+")  # 1.2 Judul

def _align(p, align: str):
    align = (align or "").lower()
    if align == "justify":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    elif align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "right":
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT

def _apply_run_font(paragraph, font_name: str, size_pt: float, bold: bool | None):
    for run in paragraph.runs:
        run.font.name = font_name
        run.font.size = Pt(size_pt)
        if bold is not None:
            run.bold = bold

def _is_heading_like(text: str) -> str | None:
    t = text.strip()
    if not t:
        return None
    if len(t) <= 80 and not t.endswith("."):
        if HEADING_RE.match(t):
            parts = t.split(" ", 1)[0].split(".")
            if len(parts) >= 3:
                return "h3"
            if len(parts) == 2:
                return "h2"
            return "h1"
        if t.isupper() and len(t) <= 60:
            return "h1"
    return None

def clean_docx_with_profile(input_docx: str, profile: dict[str, Any]) -> str:
    doc = Document(input_docx)

    body = profile["body"]
    headings = profile["headings"]

    for p in doc.paragraphs:
        text = (p.text or "").strip()
        if not text:
            continue

        lvl = _is_heading_like(text)
        if lvl in ("h1", "h2", "h3"):
            h = headings[lvl]
            _apply_run_font(p, h["font"], h["size_pt"], bool(h["bold"]))
            pf = p.paragraph_format
            pf.space_before = Pt(h["space_before_pt"])
            pf.space_after = Pt(h["space_after_pt"])
            pf.first_line_indent = None
            _align(p, "left")
        else:
            _apply_run_font(p, body["font"], body["size_pt"], None)
            pf = p.paragraph_format
            pf.line_spacing = body["line_spacing"]
            pf.space_before = Pt(body["space_before_pt"])
            pf.space_after = Pt(body["space_after_pt"])
            pf.first_line_indent = Cm(body["first_line_indent_cm"]) if body["first_line_indent_cm"] > 0 else None
            _align(p, body["align"])

    # page margins
    sec = doc.sections[0]
    m = profile["page"]["margin_cm"]
    sec.top_margin = Cm(m["top"])
    sec.bottom_margin = Cm(m["bottom"])
    sec.left_margin = Cm(m["left"])
    sec.right_margin = Cm(m["right"])

    out_dir = Path(".cache")
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / (Path(input_docx).stem + "_CLEANED.docx")
    doc.save(str(out_path))
    return str(out_path)
