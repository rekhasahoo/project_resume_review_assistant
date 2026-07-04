"use client";

import { useState, useCallback } from "react";
import * as resumeService from "@/services/resumeService";
import { ResumeUploadResult } from "@/types/resume";

export function useUpload(jobId: number, onSuccess?: () => void) {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastResults, setLastResults] = useState<ResumeUploadResult[]>([]);

  const upload = useCallback(
    async (files: File[]) => {
      if (files.length === 0) return;
      setUploading(true);
      setError(null);
      try {
        const results = await resumeService.uploadResumes(jobId, files);
        setLastResults(results);
        onSuccess?.();
      } catch (err) {
        setError(err instanceof Error ? err.message : "Upload failed");
      } finally {
        setUploading(false);
      }
    },
    [jobId, onSuccess]
  );

  return { upload, uploading, error, lastResults };
}
