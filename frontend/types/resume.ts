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

export interface GuardrailResult {
  file_type_decision: string;
  confidence: "high" | "medium" | "low" | string;
  reason: string;
  warning_required: boolean;
  warning_type: "none" | "error" | string;
  warning_title: string;
  warning_message: string;
}

export interface CandidateProfile {
  candidate_name?: string | null;
  candidate_email?: string | null;
  total_experience_years?: number | null;
  skills?: string[];
  education?: string[];
  work_history?: { company: string; role: string; duration: string }[];
}

export interface JobRequirements {
  job_title?: string;
  required_skills?: string[];
  preferred_skills?: string[];
  min_experience_years?: number;
  education_requirement?: string | null;
  key_responsibilities?: string[];
}

export type FinalAction = "accept" | "reject" | "irrelevant_file_uploaded";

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

  // Additive fields for the guardrail / candidate report flow. Older API
  // responses that don't include these will simply have them undefined.
  action?: FinalAction;
  resume_guardrail?: GuardrailResult | null;
  candidate_profile?: CandidateProfile | null;
  job_requirements?: JobRequirements | null;
}

export interface ResumeUploadResult {
  resume_id: number;
  candidate_name: string | null;
  match_result: MatchResult;
}
