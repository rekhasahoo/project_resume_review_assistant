"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { useParams } from "next/navigation";
import Header from "@/components/layout/Header";
import Sidebar from "@/components/layout/Sidebar";
import Card from "@/components/common/Card";
import Loader from "@/components/common/Loader";
import InlineWarning from "@/components/common/InlineWarning";
import ResumeUploader from "@/components/upload/ResumeUploader";
import CandidateReportCard from "@/components/results/CandidateReportCard";
import { getJob } from "@/services/jobService";
import { useUpload } from "@/hooks/useUploads";
import { useResults } from "@/hooks/useResults";
import { JobDetail } from "@/types/job";

export default function JobDetailPage() {
  const params = useParams();
  const jobId = Number(params.jobId);

  const [job, setJob] = useState<JobDetail | null>(null);
  const [loadingJob, setLoadingJob] = useState(true);

  const { results, loading: loadingResults, refresh } = useResults(jobId);
  const { upload, uploading, error: uploadError, lastResults } = useUpload(jobId, refresh);

  // --- "Analysis complete" banner: appears once an upload batch finishes,
  // clears automatically on the next upload or after a short delay. ---
  const [showUploadSuccess, setShowUploadSuccess] = useState(false);
  const wasUploading = useRef(false);
  const successTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    if (uploading) {
      wasUploading.current = true;
      setShowUploadSuccess(false);
      if (successTimer.current) clearTimeout(successTimer.current);
      return;
    }
    if (wasUploading.current && !uploadError && lastResults.length > 0) {
      setShowUploadSuccess(true);
      successTimer.current = setTimeout(() => setShowUploadSuccess(false), 6000);
    }
    wasUploading.current = false;
    return () => {
      if (successTimer.current) clearTimeout(successTimer.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [uploading]);

  const uploadSuccessMessage = useMemo(() => {
    if (!showUploadSuccess) return null;
    const validCount = lastResults.filter(
      (r) => r.match_result.action !== "irrelevant_file_uploaded"
    ).length;
    const total = lastResults.length;
    if (validCount === total) {
      return `Analysis complete — ${total} resume${total !== 1 ? "s" : ""} processed successfully.`;
    }
    return `Analysis complete — ${validCount} of ${total} resume${total !== 1 ? "s" : ""} processed successfully.`;
  }, [showUploadSuccess, lastResults]);

  useEffect(() => {
    if (!jobId) return;
    getJob(jobId)
      .then(setJob)
      .finally(() => setLoadingJob(false));
  }, [jobId]);

  // Surface a guardrail warning below the Upload & Analyze button whenever the
  // most recent upload batch contained a file that failed resume validation.
  const resumeWarning = useMemo(() => {
    const invalid = lastResults.find(
      (r) =>
        r.match_result.action === "irrelevant_file_uploaded" ||
        r.match_result.resume_guardrail?.warning_required
    );
    if (!invalid) return null;

    const invalidCount = lastResults.filter(
      (r) =>
        r.match_result.action === "irrelevant_file_uploaded" ||
        r.match_result.resume_guardrail?.warning_required
    ).length;

    const guardrail = invalid.match_result.resume_guardrail;
    return {
      title: guardrail?.warning_title || "Invalid Resume Uploaded",
      message:
        (guardrail?.warning_message ||
          "The uploaded file does not appear to be a valid resume/CV. Please upload a proper candidate resume document and try again.") +
        (invalidCount > 1 ? ` (${invalidCount} files were flagged.)` : ""),
    };
  }, [lastResults]);

  return (
    <div>
      <Header />
      <div className="flex">
        <Sidebar />
        <main className="flex-1 max-w-6xl mx-auto px-6 py-8">
          {loadingJob ? (
            <Loader />
          ) : job ? (
            <>
              <div className="mb-6">
                <h1 className="text-2xl font-semibold">{job.title}</h1>
                <p className="text-sm text-gray-500">
                  {job.department || "—"} {job.location ? `· ${job.location}` : ""} ·{" "}
                  {job.candidate_count} candidate{job.candidate_count !== 1 ? "s" : ""} screened
                </p>
              </div>

              {job.jd_extracted_data && (
                <Card className="mb-6">
                  <h2 className="font-medium mb-3">Extracted Requirements</h2>
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <p className="text-gray-500 mb-1">Required Skills</p>
                      <p>{job.jd_extracted_data.required_skills?.join(", ") || "—"}</p>
                    </div>
                    <div>
                      <p className="text-gray-500 mb-1">Preferred Skills</p>
                      <p>{job.jd_extracted_data.preferred_skills?.join(", ") || "—"}</p>
                    </div>
                    <div>
                      <p className="text-gray-500 mb-1">Min. Experience</p>
                      <p>{job.jd_extracted_data.min_experience_years ?? "—"} years</p>
                    </div>
                    <div>
                      <p className="text-gray-500 mb-1">Education</p>
                      <p>{job.jd_extracted_data.education_requirement || "—"}</p>
                    </div>
                  </div>
                </Card>
              )}

              <Card className="mb-6">
                <h2 className="font-medium mb-3">Upload Resumes</h2>
                <p className="text-xs text-gray-500 mb-3">
                  You can select one or many PDF resumes at once — each is scored against this JD.
                </p>
                <ResumeUploader onUpload={upload} uploading={uploading} />
                {uploadError && <p className="text-sm text-red-600 mt-2">{uploadError}</p>}
                {uploadSuccessMessage && (
                  <div className="mt-3 rounded-lg border border-green-200 bg-green-50 px-4 py-3 text-sm text-green-700">
                    {uploadSuccessMessage}
                  </div>
                )}
                {resumeWarning && (
                  <InlineWarning title={resumeWarning.title} message={resumeWarning.message} />
                )}
              </Card>

              <Card>
                <h2 className="font-medium mb-4">Candidates (most recent first)</h2>
                {loadingResults ? (
                  <Loader />
                ) : results.length === 0 ? (
                  <p className="text-sm text-gray-400">
                    No candidates screened yet. Upload resumes above to get started.
                  </p>
                ) : (
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                    {results.map((result) => (
                      <CandidateReportCard key={result.resume_id} result={result} jobId={jobId} />
                    ))}
                  </div>
                )}
              </Card>
            </>
          ) : (
            <p className="text-sm text-red-600">Job not found.</p>
          )}
        </main>
      </div>
    </div>
  );
}
