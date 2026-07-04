import { apiFetch } from "./api";
import { Job, JobDetail, CreateJobPayload, JobCreateResult } from "@/types/job";
import { DashboardSummary } from "@/types/result";

export async function listJobs(): Promise<Job[]> {
  return apiFetch<Job[]>("/jobs");
}

export async function getJob(jobId: number): Promise<JobDetail> {
  return apiFetch<JobDetail>(`/jobs/${jobId}`);
}

export async function createJob(payload: CreateJobPayload): Promise<JobCreateResult> {
  const formData = new FormData();
  formData.append("title", payload.title);
  if (payload.department) formData.append("department", payload.department);
  if (payload.location) formData.append("location", payload.location);
  if (payload.jd_text) formData.append("jd_text", payload.jd_text);
  if (payload.jd_file) formData.append("jd_file", payload.jd_file);

  return apiFetch<JobCreateResult>("/jobs", {
    method: "POST",
    body: formData,
  });
}

export async function getDashboardSummary(): Promise<DashboardSummary> {
  return apiFetch<DashboardSummary>("/dashboard/summary");
}
