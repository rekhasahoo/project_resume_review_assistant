from sqlalchemy.orm import Session, joinedload
from database.models.resume import Resume
from database.models.match_result import MatchResult


def create_resume_with_match(
    db: Session, jd_id: int, raw_text: str, extracted_data: dict,
    match_data: dict, file_path: str | None = None,
) -> Resume:
    resume = create_resume_record(db, jd_id, raw_text, extracted_data, file_path)
    create_match_for_resume(db, resume.id, jd_id, match_data)
    db.refresh(resume)
    return resume


def create_resume_record(
    db: Session, jd_id: int, raw_text: str, extracted_data: dict, file_path: str | None = None
) -> Resume:
    resume = Resume(
        jd_id=jd_id,
        candidate_name=extracted_data.get("candidate_name"),
        candidate_email=extracted_data.get("candidate_email"),
        raw_text=raw_text,
        extracted_data=extracted_data,
        file_path=file_path,
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume


def create_match_for_resume(db: Session, resume_id: int, jd_id: int, match_data: dict) -> MatchResult:
    match = db.query(MatchResult).filter(MatchResult.resume_id == resume_id).first()
    if match is None:
        match = MatchResult(resume_id=resume_id, jd_id=jd_id)
        db.add(match)

    match.jd_id = jd_id
    match.match_score = match_data.get("match_score", 0)
    match.recommendation = match_data.get("recommendation", "Reject")
    match.summary = match_data.get("summary")
    match.matched_skills = match_data.get("matched_skills", [])
    match.missing_skills = match_data.get("missing_skills", [])
    match.skill_gap_feedback = match_data.get("skill_gap_feedback", [])
    match.evidence = match_data.get("evidence", [])
    match.retrieval_metadata = match_data.get("retrieval_metadata", {})
    match.experience_fit = match_data.get("experience_fit")
    match.action = match_data.get("action")
    match.resume_guardrail = match_data.get("resume_guardrail")
    db.commit()
    db.refresh(match)
    return match


def get_resumes_for_jd(db: Session, jd_id: int) -> list[Resume]:
    return (
        db.query(Resume)
        .options(joinedload(Resume.match_result))
        .filter(Resume.jd_id == jd_id)
        .join(MatchResult)
        .order_by(Resume.created_at.desc())
        .all()
    )


def count_resumes_for_jd(db: Session, jd_id: int) -> int:
    return db.query(Resume).filter(Resume.jd_id == jd_id).count()
