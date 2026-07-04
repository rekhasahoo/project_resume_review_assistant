import { Job } from "./job";

export interface JobSummary extends Pick<Job, "id" | "title" | "status" | "created_at"> {
  candidate_count: number;
}

export interface DashboardSummary {
  total_jobs: number;
  total_candidates: number;
  jobs: JobSummary[];
}
