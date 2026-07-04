import { apiFetch } from "./api";
import { MatchResult, ResumeUploadResult } from "@/types/resume";

export async function uploadResumes(
  jobId: number,
  files: File[]
): Promise<ResumeUploadResult[]> {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file));

  return apiFetch<ResumeUploadResult[]>(`/jobs/${jobId}/resumes`, {
    method: "POST",
    body: formData,
  });
}

export async function listResumeResults(jobId: number): Promise<MatchResult[]> {
  return apiFetch<MatchResult[]>(`/jobs/${jobId}/resumes`);
}

export async function getResumeResult(jobId: number, resumeId: number): Promise<MatchResult> {
  return apiFetch<MatchResult>(`/jobs/${jobId}/resumes/${resumeId}`);
}
