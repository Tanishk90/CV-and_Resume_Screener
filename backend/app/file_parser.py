import io
from pathlib import Path
from docx import Document
from pypdf import PdfReader

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


def validate_upload_extension(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{ext or 'unknown'}'. Allowed formats: .pdf, .docx, .txt, .md."
        )
    return ext


def extract_text_from_upload(filename: str, content: bytes) -> str:
    ext = validate_upload_extension(filename)
    try:
        if ext == ".pdf":
            reader = PdfReader(io.BytesIO(content))
            pages = [page.extract_text() or "" for page in reader.pages]
            return "\n".join(pages).strip()
        if ext == ".docx":
            doc = Document(io.BytesIO(content))
            return "\n".join(p.text for p in doc.paragraphs).strip()
    except Exception as exc:
        raise ValueError(
            "Could not parse the uploaded file. Please ensure it is a valid, uncorrupted file."
        ) from exc

    # .txt or .md
    return content.decode("utf-8", errors="replace").strip()
