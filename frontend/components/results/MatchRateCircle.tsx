import { FinalAction } from "@/types/resume";

interface MatchRateCircleProps {
  score: number | null | undefined;
  action: FinalAction | string;
  size?: number;
}

function colorForScoreAndAction(score: number | null | undefined, action: string) {
  if (action === "irrelevant_file_uploaded" || score === null || score === undefined) {
    return { stroke: "#9CA3AF", text: "text-gray-500" }; // gray
  }
  if (action === "accept") {
    return { stroke: "#16A34A", text: "text-green-600" }; // green
  }
  // reject
  if (score >= 40) {
    return { stroke: "#F59E0B", text: "text-amber-600" }; // amber
  }
  return { stroke: "#DC2626", text: "text-red-600" }; // red
}

export default function MatchRateCircle({ score, action, size = 160 }: MatchRateCircleProps) {
  const isAvailable = typeof score === "number" && action !== "irrelevant_file_uploaded";
  const pct = isAvailable ? Math.max(0, Math.min(100, score as number)) : 0;
  const { stroke, text } = colorForScoreAndAction(score, action);

  const radius = 60;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (pct / 100) * circumference;

  return (
    <div className="flex flex-col items-center">
      <div style={{ width: size, height: size }} className="relative">
        <svg viewBox="0 0 140 140" className="w-full h-full -rotate-90">
          <circle
            cx="70"
            cy="70"
            r={radius}
            fill="none"
            stroke="#E5E7EB"
            strokeWidth="12"
          />
          {isAvailable && (
            <circle
              cx="70"
              cy="70"
              r={radius}
              fill="none"
              stroke={stroke}
              strokeWidth="12"
              strokeLinecap="round"
              strokeDasharray={circumference}
              strokeDashoffset={offset}
              style={{ transition: "stroke-dashoffset 0.6s ease" }}
            />
          )}
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className={`text-3xl font-bold ${text}`}>
            {isAvailable ? `${Math.round(pct)}%` : "N/A"}
          </span>
          <span className="text-xs text-gray-400 mt-1">Match Rate</span>
        </div>
      </div>
    </div>
  );
}
