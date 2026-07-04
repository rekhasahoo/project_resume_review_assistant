import Link from "next/link";
import Table from "@/components/common/Table";
import ScoreBadge from "@/components/results/ScoreBadge";
import { MatchResult } from "@/types/resume";

export default function ResultsTable({
  results,
  jobId,
}: {
  results: MatchResult[];
  jobId: number;
}) {
  return (
    <Table<MatchResult>
      data={results}
      emptyMessage="No candidates screened yet. Upload resumes above to get started."
      columns={[
        {
          header: "Candidate",
          render: (r) => (
            <Link
              href={`/jobs/${jobId}/results/${r.resume_id}`}
              className="font-medium text-brand hover:underline"
            >
              {r.candidate_name || "Unnamed Candidate"}
            </Link>
          ),
        },
        {
          header: "Score",
          render: (r) => <ScoreBadge score={r.match_score} recommendation={r.recommendation} />,
        },
        {
          header: "Experience Fit",
          render: (r) => r.experience_fit || "—",
        },
        {
          header: "Missing Skills",
          render: (r) =>
  r.missing_skills?.length
    ? (
        <div className="flex flex-wrap gap-1">
          {r.missing_skills.map((s) => (
            <span
              key={s}
              className="text-xs px-2 py-0.5 rounded-full bg-gray-100 text-gray-600 border border-gray-200"
            >
              {s}
            </span>
          ))}
        </div>
      )
    : <span className="text-gray-400">None</span>,
        },
      ]}
    />
  );
}
