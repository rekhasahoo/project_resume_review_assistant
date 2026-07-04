"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import Header from "@/components/layout/Header";
import Sidebar from "@/components/layout/Sidebar";
import Card from "@/components/common/Card";
import Loader from "@/components/common/Loader";
import MatchRateCircle from "@/components/results/MatchRateCircle";
import ActionBadge from "@/components/results/ActionBadge";
import ProgressBar from "@/components/results/ProgressBar";
import SkillPill from "@/components/results/SkillPill";
import Pager from "@/components/common/Pager";
import { getResumeResult } from "@/services/resumeService";
import { getJob } from "@/services/jobService";
import { MatchResult } from "@/types/resume";
import { JobDetail } from "@/types/job";

export default function ResultDetailPage() {
  const params = useParams();
  const jobId = Number(params.jobId);
  const resumeId = Number(params.resumeId);

  const [result, setResult] = useState<MatchResult | null>(null);
  const [job, setJob] = useState<JobDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [skillGapIndex, setSkillGapIndex] = useState(0);
  const [evidenceIndex, setEvidenceIndex] = useState(0);

  useEffect(() => {
    setLoading(true);
    setSkillGapIndex(0);
    setEvidenceIndex(0);
    Promise.all([getResumeResult(jobId, resumeId), getJob(jobId).catch(() => null)])
      .then(([res, jobRes]) => {
        setResult(res);
        setJob(jobRes);
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load result"))
      .finally(() => setLoading(false));
  }, [jobId, resumeId]);

  const isIrrelevant = result?.action === "irrelevant_file_uploaded";
  const profile = result?.candidate_profile;

  const PAGE_SIZE = 3;
  const skillGapItems = result?.skill_gap_feedback || [];
  const skillGapTotalPages = Math.max(1, Math.ceil(skillGapItems.length / PAGE_SIZE));
  const skillGapPage = skillGapItems.slice(
    skillGapIndex * PAGE_SIZE,
    skillGapIndex * PAGE_SIZE + PAGE_SIZE
  );

  const evidenceItems = result?.evidence || [];
  const evidenceTotalPages = Math.max(1, Math.ceil(evidenceItems.length / PAGE_SIZE));
  const evidencePage = evidenceItems.slice(
    evidenceIndex * PAGE_SIZE,
    evidenceIndex * PAGE_SIZE + PAGE_SIZE
  );

  // --- Sidebar section scores (0-100) ---
  const matchedCount = result?.matched_skills?.length || 0;
  const missingCount = result?.missing_skills?.length || 0;
  const hardSkillsPct = isIrrelevant
    ? 0
    : matchedCount + missingCount > 0
    ? Math.round((matchedCount / (matchedCount + missingCount)) * 100)
    : 50;

  const searchabilityPct = isIrrelevant
    ? 0
    : Math.round(
        (((profile?.candidate_name ? 1 : 0) +
          (profile?.candidate_email ? 1 : 0) +
          (profile?.skills?.length ? 1 : 0)) /
          3) *
          100
      );

  const experiencePct = isIrrelevant
    ? 0
    : result?.experience_fit === "Exceeds requirement"
    ? 100
    : result?.experience_fit === "Meets requirement"
    ? 80
    : result?.experience_fit === "Below requirement"
    ? 30
    : 50;

  const educationPct = isIrrelevant ? 0 : profile?.education?.length ? 90 : 20;

  const formattingPct = isIrrelevant
    ? 0
    : result?.resume_guardrail?.confidence === "high"
    ? 100
    : result?.resume_guardrail?.confidence === "medium"
    ? 70
    : 45;

  return (
    <div>
      <Header />
      <div className="flex">
        <Sidebar />
        <main className="flex-1 max-w-6xl mx-auto px-6 py-8">
          <Link href={`/jobs/${jobId}`} className="text-sm text-brand hover:underline">
            ← Back to job
          </Link>

          {loading ? (
            <Loader />
          ) : error ? (
            <p className="text-sm text-red-600 mt-4">{error}</p>
          ) : result ? (
            <div className="mt-4 flex flex-col lg:flex-row gap-6">
              {/* ---------- Left sidebar ---------- */}
              <aside className="lg:w-72 shrink-0">
                <Card className="flex flex-col items-center">
                  <MatchRateCircle score={result.match_score} action={result.action || "reject"} />
                  <div className="mt-3">
                    <ActionBadge action={result.action} recommendation={result.recommendation} />
                  </div>

                  <div className="w-full mt-6">
                    <ProgressBar
                      label="Searchability"
                      percent={searchabilityPct}
                      tone={searchabilityPct >= 60 ? "good" : "warning"}
                    />
                    <ProgressBar
                      label="Hard Skills"
                      percent={hardSkillsPct}
                      tone={hardSkillsPct >= 60 ? "good" : "bad"}
                      suffix={`${missingCount} missing`}
                    />
                    <ProgressBar
                      label="Soft Skills"
                      percent={isIrrelevant ? 0 : 70}
                      tone="neutral"
                    />
                    <ProgressBar
                      label="Experience"
                      percent={experiencePct}
                      tone={experiencePct >= 60 ? "good" : experiencePct >= 40 ? "warning" : "bad"}
                    />
                    <ProgressBar
                      label="Education"
                      percent={educationPct}
                      tone={educationPct >= 60 ? "good" : "warning"}
                    />
                    <ProgressBar
                      label="Formatting / Validation"
                      percent={formattingPct}
                      tone={formattingPct >= 60 ? "good" : "warning"}
                    />
                  </div>
                </Card>
              </aside>

              {/* ---------- Right main content ---------- */}
              <div className="flex-1 flex flex-col gap-5">
                <Card>
                  <div className="flex items-start justify-between gap-3 mb-2">
                    <div>
                      <h1 className="text-xl font-semibold">Resume Screening Report</h1>
                      <p className="text-sm text-gray-500 mt-1">
                        {result.candidate_name || "Unnamed Candidate"}
                        {job?.title ? ` · ${job.title}` : ""}
                      </p>
                    </div>
                    <ActionBadge action={result.action} recommendation={result.recommendation} />
                  </div>
                </Card>

                {/* ATS / validation banner */}
                {isIrrelevant ? (
                  <Card className="border-red-200 bg-red-50">
                    <p className="font-semibold text-red-800">Irrelevant File Uploaded</p>
                    <p className="text-sm text-red-700 mt-1">
                      This file does not appear to be a candidate resume. Please upload a valid resume.
                    </p>
                    {result.resume_guardrail?.reason && (
                      <p className="text-sm text-red-700 mt-2">
                        <span className="font-medium">Reason: </span>
                        {result.resume_guardrail.reason}
                      </p>
                    )}
                    {result.resume_guardrail?.warning_message && (
                      <p className="text-sm text-red-700 mt-2">
                        {result.resume_guardrail.warning_message}
                      </p>
                    )}
                    <p className="text-sm text-red-700 mt-2">
                      Please upload a proper candidate resume PDF and try again.
                    </p>
                  </Card>
                ) : (
                  <Card className="border-green-200 bg-green-50">
                    <p className="font-semibold text-green-800">Resume Detected</p>
                    <p className="text-sm text-green-700 mt-1">
                      This uploaded document appears to be a valid candidate resume.
                    </p>
                  </Card>
                )}

                {!isIrrelevant && (
                  <>
                    {/* Summary */}
                    <Card>
                      <h2 className="font-medium mb-2">Summary</h2>
                      <p className="text-sm text-gray-700">
                        {result.summary || "No summary available for this candidate."}
                      </p>
                    </Card>

                    {/* Matched / Missing skills */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                      <Card>
                        <h2 className="font-medium text-green-700 mb-3">
                          Matched Skills ({matchedCount})
                        </h2>
                        {matchedCount ? (
                          <div className="flex flex-wrap gap-2">
                            {result.matched_skills.map((s) => (
                              <SkillPill key={s} label={s} tone="matched" />
                            ))}
                          </div>
                        ) : (
                          <p className="text-sm text-gray-400">No matched skills found.</p>
                        )}
                      </Card>

                      <Card>
                        <h2 className="font-medium text-red-700 mb-3">
                          Missing Skills ({missingCount})
                        </h2>
                        {missingCount ? (
                          <div className="flex flex-wrap gap-2">
                            {result.missing_skills.map((s) => (
                              <SkillPill key={s} label={s} tone="missing" />
                            ))}
                          </div>
                        ) : (
                          <p className="text-sm text-gray-400">No critical missing skills.</p>
                        )}
                      </Card>
                    </div>

                    {/* Experience fit */}
                    <Card>
                      <h2 className="font-medium mb-3">Experience Fit</h2>
                      <div className="flex flex-wrap items-center gap-3 text-sm">
                        <span
                          className={`font-semibold px-2.5 py-1 rounded-full text-xs ${
                            result.experience_fit === "Meets requirement"
                              ? "bg-green-100 text-green-800"
                              : result.experience_fit === "Exceeds requirement"
                              ? "bg-blue-100 text-blue-800"
                              : result.experience_fit === "Below requirement"
                              ? "bg-red-100 text-red-700"
                              : "bg-gray-100 text-gray-600"
                          }`}
                        >
                          {result.experience_fit || "Unknown"}
                        </span>
                        <span className="text-gray-500">
                          Candidate experience:{" "}
                          <span className="font-medium text-gray-800">
                            {profile?.total_experience_years ?? "—"} yrs
                          </span>
                        </span>
                        <span className="text-gray-500">
                          Minimum required:{" "}
                          <span className="font-medium text-gray-800">
                            {result.job_requirements?.min_experience_years ?? "—"} yrs
                          </span>
                        </span>
                      </div>
                    </Card>

                    {/* Skill gap feedback — original full-width cards, 3 per page */}
                    <Card>
                      <div className="flex items-center justify-between mb-3">
                        <h2 className="font-medium">
                          Skill Gap Feedback{" "}
                          {skillGapItems.length ? `(${skillGapItems.length})` : ""}
                        </h2>
                        <Pager
                          current={skillGapIndex}
                          total={skillGapTotalPages}
                          onPrev={() => setSkillGapIndex((i) => Math.max(0, i - 1))}
                          onNext={() =>
                            setSkillGapIndex((i) => Math.min(skillGapTotalPages - 1, i + 1))
                          }
                        />
                      </div>
                      {skillGapItems.length ? (
                        <div className="flex flex-col gap-4">
                          {skillGapPage.map((f) => (
                            <div
                              key={f.skill}
                              className="border border-red-100 rounded-lg p-4 bg-red-50"
                            >
                              <p className="text-sm font-semibold text-red-800 mb-2">{f.skill}</p>
                              <div className="flex flex-col gap-2 text-sm">
                                <div className="flex gap-2">
                                  <span className="shrink-0 text-gray-400">⚠</span>
                                  <p className="text-gray-700">
                                    <span className="font-medium text-gray-900">Why it matters: </span>
                                    {f.why_it_matters}
                                  </p>
                                </div>
                                <div className="flex gap-2">
                                  <span className="shrink-0 text-brand">→</span>
                                  <p className="text-gray-700">
                                    <span className="font-medium text-gray-900">How to improve: </span>
                                    {f.how_to_improve}
                                  </p>
                                </div>
                              </div>
                            </div>
                          ))}
                        </div>
                      ) : (
                        <p className="text-sm text-gray-400">No skill gap feedback available.</p>
                      )}
                    </Card>

                    {/* Evidence — original full-width cards, 3 per page, no chunk id shown */}
                    <Card>
                      <div className="flex items-center justify-between mb-3">
                        <h2 className="font-medium">
                          Evidence {evidenceItems.length ? `(${evidenceItems.length})` : ""}
                        </h2>
                        <Pager
                          current={evidenceIndex}
                          total={evidenceTotalPages}
                          onPrev={() => setEvidenceIndex((i) => Math.max(0, i - 1))}
                          onNext={() =>
                            setEvidenceIndex((i) => Math.min(evidenceTotalPages - 1, i + 1))
                          }
                        />
                      </div>
                      {evidenceItems.length ? (
                        <div className="flex flex-col gap-3">
                          {evidencePage.map((item, index) => (
                            <div
                              key={`${evidenceIndex}-${index}`}
                              className="border border-gray-200 rounded-lg p-3 bg-gray-50"
                            >
                              <div className="flex items-center justify-between gap-3 mb-2">
                                <p className="text-sm font-medium text-gray-800">
                                  {item.skill || item.requirement || "Retrieved evidence"}
                                </p>
                                {item.confidence && (
                                  <span className="text-xs px-2 py-0.5 rounded-full bg-white border border-gray-200 text-gray-600">
                                    {item.confidence}
                                  </span>
                                )}
                              </div>
                              <p className="text-sm text-gray-700 leading-relaxed">{item.snippet}</p>
                            </div>
                          ))}
                        </div>
                      ) : (
                        <p className="text-sm text-gray-400">
                          No evidence snippets available for this candidate.
                        </p>
                      )}
                    </Card>
                  </>
                )}
              </div>
            </div>
          ) : null}
        </main>
      </div>
    </div>
  );
}