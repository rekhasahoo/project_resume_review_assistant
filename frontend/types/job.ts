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
