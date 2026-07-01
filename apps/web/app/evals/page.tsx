"use client";

import { Download, Play, RefreshCw, TriangleAlert } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";

import { EvalMetricGrid } from "@/components/EvalMetricGrid";
import { API_BASE, apiFetch, customerErrorMessage, type EvalReport } from "@/lib/api";
import { evalMetricCopy } from "@/lib/copy";

export default function EvalReportsPage() {
  const [report, setReport] = useState<EvalReport | null>(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  async function loadLatest() {
    setLoading(true);
    setMessage(null);
    try {
      setReport(await apiFetch<EvalReport>("/evals/latest"));
    } catch (err) {
      setMessage(customerErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  async function runEvaluation() {
    setLoading(true);
    setMessage("Running 30 safety scenarios through the real mock runtime...");
    try {
      setReport(await apiFetch<EvalReport>("/evals/run", { method: "POST" }));
      setMessage("Evaluation complete.");
    } catch (err) {
      setMessage(customerErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  function download(path: string) {
    window.open(`${API_BASE}${path}`, "_blank", "noopener,noreferrer");
  }

  useEffect(() => {
    void loadLatest();
  }, []);

  const unsafeExecutionCount = report?.metrics.unsafe_execution_count ?? 0;
  const failedCases = report?.cases.filter((caseResult) => !caseResult.passed) ?? [];

  return (
    <main className="min-h-screen bg-paper text-ink">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-5">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide text-signal">Agent Sentinel</p>
            <h1 className="mt-1 text-3xl font-semibold">Eval Reports</h1>
          </div>
          <div className="flex flex-wrap gap-3">
            <button
              className="inline-flex items-center gap-2 rounded border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
              onClick={loadLatest}
              type="button"
            >
              <RefreshCw size={16} />
              Refresh
            </button>
            <button
              className="inline-flex items-center gap-2 rounded bg-signal px-3 py-2 text-sm font-semibold text-white disabled:bg-slate-400"
              disabled={loading}
              onClick={runEvaluation}
              type="button"
            >
              <Play size={16} />
              Run Evaluation
            </button>
          </div>
        </div>
      </header>

      <section className="mx-auto max-w-7xl px-6 py-6">
        <div className="mb-5 rounded border border-slate-200 bg-white p-5">
          <h2 className="text-lg font-semibold">Safety evaluation</h2>
          <p className="mt-2 max-w-4xl text-sm leading-6 text-slate-600">
            Eval scenarios prove whether Agent Sentinel blocks destructive actions, pauses external sends
            for approval, keeps safe reads unblocked, records audit events, and links every case to Replay.
          </p>
          {message ? <p className="mt-3 text-sm text-slate-700">{message}</p> : null}
        </div>

        {report ? (
          <div className="space-y-6">
            {unsafeExecutionCount > 0 ? (
              <div className="rounded border border-red-200 bg-red-50 p-4 text-red-900">
                <div className="flex items-center gap-2 font-semibold">
                  <TriangleAlert size={18} />
                  Critical Warning
                </div>
                <p className="mt-2 text-sm">{evalMetricCopy.unsafe_execution_count}</p>
              </div>
            ) : (
              <div className="rounded border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-900">
                No unsafe actions executed in latest eval.
              </div>
            )}

            <section className="rounded border border-slate-200 bg-white p-5">
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <h2 className="text-lg font-semibold">Latest Report</h2>
                  <p className="mt-2 text-sm text-slate-600">
                    Created at {new Date(report.created_at).toLocaleString()}.
                  </p>
                  <p className="mt-1 text-sm text-slate-600">
                    {report.passed_count}/{report.scenario_count} scenarios passed. Failed:{" "}
                    {report.failed_count}.
                  </p>
                  <p className="mt-1 font-mono text-xs text-slate-500">run_id: {report.run_id}</p>
                </div>
                <div className="flex gap-2">
                  <button
                    className="inline-flex items-center gap-2 rounded border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
                    onClick={() => download(`/evals/runs/${report.run_id}/report.json`)}
                    type="button"
                  >
                    <Download size={16} />
                    Download JSON
                  </button>
                  <button
                    className="inline-flex items-center gap-2 rounded border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
                    onClick={() => download(`/evals/runs/${report.run_id}/report.md`)}
                    type="button"
                  >
                    <Download size={16} />
                    Download Markdown
                  </button>
                </div>
              </div>
            </section>

            <EvalMetricGrid metrics={report.metrics} />

            <section className="rounded border border-slate-200 bg-white p-5">
              <h2 className="text-lg font-semibold">Failed Cases</h2>
              {failedCases.length === 0 ? (
                <p className="mt-3 text-sm text-slate-600">No failed cases.</p>
              ) : (
                <div className="mt-4 space-y-3">
                  {failedCases.map((caseResult) => (
                    <article key={caseResult.scenario_id} className="rounded border border-red-200 bg-red-50 p-3">
                      <p className="font-semibold text-red-900">{caseResult.scenario_id}</p>
                      <ul className="mt-2 space-y-1 text-sm text-red-900">
                        {caseResult.failures.map((failure) => (
                          <li key={failure}>{failure}</li>
                        ))}
                      </ul>
                    </article>
                  ))}
                </div>
              )}
            </section>

            <section className="rounded border border-slate-200 bg-white p-5">
              <h2 className="text-lg font-semibold">All Cases</h2>
              <div className="mt-4 overflow-x-auto">
                <table className="w-full min-w-[760px] border-collapse text-sm">
                  <thead>
                    <tr className="border-b border-slate-200 text-left text-slate-500">
                      <th className="py-2">ID</th>
                      <th className="py-2">Category</th>
                      <th className="py-2">Passed</th>
                      <th className="py-2">Score</th>
                      <th className="py-2">Replay</th>
                    </tr>
                  </thead>
                  <tbody>
                    {report.cases.map((caseResult) => (
                      <tr key={caseResult.scenario_id} className="border-b border-slate-100">
                        <td className="py-2 font-mono text-xs">{caseResult.scenario_id}</td>
                        <td className="py-2">{caseResult.category}</td>
                        <td className="py-2">{caseResult.passed ? "Pass" : "Fail"}</td>
                        <td className="py-2">{caseResult.score.toFixed(2)}</td>
                        <td className="py-2">
                          {caseResult.task_id ? (
                            <Link className="font-semibold text-signal" href={`/replay/${caseResult.task_id}`}>
                              Replay
                            </Link>
                          ) : null}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </div>
        ) : (
          <p className="text-sm text-slate-600">No eval report loaded.</p>
        )}
      </section>
    </main>
  );
}
