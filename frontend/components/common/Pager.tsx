interface PagerProps {
  current: number; // 0-indexed
  total: number;
  onPrev: () => void;
  onNext: () => void;
}

export default function Pager({ current, total, onPrev, onNext }: PagerProps) {
  if (total <= 1) return null;

  return (
    <div className="flex items-center gap-3">
      <button
        type="button"
        onClick={onPrev}
        disabled={current === 0}
        aria-label="Previous"
        className="flex h-7 w-7 items-center justify-center rounded-full border border-gray-300 text-gray-600 transition hover:bg-gray-100 disabled:cursor-not-allowed disabled:opacity-30 disabled:hover:bg-transparent"
      >
        ‹
      </button>
      <span className="text-xs text-gray-500 tabular-nums">
        {current + 1} of {total}
      </span>
      <button
        type="button"
        onClick={onNext}
        disabled={current === total - 1}
        aria-label="Next"
        className="flex h-7 w-7 items-center justify-center rounded-full border border-gray-300 text-gray-600 transition hover:bg-gray-100 disabled:cursor-not-allowed disabled:opacity-30 disabled:hover:bg-transparent"
      >
        ›
      </button>
    </div>
  );
}
