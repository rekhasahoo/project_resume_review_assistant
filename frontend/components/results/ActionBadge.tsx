import { FinalAction } from "@/types/resume";

interface ActionBadgeProps {
  action?: FinalAction | string | null;
  recommendation?: string | null;
}

const STYLES: Record<string, string> = {
  accept: "bg-green-100 text-green-800 border border-green-200",
  reject: "bg-red-100 text-red-700 border border-red-200",
  irrelevant_file_uploaded: "bg-amber-100 text-amber-800 border border-amber-200",
};

const LABELS: Record<string, string> = {
  accept: "Accepted",
  reject: "Rejected",
  irrelevant_file_uploaded: "Irrelevant File",
};

export default function ActionBadge({ action, recommendation }: ActionBadgeProps) {
  const key = action && STYLES[action] ? action : recommendation === "Shortlist" ? "accept" : "reject";
  const style = STYLES[key] || "bg-gray-100 text-gray-700 border border-gray-200";
  const label = LABELS[key] || key;

  return (
    <span className={`inline-flex items-center text-xs font-semibold px-2.5 py-1 rounded-full ${style}`}>
      {label}
    </span>
  );
}
