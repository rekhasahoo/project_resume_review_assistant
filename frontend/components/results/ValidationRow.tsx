interface ValidationRowProps {
  label: string;
  present: boolean;
  presentText: string;
  missingText: string;
}

export default function ValidationRow({ label, present, presentText, missingText }: ValidationRowProps) {
  return (
    <div className="flex items-start gap-3 py-2">
      <span
        className={`mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-xs font-bold ${
          present ? "bg-green-100 text-green-600" : "bg-red-100 text-red-600"
        }`}
      >
        {present ? "✓" : "✕"}
      </span>
      <div>
        <p className="text-sm font-medium text-slate-800">{label}</p>
        <p className="text-xs text-gray-500">{present ? presentText : missingText}</p>
      </div>
    </div>
  );
}
