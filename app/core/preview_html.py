from __future__ import annotations

import html
from typing import Optional

from docx import Document
from app.core.ml_classifier import load_model


LABEL_STYLE = {
    "H1": {"bg": "#2d6cdf", "fg": "#ffffff"},
    "H2": {"bg": "#2aa876", "fg": "#ffffff"},
    "H3": {"bg": "#8e44ad", "fg": "#ffffff"},
    "BODY": {"bg": "#444444", "fg": "#ffffff"},
    "EMPTY": {"bg": "#666666", "fg": "#ffffff"},
}

PARA_BG = {
    "H1": "#1f2a44",
    "H2": "#1f3a2f",
    "H3": "#2b1f3a",
    "BODY": "#1f1f1f",
    "EMPTY": "#1f1f1f",
}


def build_preview_html(docx_path: str, model_path: str = "models/paragraph_type_model.joblib") -> str:
    """
    Return HTML preview with ML label chips per paragraph.
    """
    model = load_model(model_path)  # can be None
    doc = Document(docx_path)

    parts = []
    parts.append("""
    <div style="font-family: Segoe UI, Arial; font-size: 12px; line-height: 1.35;">
      <div style="margin-bottom:10px; opacity:0.85;">
        <span style="padding:4px 8px; border-radius:999px; background:#2d6cdf; color:#fff; margin-right:6px;">H1</span>
        <span style="padding:4px 8px; border-radius:999px; background:#2aa876; color:#fff; margin-right:6px;">H2</span>
        <span style="padding:4px 8px; border-radius:999px; background:#444; color:#fff; margin-right:6px;">BODY</span>
        <span style="margin-left:10px; font-size:11px; opacity:0.85;">(labels from ML if model exists; otherwise heuristic)</span>
      </div>
    """)

    for i, p in enumerate(doc.paragraphs):
        raw = (p.text or "")
        text = raw.strip()

        if not text:
            label = "EMPTY"
        else:
            label = "BODY"
            if model is not None:
                try:
                    label = model.predict_label(p, idx=i)  # "BODY"/"H1"/"H2"/"H3"
                except Exception:
                    label = "BODY"

        chip = LABEL_STYLE.get(label, LABEL_STYLE["BODY"])
        bg = PARA_BG.get(label, PARA_BG["BODY"])

        safe_text = html.escape(raw).replace("\n", "<br/>")
        safe_text = safe_text if safe_text.strip() else "&nbsp;"

        parts.append(f"""
        <div style="display:flex; gap:10px; margin:8px 0; padding:10px; border-radius:10px; background:{bg};">
          <div style="min-width:54px;">
            <span style="display:inline-block; padding:3px 10px; border-radius:999px; background:{chip['bg']}; color:{chip['fg']}; font-weight:600; font-size:11px;">
              {label}
            </span>
          </div>
          <div style="white-space:pre-wrap; color:#eaeaea;">{safe_text}</div>
        </div>
        """)

    parts.append("</div>")
    return "\n".join(parts)
