from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import numpy as np


@dataclass
class ParagraphFeatures:
    length: int
    word_count: int
    uppercase_ratio: float
    ends_with_period: int
    starts_with_numbering: int
    bold_ratio: float
    avg_font_size: float
    is_first_10: int


def _safe_div(a: float, b: float) -> float:
    return a / b if b else 0.0


def extract_features(paragraph, idx: int) -> ParagraphFeatures:
    text = (paragraph.text or "").strip()
    runs = paragraph.runs or []

    length = len(text)
    words = len(text.split()) if text else 0

    upper_chars = sum(1 for c in text if c.isalpha() and c.isupper())
    alpha_chars = sum(1 for c in text if c.isalpha())
    uppercase_ratio = _safe_div(upper_chars, alpha_chars)

    ends_with_period = 1 if text.endswith(".") else 0

    # numbering like "1.", "1.2", "2)" etc
    starts_with_numbering = 1 if (text[:6].replace(".", "").replace(")", "").replace("(", "").isdigit() or text[:3].isdigit()) else 0

    # bold ratio
    bold_runs = sum(1 for r in runs if r.bold)
    bold_ratio = _safe_div(bold_runs, len(runs)) if runs else 0.0

    # avg font size (pt)
    sizes = []
    for r in runs:
        if r.font.size:
            try:
                sizes.append(float(r.font.size.pt))
            except Exception:
                pass
    avg_font_size = float(np.mean(sizes)) if sizes else 0.0

    is_first_10 = 1 if idx < 10 else 0

    return ParagraphFeatures(
        length=length,
        word_count=words,
        uppercase_ratio=uppercase_ratio,
        ends_with_period=ends_with_period,
        starts_with_numbering=starts_with_numbering,
        bold_ratio=bold_ratio,
        avg_font_size=avg_font_size,
        is_first_10=is_first_10,
    )


def features_to_row(f: ParagraphFeatures) -> List[float]:
    return [
        f.length,
        f.word_count,
        f.uppercase_ratio,
        f.ends_with_period,
        f.starts_with_numbering,
        f.bold_ratio,
        f.avg_font_size,
        f.is_first_10,
    ]


class ParagraphTypeModel:
    """
    Wrapper untuk model sklearn yang memprediksi: BODY / H1 / H2 / H3.
    """
    def __init__(self, pipeline):
        self.pipeline = pipeline

    def predict_label(self, paragraph, idx: int) -> str:
        f = extract_features(paragraph, idx)
        x = np.array([features_to_row(f)], dtype=float)
        return str(self.pipeline.predict(x)[0])


def load_model(model_path: str) -> Optional[ParagraphTypeModel]:
    p = Path(model_path)
    if not p.exists():
        return None
    pipeline = joblib.load(p)
    return ParagraphTypeModel(pipeline)
