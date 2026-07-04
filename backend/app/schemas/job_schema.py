from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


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
