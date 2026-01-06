from docx import Document

def extract_plaintext_preview(docx_path: str, max_chars: int = 8000) -> str:
    doc = Document(docx_path)
    chunks = []
    total = 0
    for p in doc.paragraphs:
        t = (p.text or "").strip()
        if not t:
            continue
        chunks.append(t)
        total += len(t) + 2
        if total >= max_chars:
            break
    return "\n\n".join(chunks)[:max_chars]
