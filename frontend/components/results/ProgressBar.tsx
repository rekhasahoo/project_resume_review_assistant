interface ProgressBarProps {
  label: string;
  percent: number; // 0-100
  tone?: "good" | "warning" | "bad" | "neutral";
  suffix?: string;
}

const TONE_COLORS: Record<string, string> = {
  good: "bg-green-500",
  warning: "bg-amber-500",
  bad: "bg-red-500",
  neutral: "bg-blue-500",
};

export default function ProgressBar({ label, percent, tone = "neutral", suffix }: ProgressBarProps) {
  const clamped = Math.max(0, Math.min(100, percent));
  return (
    <div className="mb-3 last:mb-0">
      <div className="flex items-center justify-between mb-1">
        <span className="text-xs font-medium text-gray-600">{label}</span>
        {suffix && <span className="text-xs text-gray-400">{suffix}</span>}
      </div>
      <div className="h-2 w-full rounded-full bg-gray-100 overflow-hidden">
        <div
          className={`h-full rounded-full ${TONE_COLORS[tone]}`}
          style={{ width: `${clamped}%` }}
        />
      </div>
    </div>
  );
}
