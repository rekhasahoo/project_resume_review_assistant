export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api";

export const RECOMMENDATION_COLORS: Record<string, string> = {
  Shortlist: "text-green-700 bg-green-100",
  Reject: "text-red-700 bg-red-100",
};
