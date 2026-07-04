"use client";

import { useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import * as authService from "@/services/authService";
import { saveToken, clearToken } from "@/utils/storage";
import { LoginPayload, RegisterPayload } from "@/types/auth";

export function useAuth() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const doLogin = useCallback(
    async (payload: LoginPayload) => {
      setLoading(true);
      setError(null);
      try {
        const res = await authService.login(payload);
        saveToken(res.access_token);
        router.push("/dashboard");
      } catch (err) {
        setError(err instanceof Error ? err.message : "Login failed");
      } finally {
        setLoading(false);
      }
    },
    [router]
  );

  const doRegister = useCallback(
    async (payload: RegisterPayload) => {
      setLoading(true);
      setError(null);
      try {
        await authService.register(payload);
        router.push("/login");
      } catch (err) {
        setError(err instanceof Error ? err.message : "Registration failed");
      } finally {
        setLoading(false);
      }
    },
    [router]
  );

  const doLogout = useCallback(() => {
    clearToken();
    router.push("/login");
  }, [router]);

  return { login: doLogin, register: doRegister, logout: doLogout, loading, error };
}
