export interface SkillGapFeedback {
  skill: string;
  why_it_matters: string;
  how_to_improve: string;
}

export interface MatchEvidence {
  skill?: string | null;
  resume_chunk_id?: number | null;
  snippet: string;
  confidence?: string | null;
  requirement?: string | null;
  requirement_type?: string | null;
  similarity?: number | null;
}

export interface MatchResult {
  id: number;
  resume_id: number;
  candidate_name: string | null;
  match_score: number;
  recommendation: "Shortlist" | "Reject" | string;
  summary: string | null;
  matched_skills: string[];
  missing_skills: string[];
  skill_gap_feedback: SkillGapFeedback[];
  evidence: MatchEvidence[];
  retrieval_metadata?: Record<string, unknown> | null;
  experience_fit: string | null;
  created_at: string;
}

export interface ResumeUploadResult {
  resume_id: number;
  candidate_name: string | null;
  match_result: MatchResult;
}
