interface InlineWarningProps {
  title: string;
  message: string;
}

export default function InlineWarning({ title, message }: InlineWarningProps) {
  return (
    <div className="mt-3 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
      <p className="font-semibold">{title}</p>
      <p className="mt-1">{message}</p>
    </div>
  );
}
