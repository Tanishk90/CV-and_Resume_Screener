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
            parts: list[str] = []

            for section in doc.sections:
                for hp in section.header.paragraphs:
                    if hp.text.strip():
                        parts.append(hp.text)

            for p in doc.paragraphs:
                if p.text.strip():
                    parts.append(p.text)

            seen_cells: set[int] = set()
            for table in doc.tables:
                for row in table.rows:
                    row_texts: list[str] = []
                    for cell in row.cells:
                        cell_id = id(cell._tc)
                        if cell_id in seen_cells:
                            continue
                        seen_cells.add(cell_id)
                        cell_text = " ".join(
                            p.text.strip() for p in cell.paragraphs if p.text.strip()
                        )
                        if cell_text:
                            row_texts.append(cell_text)
                    if row_texts:
                        parts.append(" | ".join(row_texts))

            for section in doc.sections:
                for fp in section.footer.paragraphs:
                    if fp.text.strip():
                        parts.append(fp.text)

            return "\n".join(parts).strip()
    except Exception as exc:
        raise ValueError(
            "Could not parse the uploaded file. Please ensure it is a valid, uncorrupted file."
        ) from exc

    # .txt or .md
    return content.decode("utf-8", errors="replace").strip()
