from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class SkillGapFeedback(BaseModel):
    skill: str
    why_it_matters: str
    how_to_improve: str


class MatchEvidence(BaseModel):
    skill: Optional[str] = None
    resume_chunk_id: Optional[int] = None
    snippet: str
    confidence: Optional[str] = None
    requirement: Optional[str] = None
    requirement_type: Optional[str] = None
    similarity: Optional[float] = None


class MatchResultResponse(BaseModel):
    id: int
    resume_id: int
    candidate_name: Optional[str] = None
    match_score: float
    recommendation: str
    summary: Optional[str] = None
    matched_skills: Optional[List[str]] = []
    missing_skills: Optional[List[str]] = []
    skill_gap_feedback: Optional[List[SkillGapFeedback]] = []
    evidence: Optional[List[MatchEvidence]] = []
    retrieval_metadata: Optional[dict] = None
    experience_fit: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ResumeUploadResponse(BaseModel):
    resume_id: int
    candidate_name: Optional[str] = None
    match_result: MatchResultResponse
