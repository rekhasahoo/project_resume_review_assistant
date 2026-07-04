ALLOWED_EXTENSIONS = {".pdf"}
PDF_MAGIC_BYTES = b"%PDF-"
# Common image magic bytes so we can give a clear, specific error when someone
# uploads a photo/screenshot renamed with a .pdf extension.
IMAGE_SIGNATURES = {
    b"\xff\xd8\xff": "JPEG image",
    b"\x89PNG\r\n\x1a\n": "PNG image",
    b"GIF87a": "GIF image",
    b"GIF89a": "GIF image",
    b"BM": "BMP image",
    b"RIFF": "WEBP image",
}


def is_allowed_file(filename: str) -> bool:
    if not filename:
        return False
    ext = filename[filename.rfind(".") :].lower() if "." in filename else ""
    return ext in ALLOWED_EXTENSIONS


def detect_disguised_image(file_bytes: bytes) -> str | None:
    """Returns a human-readable image type name if the bytes are actually an
    image file (e.g. a JPEG/PNG renamed with a .pdf extension), else None."""
    header = file_bytes[:16]
    for signature, label in IMAGE_SIGNATURES.items():
        if header.startswith(signature):
            return label
    return None


def is_valid_pdf(file_bytes: bytes) -> bool:
    """Checks the actual file content (not just the extension) starts with the
    PDF magic header."""
    return file_bytes[:5] == PDF_MAGIC_BYTES
