from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional

from app.core.deps import get_db, get_current_user
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.config import settings
from app.schemas.job_schema import JobResponse, JobDetailResponse, JobCreateResult
from app.services.parser_service import extract_text_from_pdf_with_fallback
from app.services.document_processing_service import process_document_for_rag
from app.ai.azure.client import ChatModelConfigurationError
from app.ai.azure.jd_extractor import extract_jd_data
from app.ai.azure.guardrails import validate_jd_document
from app.repository.job_repository import (
    create_job_with_jd, get_jobs_for_user, get_job_by_id, get_jd_by_job_id,
)
from app.repository.resume_repository import count_resumes_for_jd
from app.utils.file_utils import save_upload_file
from app.utils.validator import is_allowed_file, is_valid_pdf, detect_disguised_image
from database.models.user import User

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.post("", response_model=JobCreateResult)
async def create_job(
    title: str = Form(...),
    department: Optional[str] = Form(None),
    location: Optional[str] = Form(None),
    jd_text: Optional[str] = Form(None),
    jd_file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a job posting + its JD. JD can be provided as pasted text or a PDF file."""
    if not jd_text and not jd_file:
        raise BadRequestException("Provide either jd_text or jd_file")

    file_path = None
    extraction_source = "pasted_text"
    if jd_file:
        if not is_allowed_file(jd_file.filename):
            raise BadRequestException("Only PDF files are supported")
        file_bytes = await jd_file.read()

        disguised_image = detect_disguised_image(file_bytes)
        if disguised_image:
            raise BadRequestException(
                f"'{jd_file.filename}' appears to be a {disguised_image} saved with a .pdf extension, "
                "not an actual PDF document. Please upload a genuine PDF job description."
            )
        if not is_valid_pdf(file_bytes):
            raise BadRequestException(
                f"'{jd_file.filename}' is not a valid PDF file. Please upload a genuine PDF document."
            )

        jd_text, extraction_source = extract_text_from_pdf_with_fallback(file_bytes)
        jd_file.file.seek(0)
        file_path = save_upload_file(jd_file, settings.UPLOAD_DIR_JDS)

    if not jd_text or not jd_text.strip():
        raise BadRequestException(
            "Could not extract any readable text from the JD file. This usually means the PDF only "
            "contains scanned images with no OCR text layer. Please paste the text instead, or upload "
            "a text-based/OCR-readable PDF."
        )

    # --- Guardrail: verify this content is actually a job description before
    # creating the job / running JD extraction. ---
    jd_guardrail = validate_jd_document(jd_text)
    if jd_guardrail["file_type_decision"] == "irrelevant_file_uploaded":
        return JobCreateResult(
            action="irrelevant_file_uploaded",
            message="The uploaded/provided content does not appear to be a valid job description.",
            jd_guardrail=jd_guardrail,
        )

    job = create_job_with_jd(
        db=db,
        user_id=current_user.id,
        title=title,
        department=department,
        location=location,
        jd_text=jd_text,
        jd_extracted_data={},
        jd_file_path=file_path,
    )
    jd = get_jd_by_job_id(db, job.id)
    if jd:
        cleaned_jd_text, _ = process_document_for_rag(
            db=db,
            text=jd_text,
            document_type="jd",
            extraction_source=extraction_source,
            job_id=job.id,
            jd_id=jd.id,
        )
        try:
            jd_extracted = extract_jd_data(cleaned_jd_text)
        except ChatModelConfigurationError as exc:
            raise BadRequestException(str(exc)) from exc
        jd.raw_text = cleaned_jd_text
        jd.extracted_data = jd_extracted
        db.commit()

    return JobCreateResult(
        action="accept",
        id=job.id,
        title=job.title,
        department=job.department,
        location=job.location,
        status=job.status,
        created_at=job.created_at,
        jd_guardrail=jd_guardrail,
    )


@router.get("", response_model=list[JobResponse])
def list_jobs(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_jobs_for_user(db, current_user.id)


@router.get("/{job_id}", response_model=JobDetailResponse)
def get_job(job_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    job = get_job_by_id(db, job_id, current_user.id)
    if not job:
        raise NotFoundException("Job not found")

    jd = get_jd_by_job_id(db, job_id)
    candidate_count = count_resumes_for_jd(db, jd.id) if jd else 0

    return JobDetailResponse(
        id=job.id, title=job.title, department=job.department, location=job.location,
        status=job.status, created_at=job.created_at,
        jd_extracted_data=jd.extracted_data if jd else None,
        candidate_count=candidate_count,
    )
