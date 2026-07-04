"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import Header from "@/components/layout/Header";
import Sidebar from "@/components/layout/Sidebar";
import Card from "@/components/common/Card";
import Loader from "@/components/common/Loader";
import Button from "@/components/common/Button";
import { getDashboardSummary } from "@/services/jobService";
import { DashboardSummary } from "@/types/result";

export default function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getDashboardSummary()
      .then(setSummary)
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <Header />
      <div className="flex">
        <Sidebar />
        <main className="flex-1 max-w-6xl mx-auto px-6 py-8">
          <div className="flex items-center justify-between mb-6">
            <h1 className="text-2xl font-semibold">Dashboard</h1>
            <Link href="/jobs/create">
              <Button>+ New Job</Button>
            </Link>
          </div>

          {loading ? (
            <Loader />
          ) : (
            <>
              <div className="grid grid-cols-2 gap-4 mb-8">
                <Card>
                  <p className="text-sm text-gray-500">Total Jobs</p>
                  <p className="text-3xl font-semibold mt-1">{summary?.total_jobs ?? 0}</p>
                </Card>
                <Card>
                  <p className="text-sm text-gray-500">Total Candidates Screened</p>
                  <p className="text-3xl font-semibold mt-1">{summary?.total_candidates ?? 0}</p>
                </Card>
              </div>

              <h2 className="text-lg font-semibold mb-3">Recent Jobs</h2>
              <div className="flex flex-col gap-3">
                {summary?.jobs.length === 0 && (
                  <p className="text-sm text-gray-500">No jobs yet. Create your first one.</p>
                )}
                {summary?.jobs.map((job) => (
                  <Link key={job.id} href={`/jobs/${job.id}`}>
                    <Card className="hover:border-brand transition cursor-pointer flex items-center justify-between">
                      <div>
                        <p className="font-medium">{job.title}</p>
                        <p className="text-xs text-gray-500">
                          {job.candidate_count} candidate{job.candidate_count !== 1 ? "s" : ""} screened
                        </p>
                      </div>
                      <span className="text-xs px-2 py-1 rounded bg-gray-100 text-gray-600 capitalize">
                        {job.status}
                      </span>
                    </Card>
                  </Link>
                ))}
              </div>
            </>
          )}
        </main>
      </div>
    </div>
  );
}
