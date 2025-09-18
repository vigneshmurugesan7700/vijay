from typing import Optional


def extract_text_from_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def extract_text_from_docx(path: str) -> str:
    try:
        from docx import Document  # python-docx
    except Exception:
        raise RuntimeError("python-docx is required to parse .docx files. Please install requirements.")
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs)


def extract_text_from_pdf(path: str) -> str:
    # Try PyMuPDF first for speed and accuracy
    try:
        import fitz  # PyMuPDF
        text_parts = []
        with fitz.open(path) as doc:
            for page in doc:
                text_parts.append(page.get_text())
        return "\n".join(text_parts)
    except Exception:
        pass
    # Fallback to pdfplumber
    try:
        import pdfplumber
        text_parts = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                text_parts.append(page.extract_text() or "")
        return "\n".join(text_parts)
    except Exception as e:
        raise RuntimeError(f"Failed to parse PDF: {e}")


def extract_text(path: str) -> str:
    path_lower = path.lower()
    if path_lower.endswith(".txt"):
        return extract_text_from_txt(path)
    if path_lower.endswith(".docx"):
        return extract_text_from_docx(path)
    if path_lower.endswith(".pdf"):
        return extract_text_from_pdf(path)
    raise ValueError("Unsupported file type. Please upload .pdf, .docx, or .txt")
