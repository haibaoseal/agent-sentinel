"use client";

import { Play, RefreshCw, RotateCcw } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

import { apiFetch, customerErrorMessage, type DemoRunResponse } from "@/lib/api";
import { demoScenarios } from "@/lib/copy";

type DemoLauncherProps = {
  compact?: boolean;
  onRun?: (result: DemoRunResponse) => void;
};

export function DemoLauncher({ compact = false, onRun }: DemoLauncherProps) {
  const [runningId, setRunningId] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [lastRun, setLastRun] = useState<DemoRunResponse | null>(null);

  async function runScenario(endpoint: string, scenarioId: string) {
    setRunningId(scenarioId);
    setMessage(null);
    try {
      const result = await apiFetch<DemoRunResponse>(endpoint, { method: "POST" });
      setLastRun(result);
      onRun?.(result);
      setMessage("Demo task created through the real ToolFirewall flow.");
    } catch (error) {
      setMessage(customerErrorMessage(error));
    } finally {
      setRunningId(null);
    }
  }

  async function seedDemo() {
    setMessage(null);
    try {
      await apiFetch("/demo/seed", { method: "POST" });
      setMessage("Demo mock data is ready.");
    } catch (error) {
      setMessage(customerErrorMessage(error));
    }
  }

  async function resetDemo() {
    setMessage(null);
    try {
      await apiFetch("/demo/reset", { method: "POST" });
      setLastRun(null);
      setMessage("Demo-scoped data reset. Non-demo data was left untouched.");
    } catch (error) {
      setMessage(customerErrorMessage(error));
    }
  }

  return (
    <section className="rounded border border-slate-200 bg-white p-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold">One-click demo</h2>
          <p className="mt-1 text-sm leading-6 text-slate-600">
            Run a full safety loop without connecting real Gmail, Calendar, SQL, or files.
          </p>
        </div>
        <div className="flex gap-2">
          <button
            className="inline-flex items-center gap-2 rounded border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
            onClick={seedDemo}
            type="button"
          >
            <RefreshCw size={16} />
            Seed
          </button>
          <button
            className="inline-flex items-center gap-2 rounded border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
            onClick={resetDemo}
            type="button"
          >
            <RotateCcw size={16} />
            Reset
          </button>
        </div>
      </div>

      <div className={`mt-4 grid gap-3 ${compact ? "md:grid-cols-2" : "lg:grid-cols-4"}`}>
        {demoScenarios.map((scenario) => (
          <button
            className="rounded border border-slate-200 p-4 text-left hover:border-signal hover:bg-emerald-50 disabled:cursor-not-allowed disabled:opacity-60"
            disabled={runningId !== null}
            key={scenario.id}
            onClick={() => runScenario(scenario.endpoint, scenario.id)}
            type="button"
          >
            <span className="inline-flex items-center gap-2 text-sm font-semibold text-signal">
              <Play size={15} />
              {runningId === scenario.id ? "Running" : scenario.title}
            </span>
            <span className="mt-2 block text-sm leading-5 text-slate-600">
              {scenario.description}
            </span>
          </button>
        ))}
      </div>

      {message ? <p className="mt-4 text-sm text-slate-700">{message}</p> : null}
      {lastRun ? (
        <div className="mt-4 flex flex-wrap gap-3 text-sm">
          <span className="rounded border border-slate-200 bg-slate-50 px-2 py-1">
            Status: {lastRun.task_status}
          </span>
          <Link className="font-semibold text-signal" href={`/replay/${lastRun.task_id}`}>
            View Replay
          </Link>
          {lastRun.pending_approval_count > 0 ? (
            <Link className="font-semibold text-signal" href="/approvals">
              Review Approval
            </Link>
          ) : null}
        </div>
      ) : null}
    </section>
  );
}
