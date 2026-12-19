"""Local document extraction and page-aware chunking for NabdTech."""
import re
from pathlib import Path
import fitz
from modules.ocr_engine import extract_image_text


def extract_pdf_pages(file_obj, ocr_dpi=160):
    raw = file_obj.getvalue() if hasattr(file_obj, "getvalue") else file_obj.read()
    pages = []
    try:
        with fitz.open(stream=raw, filetype="pdf") as document:
            for page_number, page in enumerate(document, start=1):
                page_text = page.get_text("text").strip()
                if len(page_text) < 15:
                    pix = page.get_pixmap(dpi=ocr_dpi, alpha=False)
                    try:
                        page_text = extract_image_text(pix.tobytes("png"))
                    except RuntimeError:
                        pass  # keep whatever text the page has
                if page_text.strip():
                    pages.append({"page": page_number, "text": page_text.strip()})
    except Exception as exc:
        raise RuntimeError(f"تعذر قراءة PDF: {exc}") from exc
    return pages


def extract_docx_text(file_obj):
    try:
        from docx import Document
        raw = file_obj.getvalue() if hasattr(file_obj, "getvalue") else file_obj.read()
        import io
        doc = Document(io.BytesIO(raw))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    except Exception as exc:
        raise RuntimeError(f"تعذر قراءة Word: {exc}") from exc


def split_pages_into_chunks(pages, source, size=1000, overlap=120):
    chunks = []
    step = size - overlap
    for page in pages:
        text = re.sub(r"\s+", " ", page["text"]).strip()
        for start in range(0, len(text), step):
            part = text[start:start + size].strip()
            if part:
                chunks.append({"text": part, "source": source, "page": page.get("page")})
    return chunks


def split_text_into_chunks(text, source, size=1000, overlap=120):
    return split_pages_into_chunks([{"page": 1, "text": text}], source, size, overlap)
