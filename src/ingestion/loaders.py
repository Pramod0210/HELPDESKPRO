from pypdf import PdfReader
from docx import Document as DocxDocument
import markdown
from pathlib import Path

def load_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)

def load_docx(file_path: str) -> str:
    doc = DocxDocument(file_path)
    return "\n".join(p.text for p in doc.paragraphs)

def load_markdown(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        return markdown.markdown(f.read())

def load_document(file_path: str) -> str:
    suffix = Path(file_path).suffix.lower()
    if suffix == ".pdf":
        return load_pdf(file_path)
    elif suffix == ".docx":
        return load_docx(file_path)
    elif suffix in [".md", ".markdown"]:
        return load_markdown(file_path)
    else:
        raise ValueError(f"Unsupported file type: {suffix}")
