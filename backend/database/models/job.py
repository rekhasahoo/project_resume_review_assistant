from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database.base import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    department = Column(String, nullable=True)
    location = Column(String, nullable=True)
    status = Column(String, default="open")  # open / closed
    created_at = Column(DateTime, default=datetime.utcnow)

    job_description = relationship(
        "JobDescription", back_populates="job", uselist=False, cascade="all, delete-orphan"
    )
