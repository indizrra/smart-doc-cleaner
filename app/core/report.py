from __future__ import annotations
from docx import Document

def simple_report(before_path: str, after_path: str) -> str:
    b = Document(before_path)
    a = Document(after_path)

    def count_nonempty(doc):
        return sum(1 for p in doc.paragraphs if (p.text or "").strip())

    return "\n".join([
        "=== Simple Report ===",
        f"Non-empty paragraphs: {count_nonempty(b)} -> {count_nonempty(a)}",
        "",
        "Next (planned): heading/list detection stats, spacing fixes count, style diff summary."
    ])
