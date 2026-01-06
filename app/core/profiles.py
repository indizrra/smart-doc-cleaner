from __future__ import annotations
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

def load_profile(path: str) -> dict[str, Any]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Profile not found: {p}")
    with p.open("r", encoding="utf-8") as f:
        data = json.load(f)
    validate_profile(data)
    return data

def validate_profile(p: dict[str, Any]) -> None:
    # Minimal validation for MVP
    for key in ["body", "headings", "page"]:
        if key not in p:
            raise ValueError(f"Profile missing '{key}'")

    body = p["body"]
    for key in ["font", "size_pt", "line_spacing", "space_before_pt", "space_after_pt", "align", "first_line_indent_cm"]:
        if key not in body:
            raise ValueError(f"Profile.body missing '{key}'")

    headings = p["headings"]
    for lvl in ["h1", "h2", "h3"]:
        if lvl not in headings:
            raise ValueError(f"Profile.headings missing '{lvl}'")
        for k in ["font", "size_pt", "bold", "space_before_pt", "space_after_pt"]:
            if k not in headings[lvl]:
                raise ValueError(f"Profile.headings.{lvl} missing '{k}'")
