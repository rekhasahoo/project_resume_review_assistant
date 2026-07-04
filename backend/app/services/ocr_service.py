def extract_text_with_local_ocr(file_bytes: bytes) -> str:
    """Best-effort local OCR fallback.

    This is intentionally optional so the app can run without OCR system
    dependencies. To enable it, install pdf2image, Pillow, pytesseract, the
    Tesseract binary, and set OCR_PROVIDER=local.
    """
    try:
        import pytesseract
        from pdf2image import convert_from_bytes
    except ImportError:
        return ""

    text_parts: list[str] = []
    images = convert_from_bytes(file_bytes)
    for image in images:
        page_text = pytesseract.image_to_string(image)
        if page_text:
            text_parts.append(page_text)
        image.close()

    return "\n".join(text_parts).strip()