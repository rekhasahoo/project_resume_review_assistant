from sqlalchemy.orm import Session
from database.models.job import Job
from database.models.job_description import JobDescription


def create_job_with_jd(
    db: Session, user_id: int, title: str, department: str | None,
    location: str | None, jd_text: str, jd_extracted_data: dict, jd_file_path: str | None = None,
) -> Job:
    job = Job(user_id=user_id, title=title, department=department, location=location)
    db.add(job)
    db.flush()  # get job.id before commit

    jd = JobDescription(
        job_id=job.id,
        raw_text=jd_text,
        extracted_data=jd_extracted_data,
        file_path=jd_file_path,
    )
    db.add(jd)
    db.commit()
    db.refresh(job)
    return job


def get_jobs_for_user(db: Session, user_id: int) -> list[Job]:
    return db.query(Job).filter(Job.user_id == user_id).order_by(Job.created_at.desc()).all()


def get_job_by_id(db: Session, job_id: int, user_id: int) -> Job | None:
    return db.query(Job).filter(Job.id == job_id, Job.user_id == user_id).first()


def get_jd_by_job_id(db: Session, job_id: int) -> JobDescription | None:
    return db.query(JobDescription).filter(JobDescription.job_id == job_id).first()
