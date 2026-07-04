"use client";

import { useState, FormEvent } from "react";
import { useRouter } from "next/navigation";
import Header from "@/components/layout/Header";
import Sidebar from "@/components/layout/Sidebar";
import Card from "@/components/common/Card";
import Input from "@/components/common/Input";
import Button from "@/components/common/Button";
import InlineWarning from "@/components/common/InlineWarning";
import { createJob } from "@/services/jobService";
import { GuardrailResult } from "@/types/resume";

export default function CreateJobPage() {
  const router = useRouter();
  const [title, setTitle] = useState("");
  const [department, setDepartment] = useState("");
  const [location, setLocation] = useState("");
  const [jdMode, setJdMode] = useState<"text" | "file">("text");
  const [jdText, setJdText] = useState("");
  const [jdFile, setJdFile] = useState<File | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [jdWarning, setJdWarning] = useState<GuardrailResult | null>(null);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);

    if (jdMode === "text" && !jdText.trim()) {
      setError("Please paste the job description text");
      return;
    }
    if (jdMode === "file" && !jdFile) {
      setError("Please select a JD PDF file");
      return;
    }

    setSubmitting(true);
    try {
      const result = await createJob({
        title,
        department: department || undefined,
        location: location || undefined,
        jd_text: jdMode === "text" ? jdText : undefined,
        jd_file: jdMode === "file" ? jdFile ?? undefined : undefined,
      });

      if (result.action === "irrelevant_file_uploaded" || result.jd_guardrail?.warning_required) {
        setJdWarning(
          result.jd_guardrail || {
            file_type_decision: "irrelevant_file_uploaded",
            confidence: "medium",
            reason: "The provided content does not appear to be a valid job description.",
            warning_required: true,
            warning_type: "error",
            warning_title: "Invalid Job Description",
            warning_message:
              "The uploaded content does not appear to be a valid job description. Please upload or enter a proper job description and try again.",
          }
        );
        return;
      }

      if (result.id) {
        router.push(`/jobs/${result.id}`);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create job");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <Header />
      <div className="flex">
        <Sidebar />
        <main className="flex-1 max-w-3xl mx-auto px-6 py-8">
          <h1 className="text-2xl font-semibold mb-6">Create a new job</h1>

          <Card>
            <form onSubmit={handleSubmit} className="flex flex-col gap-4">
              <Input
                id="title"
                label="Job title"
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Senior Backend Engineer"
              />
              <div className="grid grid-cols-2 gap-4">
                <Input
                  id="department"
                  label="Department (optional)"
                  value={department}
                  onChange={(e) => setDepartment(e.target.value)}
                  placeholder="Engineering"
                />
                <Input
                  id="location"
                  label="Location (optional)"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  placeholder="Remote"
                />
              </div>

              <div>
                <p className="text-sm font-medium text-gray-700 mb-2">Job Description</p>
                <div className="flex gap-2 mb-3">
                  <button
                    type="button"
                    onClick={() => {
                      setJdMode("text");
                      setJdWarning(null);
                    }}
                    className={`text-sm px-3 py-1.5 rounded-md border ${
                      jdMode === "text"
                        ? "bg-brand text-white border-brand"
                        : "bg-white text-gray-600 border-gray-300"
                    }`}
                  >
                    Paste text
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setJdMode("file");
                      setJdWarning(null);
                    }}
                    className={`text-sm px-3 py-1.5 rounded-md border ${
                      jdMode === "file"
                        ? "bg-brand text-white border-brand"
                        : "bg-white text-gray-600 border-gray-300"
                    }`}
                  >
                    Upload PDF
                  </button>
                </div>

                {jdMode === "text" ? (
                  <textarea
                    className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm h-48 focus:outline-none focus:ring-2 focus:ring-brand"
                    value={jdText}
                    onChange={(e) => {
                      setJdText(e.target.value);
                      setJdWarning(null);
                    }}
                    placeholder="Paste the full job description here..."
                  />
                ) : (
                  <input
                    type="file"
                    accept=".pdf"
                    onChange={(e) => {
                      setJdFile(e.target.files?.[0] ?? null);
                      setJdWarning(null);
                    }}
                    className="text-sm"
                  />
                )}
              </div>

              {error && <p className="text-sm text-red-600">{error}</p>}

              <Button type="submit" disabled={submitting} className="w-fit">
                {submitting ? "Creating job & analyzing JD..." : "Create job"}
              </Button>

              {jdWarning && (
                <InlineWarning title={jdWarning.warning_title} message={jdWarning.warning_message} />
              )}
            </form>
          </Card>
        </main>
      </div>
    </div>
  );
}
