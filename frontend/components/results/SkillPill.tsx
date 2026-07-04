interface SkillPillProps {
  label: string;
  tone?: "matched" | "missing";
}

export default function SkillPill({ label, tone = "matched" }: SkillPillProps) {
  const style =
    tone === "matched"
      ? "bg-green-100 text-green-800 border border-green-200"
      : "bg-red-50 text-red-700 border border-red-200";

  return (
    <span className={`text-xs font-medium px-2.5 py-1 rounded-full ${style}`}>{label}</span>
  );
}
