"use client";

import { useState, ChangeEvent, useRef } from "react";
import Button from "@/components/common/Button";

interface ResumeUploaderProps {
  onUpload: (files: File[]) => void;
  uploading: boolean;
}

export default function ResumeUploader({ onUpload, uploading }: ResumeUploaderProps) {
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleChange = (e: ChangeEvent<HTMLInputElement>) => {
    const incoming = Array.from(e.target.files ?? []);
    // Merge with existing selection so user can add files in batches
    setSelectedFiles((prev) => {
      const existingNames = new Set(prev.map((f) => f.name));
      const newOnes = incoming.filter((f) => !existingNames.has(f.name));
      return [...prev, ...newOnes];
    });
  };

  const removeFile = (index: number) => {
    setSelectedFiles((prev) => prev.filter((_, i) => i !== index));
    // Reset input so same file can be re-added after removal
    if (inputRef.current) inputRef.current.value = "";
  };

  const handleSubmit = () => {
    if (selectedFiles.length === 0) return;
    onUpload(selectedFiles);
    setSelectedFiles([]);
    if (inputRef.current) inputRef.current.value = "";
  };

  return (
    <div className="flex flex-col gap-3">
      {/* Drop zone / file picker */}
      <label className="flex flex-col items-center justify-center w-full h-28 border-2 border-dashed border-gray-300 rounded-lg cursor-pointer hover:border-brand hover:bg-indigo-50 transition">
        <p className="text-sm text-gray-500">
          Click to select <span className="font-medium text-brand">one or many PDF resumes</span>
        </p>
        <p className="text-xs text-gray-400 mt-1">Hold Ctrl / Cmd to select multiple files</p>
        <input
          ref={inputRef}
          type="file"
          accept=".pdf"
          multiple
          onChange={handleChange}
          className="hidden"
          disabled={uploading}
        />
      </label>

      {/* Selected file list with remove buttons */}
      {selectedFiles.length > 0 && (
        <div className="flex flex-col gap-1">
          <p className="text-xs font-medium text-gray-500 uppercase tracking-wide">
            {selectedFiles.length} file{selectedFiles.length !== 1 ? "s" : ""} queued
          </p>
          <ul className="flex flex-col gap-1 max-h-40 overflow-y-auto">
            {selectedFiles.map((file, idx) => (
              <li
                key={idx}
                className="flex items-center justify-between bg-gray-50 border border-gray-200 rounded px-3 py-1.5 text-sm"
              >
                <span className="flex items-center gap-2 truncate">
                  <span className="text-red-500 text-xs font-bold">PDF</span>
                  <span className="truncate max-w-xs">{file.name}</span>
                  <span className="text-gray-400 text-xs shrink-0">
                    ({(file.size / 1024).toFixed(0)} KB)
                  </span>
                </span>
                <button
                  onClick={() => removeFile(idx)}
                  disabled={uploading}
                  className="ml-2 text-gray-400 hover:text-red-500 transition text-xs shrink-0"
                >
                  ✕
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Upload button */}
      <Button
        onClick={handleSubmit}
        disabled={selectedFiles.length === 0 || uploading}
        className="w-fit"
      >
        {uploading
          ? `Analyzing ${selectedFiles.length > 0 ? selectedFiles.length + " resume" + (selectedFiles.length > 1 ? "s" : "") : ""}...`
          : `Upload & Analyze${selectedFiles.length > 0 ? ` (${selectedFiles.length})` : ""}`}
      </Button>
    </div>
  );
}
