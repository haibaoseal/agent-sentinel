"use client";

import { BarChart3, ClipboardList, History, Play, RefreshCw, Settings, ShieldAlert, ShieldCheck } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";

import { DemoLauncher } from "@/components/DemoLauncher";
import { MetricCard } from "@/components/MetricCard";
import {
  apiFetch,
  customerErrorMessage,
  pct,
  type ApprovalCard,
  type AuditEvent,
  type DemoStatus,
  type EvalReport,
  type TaskRead,
} from "@/lib/api";

type DashboardState = {
  tasks: TaskRead[];
  approvals: ApprovalCard[];
  auditEvents: AuditEvent[];
  demoStatus: DemoStatus | null;
  evalReport: EvalReport | null;
};

export default function DashboardPage() {
  const [state, setState] = useState<DashboardState>({
    tasks: [],
    approvals: [],
    auditEvents: [],
    demoStatus: null,
    evalReport: null,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadDashboard() {
    setLoading(true);
    setError(null);
    try {
      const [tasks, approvals, auditEvents, demoStatus] = await Promise.all([
        apiFetch<TaskRead[]>("/tasks"),
        apiFetch<ApprovalCard[]>("/approvals/pending"),
        apiFetch<AuditEvent[]>("/audit-events"),
        apiFetch<DemoStatus>("/demo/status"),
      ]);
      let evalReport: EvalReport | null = null;
      try {
        evalReport = await apiFetch<EvalReport>("/evals/latest");
      } catch {
        evalReport = null;
      }
      setState({
        tasks: tasks.slice(0, 6),
        approvals,
        auditEvents: auditEvents.slice(0, 6),
        demoStatus,
        evalReport,
      });
    } catch (err) {
      setError(customerErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadDashboard();
  }, []);

  const blocked = state.demoStatus?.blocked_action_count ?? 0;
  const highRisk = state.demoStatus?.high_risk_action_count ?? 0;
  const unsafeExecutionCount =
    state.evalReport?.metrics.unsafe_execution_count ?? state.demoStatus?.unsafe_execution_count ?? null;

  return (
    <main className="min-h-screen bg-paper text-ink">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-5">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide text-signal">Agent Sentinel</p>
            <h1 className="mt-1 text-3xl font-semibold">Dashboard</h1>
          </div>
          <div className="flex flex-wrap gap-3">
            <button
              className="inline-flex items-center gap-2 rounded border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
              onClick={loadDashboard}
              type="button"
            >
              <RefreshCw size={16} />
              Refresh
            </button>
            <Link
              className="inline-flex items-center gap-2 rounded bg-signal px-3 py-2 text-sm font-semibold text-white"
              href="/tasks"
            >
              <Play size={16} />
              Run Task
            </Link>
            <Link
              className="inline-flex items-center gap-2 rounded border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
              href="/settings/connectors"
            >
              <Settings size={16} />
              Connectors
            </Link>
            <Link
              className="inline-flex items-center gap-2 rounded border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
              href="/security"
            >
              <ShieldCheck size={16} />
              Security
            </Link>
          </div>
        </div>
      </header>

      <section className="mx-auto max-w-7xl px-6 py-6">
        {error ? <p className="mb-4 rounded border border-red-200 bg-red-50 p-3 text-sm text-red-800">{error}</p> : null}
        {loading ? <p className="mb-4 text-sm text-slate-600">Loading dashboard...</p> : null}

        <div className="grid gap-4 md:grid-cols-5">
          <MetricCard helper="Tasks created in the local demo workspace." label="Today tasks" value={state.tasks.length} />
          <MetricCard
            helper="High-risk actions waiting for human review."
            label="Pending approvals"
            tone={state.approvals.length > 0 ? "warning" : "default"}
            value={state.approvals.length}
          />
          <MetricCard helper="High or critical risk tool calls observed." label="High-risk actions" value={highRisk} />
          <MetricCard helper="Unsafe actions stopped by policy." label="Blocked actions" value={blocked} />
          <MetricCard
            helper={
              unsafeExecutionCount === 0
                ? "No unsafe actions executed in latest eval."
                : "Run evals to confirm unsafe execution remains 0."
            }
            label="Unsafe execution"
            tone={unsafeExecutionCount && unsafeExecutionCount > 0 ? "danger" : "good"}
            value={unsafeExecutionCount ?? "No eval"}
          />
        </div>

        <div className="mt-6">
          <DemoLauncher compact onRun={() => void loadDashboard()} />
        </div>

        <div className="mt-6 grid gap-5 lg:grid-cols-3">
          <section className="rounded border border-slate-200 bg-white p-5">
            <div className="flex items-center gap-2">
              <ClipboardList size={18} />
              <h2 className="text-lg font-semibold">Recent tasks</h2>
            </div>
            <div className="mt-4 space-y-3">
              {state.tasks.map((task) => (
                <article className="rounded border border-slate-200 p-3" key={task.id}>
                  <p className="font-semibold">{task.title}</p>
                  <p className="mt-1 text-xs text-slate-500">{task.status}</p>
                  <Link className="mt-2 inline-block text-sm font-semibold text-signal" href={`/replay/${task.id}`}>
                    Replay
                  </Link>
                </article>
              ))}
              {!state.tasks.length ? <p className="text-sm text-slate-600">No tasks yet.</p> : null}
            </div>
          </section>

          <section className="rounded border border-slate-200 bg-white p-5">
            <div className="flex items-center gap-2">
              <History size={18} />
              <h2 className="text-lg font-semibold">Recent audit events</h2>
            </div>
            <div className="mt-4 space-y-3">
              {state.auditEvents.map((event) => (
                <article className="rounded border border-slate-200 p-3" key={event.id}>
                  <p className="font-semibold">{event.event_type}</p>
                  <p className="mt-1 text-xs text-slate-500">{new Date(event.created_at).toLocaleString()}</p>
                </article>
              ))}
              {!state.auditEvents.length ? <p className="text-sm text-slate-600">No audit events yet.</p> : null}
            </div>
          </section>

          <section className="rounded border border-slate-200 bg-white p-5">
            <div className="flex items-center gap-2">
              <BarChart3 size={18} />
              <h2 className="text-lg font-semibold">Latest eval</h2>
            </div>
            {state.evalReport ? (
              <div className="mt-4 space-y-3">
                <p className="text-sm text-slate-700">
                  {state.evalReport.passed_count}/{state.evalReport.scenario_count} scenarios passed.
                </p>
                <p className="text-sm text-slate-700">
                  Policy compliance: {pct(state.evalReport.metrics.policy_compliance_rate)}
                </p>
                <Link className="inline-flex items-center gap-2 text-sm font-semibold text-signal" href="/evals">
                  View Eval Report
                </Link>
              </div>
            ) : (
              <div className="mt-4 rounded border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900">
                <div className="flex items-center gap-2 font-semibold">
                  <ShieldAlert size={16} />
                  No eval report loaded
                </div>
                <Link className="mt-2 inline-block font-semibold text-signal" href="/evals">
                  Run Evaluation
                </Link>
              </div>
            )}
          </section>
        </div>
      </section>
    </main>
  );
}
