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
from app.repository.job_repository import get_job_by_id, get_jd_by_job_id
from app.repository.resume_repository import (
    create_match_for_resume,
    create_resume_record,
    get_resumes_for_jd,
)
from app.utils.file_utils import save_upload_file
from app.utils.validator import is_allowed_file
from database.models.user import User

router = APIRouter(prefix="/api/jobs/{job_id}/resumes", tags=["resumes"])


def _build_match_response(resume, candidate_name: str | None) -> MatchResultResponse:
    """Helper to build MatchResultResponse from a Resume ORM object."""
    return MatchResultResponse(
        id=resume.match_result.id,
        resume_id=resume.id,
        candidate_name=candidate_name,
        match_score=resume.match_result.match_score,
        recommendation=resume.match_result.recommendation,
        summary=resume.match_result.summary,
        matched_skills=resume.match_result.matched_skills or [],
        missing_skills=resume.match_result.missing_skills or [],
        skill_gap_feedback=resume.match_result.skill_gap_feedback or [],
        evidence=resume.match_result.evidence or [],
        retrieval_metadata=resume.match_result.retrieval_metadata or {},
        experience_fit=resume.match_result.experience_fit,
        created_at=resume.match_result.created_at,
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
            raise BadRequestException(f"Unsupported file type: {file.filename}")

        file_bytes = await file.read()
        resume_text, extraction_source = extract_text_from_pdf_with_fallback(file_bytes)
        if not resume_text.strip():
            raise BadRequestException(f"Could not extract text from: {file.filename}")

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
        try:
            resume_extracted = extract_resume_data(cleaned_resume_text)
        except ChatModelConfigurationError as exc:
            raise BadRequestException(str(exc)) from exc
        resume.raw_text = cleaned_resume_text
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
        create_match_for_resume(db, resume.id, jd.id, match_data)
        db.refresh(resume)

        results.append(
            ResumeUploadResponse(
                resume_id=resume.id,
                candidate_name=resume.candidate_name,
                match_result=_build_match_response(resume, resume.candidate_name),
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

    return _build_match_response(resume, resume.candidate_name)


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
    return [_build_match_response(r, r.candidate_name) for r in resumes]
