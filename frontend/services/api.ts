import { API_BASE_URL } from "@/utils/constants";
import { getToken, clearToken } from "@/utils/storage";

interface RequestOptions extends RequestInit {
  skipAuth?: boolean;
}

export async function apiFetch<T>(
  path: string,
  options: RequestOptions = {}
): Promise<T> {
  const { skipAuth, headers, ...rest } = options;

  const finalHeaders: HeadersInit = { ...headers };

  if (!skipAuth) {
    const token = getToken();
    if (token) {
      (finalHeaders as Record<string, string>)["Authorization"] = `Bearer ${token}`;
    }
  }

  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...rest,
    headers: finalHeaders,
  });

  if (res.status === 401) {
    clearToken();
    if (typeof window !== "undefined") {
      window.location.href = "/login";
    }
    throw new Error("Session expired. Please log in again.");
  }

  if (!res.ok) {
    let detail = "Something went wrong";
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {
      // ignore parse failure
    }
    throw new Error(detail);
  }

  if (res.status === 204) {
    return undefined as T;
  }

  return res.json() as Promise<T>;
}

export async function apiFetchJson<T>(
  path: string,
  body: unknown,
  method: "POST" | "PUT" | "PATCH" = "POST",
  skipAuth = false
): Promise<T> {
  return apiFetch<T>(path, {
    method,
    skipAuth,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}
