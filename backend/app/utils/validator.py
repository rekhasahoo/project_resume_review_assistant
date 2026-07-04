ALLOWED_EXTENSIONS = {".pdf"}


def is_allowed_file(filename: str) -> bool:
    if not filename:
        return False
    ext = filename[filename.rfind(".") :].lower() if "." in filename else ""
    return ext in ALLOWED_EXTENSIONS
