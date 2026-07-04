from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from database.base import Base


class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False, unique=True)
    raw_text = Column(Text, nullable=False)
    extracted_data = Column(JSON, nullable=True)  # cached LLM extraction result
    file_path = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    job = relationship("Job", back_populates="job_description")
    resumes = relationship("Resume", back_populates="job_description", cascade="all, delete-orphan")
