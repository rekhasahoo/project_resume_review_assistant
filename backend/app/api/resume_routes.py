from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session

from app.core.deps import get_db, get_current_user
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.config import settings
from app.schemas.resume_schema import ResumeUploadResponse, MatchResultResponse
from app.services.parser_service import extract_text_from_pdf_with_fallback
from app.services.document_processing_service import process_document_for_rag
from app.services.evidence_validation_service import validate_match_evidence
from app.services.retrieval_service import retrieve_resume_evidence
from app.ai.azure.client import ChatModelConfigurationError
from app.ai.azure.resume_extractor import extract_resume_data
from app.ai.azure.matcher import match_resume_to_jd, match_resume_to_jd_with_evidence
from app.ai.azure.guardrails import validate_resume_document
from app.repository.job_repository import get_job_by_id, get_jd_by_job_id
from app.repository.resume_repository import (
    create_match_for_resume,
    create_resume_record,
    get_resumes_for_jd,
)
from app.utils.file_utils import save_upload_file
from app.utils.validator import is_allowed_file, is_valid_pdf, detect_disguised_image
from database.models.user import User

router = APIRouter(prefix="/api/jobs/{job_id}/resumes", tags=["resumes"])


def _build_match_response(
    resume, candidate_name: str | None, job_requirements: dict | None = None
) -> MatchResultResponse:
    """Helper to build MatchResultResponse from a Resume ORM object."""
    match = resume.match_result
    candidate_profile = resume.extracted_data or None
    if candidate_profile == {}:
        candidate_profile = None

    return MatchResultResponse(
        id=match.id,
        resume_id=resume.id,
        candidate_name=candidate_name,
        match_score=match.match_score,
        recommendation=match.recommendation,
        summary=match.summary,
        matched_skills=match.matched_skills or [],
        missing_skills=match.missing_skills or [],
        skill_gap_feedback=match.skill_gap_feedback or [],
        evidence=match.evidence or [],
        retrieval_metadata=match.retrieval_metadata or {},
        experience_fit=match.experience_fit,
        created_at=match.created_at,
        action=match.action,
        resume_guardrail=match.resume_guardrail,
        candidate_profile=candidate_profile,
        job_requirements=job_requirements or None,
    )


@router.post("", response_model=list[ResumeUploadResponse])
async def upload_resumes(
    job_id: int,
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = get_job_by_id(db, job_id, current_user.id)
    if not job:
        raise NotFoundException("Job not found")

    jd = get_jd_by_job_id(db, job_id)
    if not jd:
        raise NotFoundException("Job description not found for this job")

    results = []
    for file in files:
        if not is_allowed_file(file.filename):
            raise BadRequestException(f"Unsupported file type: {file.filename}. Only PDF files are accepted.")

        file_bytes = await file.read()

        disguised_image = detect_disguised_image(file_bytes)
        if disguised_image:
            raise BadRequestException(
                f"'{file.filename}' appears to be a {disguised_image} saved with a .pdf extension, "
                "not an actual PDF document. Please upload a genuine PDF resume."
            )
        if not is_valid_pdf(file_bytes):
            raise BadRequestException(
                f"'{file.filename}' is not a valid PDF file. Please upload a genuine PDF document."
            )

        resume_text, extraction_source = extract_text_from_pdf_with_fallback(file_bytes)
        if not resume_text.strip():
            raise BadRequestException(
                f"Could not extract any readable text from '{file.filename}'. "
                "This usually means the PDF only contains scanned images with no OCR text layer. "
                "Please upload a text-based or OCR-readable PDF resume."
            )

        file.file.seek(0)
        file_path = save_upload_file(file, settings.UPLOAD_DIR_RESUMES)

        resume = create_resume_record(
            db=db,
            jd_id=jd.id,
            raw_text=resume_text,
            extracted_data={},
            file_path=file_path,
        )
        cleaned_resume_text, _ = process_document_for_rag(
            db=db,
            text=resume_text,
            document_type="resume",
            extraction_source=extraction_source,
            job_id=job_id,
            jd_id=jd.id,
            resume_id=resume.id,
        )
        resume.raw_text = cleaned_resume_text
        db.commit()

        # --- Guardrail: verify this is actually a resume before running the
        # expensive extraction / JD comparison / scoring pipeline. ---
        resume_guardrail = validate_resume_document(cleaned_resume_text)

        if resume_guardrail["file_type_decision"] == "irrelevant_file_uploaded":
            match_data = {
                "match_score": 0,
                "recommendation": "Reject",
                "summary": None,
                "matched_skills": [],
                "missing_skills": [],
                "skill_gap_feedback": [],
                "evidence": [],
                "experience_fit": None,
                "retrieval_metadata": {},
                "action": "irrelevant_file_uploaded",
                "resume_guardrail": resume_guardrail,
            }
            create_match_for_resume(db, resume.id, jd.id, match_data)
            db.refresh(resume)

            results.append(
                ResumeUploadResponse(
                    resume_id=resume.id,
                    candidate_name=resume.candidate_name,
                    match_result=_build_match_response(resume, resume.candidate_name),
                )
            )
            continue

        try:
            resume_extracted = extract_resume_data(cleaned_resume_text)
        except ChatModelConfigurationError as exc:
            raise BadRequestException(str(exc)) from exc
        resume.extracted_data = resume_extracted
        resume.candidate_name = resume_extracted.get("candidate_name")
        resume.candidate_email = resume_extracted.get("candidate_email")
        db.commit()

        evidence_chunks, retrieval_metadata = retrieve_resume_evidence(db, resume.id, jd.id, jd.extracted_data)
        if settings.RAG_ENABLE_EVIDENCE_MATCHING and evidence_chunks:
            try:
                match_data = match_resume_to_jd_with_evidence(
                    resume_extracted, jd.extracted_data, evidence_chunks
                )
            except ChatModelConfigurationError as exc:
                raise BadRequestException(str(exc)) from exc
            match_data = validate_match_evidence(match_data, evidence_chunks)
        else:
            try:
                match_data = match_resume_to_jd(resume_extracted, jd.extracted_data)
            except ChatModelConfigurationError as exc:
                raise BadRequestException(str(exc)) from exc
        match_data["retrieval_metadata"] = retrieval_metadata
        match_data["resume_guardrail"] = resume_guardrail
        match_data["action"] = "accept" if match_data.get("recommendation") == "Shortlist" else "reject"
        create_match_for_resume(db, resume.id, jd.id, match_data)
        db.refresh(resume)

        results.append(
            ResumeUploadResponse(
                resume_id=resume.id,
                candidate_name=resume.candidate_name,
                match_result=_build_match_response(resume, resume.candidate_name, jd.extracted_data),
            )
        )

    return results


@router.get("/{resume_id}", response_model=MatchResultResponse)
def get_resume_result(
    job_id: int, resume_id: int, db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = get_job_by_id(db, job_id, current_user.id)
    if not job:
        raise NotFoundException("Job not found")

    jd = get_jd_by_job_id(db, job_id)
    resumes = get_resumes_for_jd(db, jd.id) if jd else []
    resume = next((r for r in resumes if r.id == resume_id), None)
    if not resume or not resume.match_result:
        raise NotFoundException("Result not found")

    return _build_match_response(resume, resume.candidate_name, jd.extracted_data if jd else None)


@router.get("", response_model=list[MatchResultResponse])
def list_resume_results(
    job_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user),
):
    job = get_job_by_id(db, job_id, current_user.id)
    if not job:
        raise NotFoundException("Job not found")

    jd = get_jd_by_job_id(db, job_id)
    if not jd:
        raise NotFoundException("Job description not found for this job")

    resumes = get_resumes_for_jd(db, jd.id)
    return [_build_match_response(r, r.candidate_name, jd.extracted_data) for r in resumes]
