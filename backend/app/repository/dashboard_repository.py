from sqlalchemy.orm import Session
from sqlalchemy import func
from database.models.job import Job
from database.models.job_description import JobDescription
from database.models.resume import Resume


def get_dashboard_summary_for_user(db: Session, user_id: int) -> dict:
    """
    Single query: jobs + candidate counts via LEFT JOIN through JobDescription,
    instead of looping per job (N+1). This is the 'view' equivalent — if this
    grows more complex later (e.g. average score per job, shortlist rate),
    this is the function to extend, or promote to a real SQL VIEW if reused
    elsewhere.
    """
    rows = (
        db.query(
            Job.id,
            Job.title,
            Job.status,
            Job.created_at,
            func.count(Resume.id).label("candidate_count"),
        )
        .outerjoin(JobDescription, JobDescription.job_id == Job.id)
        .outerjoin(Resume, Resume.jd_id == JobDescription.id)
        .filter(Job.user_id == user_id)
        .group_by(Job.id)
        .order_by(Job.created_at.desc())
        .all()
    )

    jobs = [
        {
            "id": r.id,
            "title": r.title,
            "status": r.status,
            "created_at": r.created_at,
            "candidate_count": r.candidate_count,
        }
        for r in rows
    ]

    return {
        "total_jobs": len(jobs),
        "total_candidates": sum(j["candidate_count"] for j in jobs),
        "jobs": jobs,
    }
