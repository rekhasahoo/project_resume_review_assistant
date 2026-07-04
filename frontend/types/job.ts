import { GuardrailResult } from "./resume";

export interface Job {
  id: number;
  title: string;
  department: string | null;
  location: string | null;
  status: string;
  created_at: string;
}

export interface JobDetail extends Job {
  jd_extracted_data: {
    job_title?: string;
    required_skills?: string[];
    preferred_skills?: string[];
    min_experience_years?: number;
    education_requirement?: string | null;
    key_responsibilities?: string[];
  } | null;
  candidate_count: number;
}

export interface CreateJobPayload {
  title: string;
  department?: string;
  location?: string;
  jd_text?: string;
  jd_file?: File;
}

// Response shape for POST /jobs. On success, id/title/... are populated
// (same fields as Job, so existing code reading job.id keeps working).
// On JD guardrail failure, those are null and jd_guardrail is populated.
export interface JobCreateResult {
  action: "accept" | "irrelevant_file_uploaded" | string;
  message?: string | null;
  id?: number | null;
  title?: string | null;
  department?: string | null;
  location?: string | null;
  status?: string | null;
  created_at?: string | null;
  jd_guardrail?: GuardrailResult | null;
}
