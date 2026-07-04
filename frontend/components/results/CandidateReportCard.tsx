import Link from "next/link";
import ScoreBadge from "@/components/results/ScoreBadge";
import ActionBadge from "@/components/results/ActionBadge";
import { MatchResult } from "@/types/resume";

interface CandidateReportCardProps {
  result: MatchResult;
  jobId: number;
}

export default function CandidateReportCard({ result, jobId }: CandidateReportCardProps) {
  const missingCount = result.missing_skills?.length || 0;

  return (
    <Link
      href={`/jobs/${jobId}/results/${result.resume_id}`}
      className="group block cursor-pointer rounded-lg border border-gray-200 bg-white p-4 shadow-sm transition hover:border-brand hover:shadow-md"
    >
      <div className="flex items-start justify-between gap-3 mb-3">
        <h3 className="font-medium text-slate-800 group-hover:text-brand transition">
          {result.candidate_name || "Unnamed Candidate"}
        </h3>
        <ActionBadge action={result.action} recommendation={result.recommendation} />
      </div>

      <div className="flex items-center justify-between">
        <ScoreBadge score={result.match_score} recommendation={result.recommendation} />
        <span className="text-xs text-gray-500">
          {missingCount} missing skill{missingCount !== 1 ? "s" : ""}
        </span>
      </div>
    </Link>
  );
}
