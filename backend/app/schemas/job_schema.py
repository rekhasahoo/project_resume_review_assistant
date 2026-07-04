from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

from app.schemas.resume_schema import GuardrailResult


class JobCreateRequest(BaseModel):
    title: str
    department: Optional[str] = None
    location: Optional[str] = None
    jd_text: str  # pasted JD text; file upload variant handled separately in the route


class JobResponse(BaseModel):
    id: int
    title: str
    department: Optional[str]
    location: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class JobDetailResponse(JobResponse):
    jd_extracted_data: Optional[Any] = None
    candidate_count: int = 0


class JobCreateResult(BaseModel):
    """Response for POST /api/jobs.

    On success this carries the same fields as JobResponse (id, title, ...),
    so existing frontend code reading job.id / job.title keeps working.
    On JD guardrail failure, the job fields are null and jd_guardrail is
    populated instead, matching the "irrelevant_file_uploaded" flow.
    """

    action: str = "accept"
    message: Optional[str] = None
    id: Optional[int] = None
    title: Optional[str] = None
    department: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = None
    created_at: Optional[datetime] = None
    jd_guardrail: Optional[GuardrailResult] = None
