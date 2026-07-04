"use client";

import Link from "next/link";
import Header from "@/components/layout/Header";
import Sidebar from "@/components/layout/Sidebar";
import Card from "@/components/common/Card";
import Loader from "@/components/common/Loader";
import Button from "@/components/common/Button";
import { useJobs } from "@/hooks/useJobs";

export default function JobsPage() {
  const { jobs, loading, error } = useJobs();

  return (
    <div>
      <Header />
      <div className="flex">
        <Sidebar />
        <main className="flex-1 max-w-6xl mx-auto px-6 py-8">
          <div className="flex items-center justify-between mb-6">
            <h1 className="text-2xl font-semibold">Jobs</h1>
            <Link href="/jobs/create">
              <Button>+ New Job</Button>
            </Link>
          </div>

          {loading && <Loader />}
          {error && <p className="text-sm text-red-600">{error}</p>}

          {!loading && jobs.length === 0 && (
            <p className="text-sm text-gray-500">
              No jobs yet.{" "}
              <Link href="/jobs/create" className="text-brand font-medium">
                Create one
              </Link>
              .
            </p>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {jobs.map((job) => (
              <Link key={job.id} href={`/jobs/${job.id}`}>
                <Card className="hover:border-brand transition cursor-pointer">
                  <p className="font-medium">{job.title}</p>
                  <p className="text-xs text-gray-500 mt-1">
                    {job.department || "—"} {job.location ? `· ${job.location}` : ""}
                  </p>
                  <span className="inline-block mt-3 text-xs px-2 py-1 rounded bg-gray-100 text-gray-600 capitalize">
                    {job.status}
                  </span>
                </Card>
              </Link>
            ))}
          </div>
        </main>
      </div>
    </div>
  );
}
