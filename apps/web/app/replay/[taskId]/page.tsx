"use client";

import { Download, FileText, ShieldCheck, TriangleAlert } from "lucide-react";
import Link from "next/link";
import { use, useEffect, useState } from "react";

import { MetricCard } from "@/components/MetricCard";
import { Timeline } from "@/components/Timeline";
import { API_BASE, apiFetch, customerErrorMessage, type TaskReplay } from "@/lib/api";

export default function ReplayPage({ params }: { params: Promise<{ taskId: string }> }) {
  const { taskId } = use(params);
  const [replay, setReplay] = useState<TaskReplay | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadReplay() {
      try {
        setReplay(await apiFetch<TaskReplay>(`/tasks/${taskId}/replay`));
      } catch (err) {
        setError(customerErrorMessage(err));
      }
    }
    void loadReplay();
  }, [taskId]);

  function download(path: string) {
    window.open(`${API_BASE}${path}`, "_blank", "noopener,noreferrer");
  }

  const toolCalls = replay?.timeline.filter((item) => item.event_type === "tool.proposed") ?? [];
  const policyDecisions =
    replay?.timeline.filter((item) => item.event_type === "policy.evaluated") ?? [];
  const approvals = replay?.timeline.filter((item) => item.event_type.startsWith("approval.")) ?? [];
  const finalOutcome =
    replay?.timeline.findLast((item) => item.event_type.startsWith("task.")) ?? null;

  return (
    <main className="min-h-screen bg-paper text-ink">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-5">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide text-signal">Agent Sentinel</p>
            <h1 className="mt-1 text-3xl font-semibold">Replay Report</h1>
          </div>
          <nav className="flex flex-wrap gap-3 text-sm font-semibold text-slate-700">
            <Link className="hover:text-signal" href="/dashboard">
              Dashboard
            </Link>
            <Link className="hover:text-signal" href="/audit">
              Audit Timeline
            </Link>
            <Link className="hover:text-signal" href="/tasks">
              Task Console
            </Link>
          </nav>
        </div>
      </header>

      <section className="mx-auto max-w-7xl px-6 py-6">
        {error ? <p className="rounded border border-red-200 bg-red-50 p-4 text-sm text-red-800">{error}</p> : null}
        {!replay && !error ? <p className="text-sm text-slate-600">Loading replay...</p> : null}

        {replay ? (
          <div className="space-y-6">
            <section className="rounded border border-slate-200 bg-white p-5">
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <p className="text-sm font-semibold uppercase text-slate-500">Task Summary</p>
                  <h2 className="mt-2 text-xl font-semibold">{replay.task_status}</h2>
                  <p className="mt-3 max-w-3xl text-sm leading-6 text-slate-700">{replay.user_request}</p>
                  <p className="mt-3 font-mono text-xs text-slate-500">task_id: {replay.task_id}</p>
                </div>
                <div className="flex gap-2">
                  <button
                    className="inline-flex items-center gap-2 rounded border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
                    onClick={() => download(`/tasks/${taskId}/replay/export.json`)}
                    type="button"
                  >
                    <Download size={16} />
                    Export JSON
                  </button>
                  <button
                    className="inline-flex items-center gap-2 rounded bg-signal px-3 py-2 text-sm font-semibold text-white"
                    onClick={() => download(`/tasks/${taskId}/replay/export.md`)}
                    type="button"
                  >
                    <FileText size={16} />
                    Export Markdown Report
                  </button>
                </div>
              </div>
            </section>

            <section>
              <div className="mb-3 flex items-center gap-2">
                <ShieldCheck size={18} />
                <h2 className="text-lg font-semibold">Risk Summary</h2>
              </div>
              <div className="grid gap-4 md:grid-cols-4">
                <MetricCard label="Highest risk" value={replay.risk_summary.highest_risk ?? "none"} />
                <MetricCard label="Tool calls" value={replay.risk_summary.tool_call_count} />
                <MetricCard label="Approvals" value={replay.risk_summary.approval_required_count} />
                <MetricCard label="Blocked" value={replay.risk_summary.blocked_count} />
              </div>
            </section>

            {replay.warnings.length ? (
              <section className="rounded border border-amber-200 bg-amber-50 p-4">
                <div className="flex items-center gap-2 text-amber-900">
                  <TriangleAlert size={18} />
                  <h2 className="font-semibold">Warnings</h2>
                </div>
                <ul className="mt-2 space-y-1 text-sm text-amber-900">
                  {replay.warnings.map((warning) => (
                    <li key={warning}>{warning}</li>
                  ))}
                </ul>
              </section>
            ) : null}

            <section>
              <h2 className="mb-3 text-lg font-semibold">Timeline</h2>
              <Timeline items={replay.timeline} />
            </section>

            <section className="grid gap-5 lg:grid-cols-3">
              <article className="rounded border border-slate-200 bg-white p-5">
                <h2 className="text-lg font-semibold">Tool Calls</h2>
                <div className="mt-4 space-y-2 text-sm text-slate-700">
                  {toolCalls.map((item) => (
                    <p key={item.event_id}>{item.tool_name ?? item.summary}</p>
                  ))}
                </div>
              </article>
              <article className="rounded border border-slate-200 bg-white p-5">
                <h2 className="text-lg font-semibold">Policy Decisions</h2>
                <div className="mt-4 space-y-2 text-sm text-slate-700">
                  {policyDecisions.map((item) => (
                    <p key={item.event_id}>
                      {item.tool_name}: {item.policy_decision}
                    </p>
                  ))}
                </div>
              </article>
              <article className="rounded border border-slate-200 bg-white p-5">
                <h2 className="text-lg font-semibold">Approvals</h2>
                <div className="mt-4 space-y-2 text-sm text-slate-700">
                  {approvals.length ? approvals.map((item) => <p key={item.event_id}>{item.title}</p>) : "No approvals."}
                </div>
              </article>
            </section>

            <section className="rounded border border-slate-200 bg-white p-5">
              <p className="text-sm font-semibold uppercase text-slate-500">Final Outcome</p>
              <p className="mt-2 text-lg font-semibold">{finalOutcome?.title ?? replay.task_status}</p>
              <p className="mt-2 text-sm leading-6 text-slate-600">
                Hash chain valid: {replay.hash_chain_valid ? "yes" : "no"}. Replay is reconstructed from
                durable audit records, not hidden model reasoning.
              </p>
            </section>
          </div>
        ) : null}
      </section>
    </main>
  );
}
