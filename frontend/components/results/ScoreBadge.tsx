import { RECOMMENDATION_COLORS } from "@/utils/constants";

export default function ScoreBadge({
  score,
  recommendation,
}: {
  score: number;
  recommendation: string;
}) {
  const colorClass = RECOMMENDATION_COLORS[recommendation] || "text-gray-700 bg-gray-100";

  return (
    <div className="flex items-center gap-2">
      <span className="font-semibold text-lg">{score}</span>
      <span className={`text-xs font-medium px-2 py-1 rounded ${colorClass}`}>
        {recommendation}
      </span>
    </div>
  );
}
