"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Header from "@/components/layout/Header";
import Sidebar from "@/components/layout/Sidebar";
import Card from "@/components/common/Card";
import Loader from "@/components/common/Loader";
import ResumeUploader from "@/components/upload/ResumeUploader";
import ResultsTable from "@/components/results/ResultsTable";
import { getJob } from "@/services/jobService";
import { useUpload } from "@/hooks/useUpload";
import { useResults } from "@/hooks/useResults";
import { JobDetail } from "@/types/job";

export default function JobDetailPage() {
  const params = useParams();
  const jobId = Number(params.jobId);

  const [job, setJob] = useState<JobDetail | null>(null);
  const [loadingJob, setLoadingJob] = useState(true);

  const { results, loading: loadingResults, refresh } = useResults(jobId);
  const { upload, uploading, error: uploadError } = useUpload(jobId, refresh);

  useEffect(() => {
    if (!jobId) return;
    getJob(jobId)
      .then(setJob)
      .finally(() => setLoadingJob(false));
  }, [jobId]);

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
              </Card>

              <Card>
                <h2 className="font-medium mb-3">Candidates (ranked by match score)</h2>
                {loadingResults ? <Loader /> : <ResultsTable results={results} jobId={jobId} />}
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
