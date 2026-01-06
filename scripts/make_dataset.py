from __future__ import annotations

import csv
import re
from pathlib import Path

from docx import Document
from app.core.ml_classifier import extract_features, features_to_row

HEADING_RE = re.compile(r"^(\d+(\.\d+)*)\s+.+")  # 1.2 Judul


def heuristic_label(text: str) -> str:
    t = (text or "").strip()
    if not t:
        return "SKIP"

    # heuristik awal (buat label auto)
    if len(t) <= 80 and not t.endswith("."):
        if HEADING_RE.match(t):
            parts = t.split(" ", 1)[0].split(".")
            if len(parts) >= 3:
                return "H3"
            if len(parts) == 2:
                return "H2"
            return "H1"
        if t.isupper() and len(t) <= 60:
            return "H1"

    return "BODY"


def main():
    samples_dir = Path("data/samples")
    out_csv = Path("data/labeled_paragraphs.csv")
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for fp in samples_dir.glob("*.docx"):
        doc = Document(str(fp))
        for i, p in enumerate(doc.paragraphs):
            text = (p.text or "").strip()
            if not text:
                continue
            label = heuristic_label(text)
            if label == "SKIP":
                continue

            f = extract_features(p, i)
            row = {
                "file": fp.name,
                "idx": i,
                "text": text[:200],
                "label": label,
                "length": f.length,
                "word_count": f.word_count,
                "uppercase_ratio": f.uppercase_ratio,
                "ends_with_period": f.ends_with_period,
                "starts_with_numbering": f.starts_with_numbering,
                "bold_ratio": f.bold_ratio,
                "avg_font_size": f.avg_font_size,
                "is_first_10": f.is_first_10,
            }
            rows.append(row)

    if not rows:
        print("No samples found. Put .docx files into data/samples/")
        return

    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved dataset: {out_csv} (rows={len(rows)})")
    print("Next: open data/labeled_paragraphs.csv, correct labels manually (H1/H2/H3/BODY), then train.")


if __name__ == "__main__":
    main()
