"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import Header from "@/components/layout/Header";
import Sidebar from "@/components/layout/Sidebar";
import Card from "@/components/common/Card";
import Loader from "@/components/common/Loader";
import ScoreBadge from "@/components/results/ScoreBadge";
import { getResumeResult } from "@/services/resumeService";
import { MatchResult } from "@/types/resume";

export default function ResultDetailPage() {
  const params = useParams();
  const jobId = Number(params.jobId);
  const resumeId = Number(params.resumeId);

  const [result, setResult] = useState<MatchResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getResumeResult(jobId, resumeId)
      .then(setResult)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load result"))
      .finally(() => setLoading(false));
  }, [jobId, resumeId]);

  return (
    <div>
      <Header />
      <div className="flex">
        <Sidebar />
        <main className="flex-1 max-w-3xl mx-auto px-6 py-8">
          <Link href={`/jobs/${jobId}`} className="text-sm text-brand hover:underline">
            ← Back to job
          </Link>

          {loading ? (
            <Loader />
          ) : error ? (
            <p className="text-sm text-red-600 mt-4">{error}</p>
          ) : result ? (
            <div className="flex flex-col gap-5 mt-4">

              {/* Header card */}
              <Card>
                <div className="flex items-center justify-between mb-3">
                  <h1 className="text-xl font-semibold">
                    {result.candidate_name || "Unnamed Candidate"}
                  </h1>
                  <ScoreBadge score={result.match_score} recommendation={result.recommendation} />
                </div>
                <p className="text-sm text-gray-700">{result.summary}</p>
                <p className="text-sm text-gray-500 mt-2">
                  Experience fit:{" "}
                  <span className="font-medium text-gray-700">{result.experience_fit || "—"}</span>
                </p>
              </Card>

              {/* Matched skills */}
              <Card>
                <h2 className="font-medium text-green-700 mb-3">
                  ✓ Matched Skills ({result.matched_skills?.length || 0})
                </h2>
                {result.matched_skills?.length ? (
                  <div className="flex flex-wrap gap-2">
                    {result.matched_skills.map((s) => (
                      <span
                        key={s}
                        className="text-xs px-2 py-1 rounded-full bg-green-100 text-green-800 font-medium"
                      >
                        {s}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="text-sm text-gray-400">None</p>
                )}
              </Card>

              {result.evidence?.length ? (
                <Card>
                  <div className="flex items-center justify-between gap-3 mb-3">
                    <h2 className="font-medium text-gray-800">Evidence</h2>
                    {result.retrieval_metadata?.strategy ? (
                      <span className="text-xs text-gray-500">
                        {String(result.retrieval_metadata.strategy)}
                      </span>
                    ) : null}
                  </div>
                  <div className="flex flex-col gap-3">
                    {result.evidence.map((item, index) => (
                      <div
                        key={`${item.resume_chunk_id ?? "chunk"}-${index}`}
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
                        {typeof item.similarity === "number" && (
                          <p className="text-xs text-gray-400 mt-2">
                            Similarity: {item.similarity.toFixed(3)}
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                </Card>
              ) : null}

              {/* Missing skills + feedback */}
              <Card>
                <h2 className="font-medium text-red-700 mb-3">
                  ✗ Missing Skills ({result.missing_skills?.length || 0})
                </h2>

                {result.missing_skills?.length ? (
                  <div className="flex flex-col gap-4">
                    {result.missing_skills.map((skill) => {
                      const feedback = result.skill_gap_feedback?.find(
                        (f) => f.skill.toLowerCase() === skill.toLowerCase()
                      );
                      return (
                        <div
                          key={skill}
                          className="border border-red-100 rounded-lg p-4 bg-red-50"
                        >
                          {/* Skill name */}
                          <p className="text-sm font-semibold text-red-800 mb-2">{skill}</p>

                          {feedback ? (
                            <div className="flex flex-col gap-2 text-sm">
                              {/* Why it matters */}
                              <div className="flex gap-2">
                                <span className="shrink-0 text-gray-400">⚠</span>
                                <p className="text-gray-700">
                                  <span className="font-medium text-gray-900">
                                    Why it matters:{" "}
                                  </span>
                                  {feedback.why_it_matters}
                                </p>
                              </div>
                              {/* How to improve */}
                              <div className="flex gap-2">
                                <span className="shrink-0 text-brand">→</span>
                                <p className="text-gray-700">
                                  <span className="font-medium text-gray-900">
                                    How to improve:{" "}
                                  </span>
                                  {feedback.how_to_improve}
                                </p>
                              </div>
                            </div>
                          ) : (
                            <p className="text-xs text-gray-400">No feedback available</p>
                          )}
                        </div>
                      );
                    })}
                  </div>
                ) : (
                  <p className="text-sm text-gray-400">
                    No missing skills — candidate meets all requirements.
                  </p>
                )}
              </Card>

            </div>
          ) : null}
        </main>
      </div>
    </div>
  );
}
