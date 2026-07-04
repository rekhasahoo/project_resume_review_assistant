from sqlalchemy import Column, Integer, Float, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from database.base import Base


class MatchResult(Base):
    __tablename__ = "match_results"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False, unique=True)
    jd_id = Column(Integer, ForeignKey("job_descriptions.id"), nullable=False)

    match_score = Column(Float, nullable=False)
    recommendation = Column(String, nullable=False)  # "Shortlist" / "Reject"
    summary = Column(Text, nullable=True)
    matched_skills = Column(JSON, nullable=True)
    missing_skills = Column(JSON, nullable=True)
    skill_gap_feedback = Column(JSON, nullable=True)  # [{ skill, why_it_matters, how_to_improve }]
    evidence = Column(JSON, nullable=True)
    retrieval_metadata = Column(JSON, nullable=True)
    experience_fit = Column(String, nullable=True)

    # "accept" | "reject" | "irrelevant_file_uploaded"
    action = Column(String, nullable=True)
    # Stored output of the RESUME_GUARDRAIL_PROMPT validation for this resume
    resume_guardrail = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    resume = relationship("Resume", back_populates="match_result")
