import io
import pdfplumber

from app.core.config import settings
from app.services.ocr_service import extract_text_with_local_ocr


def extract_text_from_pdf(file_bytes: bytes) -> str:
    text_parts = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts).strip()


def extract_text_from_pdf_with_fallback(file_bytes: bytes) -> tuple[str, str]:
    text = extract_text_from_pdf(file_bytes)
    if len(text.strip()) >= settings.MIN_EXTRACTED_TEXT_LENGTH:
        return text, "pdf_text"

    if settings.OCR_PROVIDER.lower() == "local":
        ocr_text = extract_text_with_local_ocr(file_bytes)
        if ocr_text.strip():
            return ocr_text, "ocr"

    return text, "pdf_text"
