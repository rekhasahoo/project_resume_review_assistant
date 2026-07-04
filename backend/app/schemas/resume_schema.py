from pydantic import BaseModel
from typing import Optional, List, Any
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


class GuardrailResult(BaseModel):
    file_type_decision: str
    confidence: str
    reason: str
    warning_required: bool
    warning_type: str
    warning_title: str
    warning_message: str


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

    # --- Additive fields for the candidate detail report / guardrail flow ---
    # "accept" | "reject" | "irrelevant_file_uploaded". Existing consumers that
    # only read the fields above are unaffected.
    action: Optional[str] = None
    resume_guardrail: Optional[GuardrailResult] = None
    candidate_profile: Optional[dict] = None
    job_requirements: Optional[dict] = None

    model_config = {"from_attributes": True}


class ResumeUploadResponse(BaseModel):
    resume_id: int
    candidate_name: Optional[str] = None
    match_result: MatchResultResponse
