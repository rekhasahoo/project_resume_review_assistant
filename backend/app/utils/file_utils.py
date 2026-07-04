import os
import uuid
from fastapi import UploadFile


def save_upload_file(file: UploadFile, directory: str) -> str:
    """Saves an uploaded file to disk with a unique name, returns the file path."""
    os.makedirs(directory, exist_ok=True)
    ext = os.path.splitext(file.filename)[1] or ".pdf"
    unique_name = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(directory, unique_name)

    with open(file_path, "wb") as f:
        f.write(file.file.read())

    file.file.seek(0)  # reset pointer in case caller needs to re-read
    return file_path
