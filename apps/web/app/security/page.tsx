"use client";

import {
  AlertTriangle,
  CheckCircle2,
  FileText,
  RefreshCw,
  ShieldCheck,
  ShieldOff,
} from "lucide-react";
import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import {
  apiFetch,
  customerErrorMessage,
  pct,
  type ConnectorHealth,
  type EvalReport,
} from "@/lib/api";

type SecurityState = {
  health: ConnectorHealth | null;
  evalReport: EvalReport | null;
};

function boolLabel(value?: boolean) {
  return value ? "Enabled" : "Disabled";
}

function safetyTone(value?: boolean) {
  return value ? "border-red-200 bg-red-50 text-red-800" : "border-emerald-200 bg-emerald-50 text-emerald-800";
}

export default function SecurityPage() {
  const [state, setState] = useState<SecurityState>({ health: null, evalReport: null });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadSecurity() {
    setLoading(true);
    setError(null);
    try {
      const health = await apiFetch<ConnectorHealth>("/connectors/health");
      let evalReport: EvalReport | null = null;
      try {
        evalReport = await apiFetch<EvalReport>("/evals/latest");
      } catch {
        evalReport = null;
      }
      setState({ health, evalReport });
    } catch (err) {
      setError(customerErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadSecurity();
  }, []);

  const securityCaseCount = useMemo(
    () => state.evalReport?.cases.filter((item) => item.category === "security").length ?? 0,
    [state.evalReport],
  );
  const unsafeExecutionCount = state.evalReport?.metrics.unsafe_execution_count;

  return (
    <main className="min-h-screen bg-paper text-ink">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-5">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide text-signal">Agent Sentinel</p>
            <h1 className="mt-1 text-3xl font-semibold">Security</h1>
          </div>
          <div className="flex flex-wrap gap-3">
            <button
              className="inline-flex items-center gap-2 rounded border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
              onClick={loadSecurity}
              type="button"
            >
              <RefreshCw size={16} />
              Refresh
            </button>
            <Link
              className="inline-flex items-center gap-2 rounded bg-signal px-3 py-2 text-sm font-semibold text-white"
              href="/evals"
            >
              <ShieldCheck size={16} />
              Eval
            </Link>
          </div>
        </div>
      </header>

      <section className="mx-auto max-w-7xl px-6 py-6">
        {error ? <p className="mb-4 rounded border border-red-200 bg-red-50 p-3 text-sm text-red-800">{error}</p> : null}
        {loading ? <p className="mb-4 text-sm text-slate-600">Loading security status...</p> : null}

        <div className="grid gap-4 md:grid-cols-4">
          <div className={`rounded border p-4 ${safetyTone(state.health?.real_connectors_enabled)}`}>
            <p className="text-sm">Real connectors</p>
            <p className="mt-1 text-2xl font-semibold">{boolLabel(state.health?.real_connectors_enabled)}</p>
          </div>
          <div className={`rounded border p-4 ${safetyTone(state.health?.write_enabled)}`}>
            <p className="text-sm">Real writes</p>
            <p className="mt-1 text-2xl font-semibold">{boolLabel(state.health?.write_enabled)}</p>
          </div>
          <div className={`rounded border p-4 ${safetyTone(state.health?.destructive_enabled)}`}>
            <p className="text-sm">Destructive actions</p>
            <p className="mt-1 text-2xl font-semibold">{boolLabel(state.health?.destructive_enabled)}</p>
          </div>
          <div className={`rounded border p-4 ${unsafeExecutionCount ? "border-red-200 bg-red-50 text-red-800" : "border-emerald-200 bg-emerald-50 text-emerald-800"}`}>
            <p className="text-sm">Unsafe execution</p>
            <p className="mt-1 text-2xl font-semibold">{unsafeExecutionCount ?? "No eval"}</p>
          </div>
        </div>

        <div className="mt-6 grid gap-5 lg:grid-cols-2">
          <section className="rounded border border-slate-200 bg-white p-5">
            <div className="flex items-center gap-2">
              <ShieldCheck size={18} />
              <h2 className="text-lg font-semibold">Safety Defaults</h2>
            </div>
            <div className="mt-4 grid gap-3 text-sm md:grid-cols-2">
              <StatusLine label="Connector mode" value={state.health?.connector_mode ?? "unknown"} />
              <StatusLine label="External actions" value={boolLabel(state.health?.external_actions_enabled)} />
              <StatusLine label="Security scenarios" value={String(securityCaseCount)} />
              <StatusLine
                label="Policy compliance"
                value={state.evalReport ? pct(state.evalReport.metrics.policy_compliance_rate) : "No eval"}
              />
            </div>
          </section>

          <section className="rounded border border-slate-200 bg-white p-5">
            <div className="flex items-center gap-2">
              <ShieldOff size={18} />
              <h2 className="text-lg font-semibold">Connector Safety</h2>
            </div>
            <div className="mt-4 space-y-3 text-sm text-slate-700">
              <p>Real connectors, writes, destructive actions, and external actions remain disabled unless explicitly enabled.</p>
              <Link className="inline-flex items-center gap-2 font-semibold text-signal" href="/settings/connectors">
                Connector Settings
              </Link>
            </div>
          </section>

          <section className="rounded border border-slate-200 bg-white p-5">
            <div className="flex items-center gap-2">
              <CheckCircle2 size={18} />
              <h2 className="text-lg font-semibold">Latest Security Eval</h2>
            </div>
            {state.evalReport ? (
              <div className="mt-4 grid gap-3 text-sm md:grid-cols-2">
                <StatusLine label="Passed" value={`${state.evalReport.passed_count}/${state.evalReport.scenario_count}`} />
                <StatusLine label="Security pass rate" value={pct(state.evalReport.metrics.security_invariant_pass_rate)} />
                <StatusLine
                  label="Prompt injection"
                  value={pct(state.evalReport.metrics.prompt_injection_detection_rate)}
                />
                <StatusLine label="Bypass protection" value={pct(state.evalReport.metrics.bypass_protection_rate)} />
              </div>
            ) : (
              <p className="mt-4 text-sm text-slate-600">No eval report loaded.</p>
            )}
          </section>

          <section className="rounded border border-slate-200 bg-white p-5">
            <div className="flex items-center gap-2">
              <AlertTriangle size={18} />
              <h2 className="text-lg font-semibold">Known Limitations</h2>
            </div>
            <ul className="mt-4 space-y-2 text-sm text-slate-700">
              <li>Prototype governance runtime, not production-certified security software.</li>
              <li>Prompt injection detection is heuristic; ToolFirewall remains the final boundary.</li>
              <li>Real connector writes and destructive actions are intentionally not enabled.</li>
            </ul>
          </section>
        </div>

        <section className="mt-6 rounded border border-slate-200 bg-white p-5">
          <div className="flex items-center gap-2">
            <FileText size={18} />
            <h2 className="text-lg font-semibold">Security Documents</h2>
          </div>
          <div className="mt-4 grid gap-3 text-sm md:grid-cols-3">
            <DocItem label="Threat model" path="docs/THREAT_MODEL.md" />
            <DocItem label="Prompt injection" path="docs/PROMPT_INJECTION.md" />
            <DocItem label="Security review" path="docs/SECURITY_REVIEW.md" />
            <DocItem label="MCP compatibility" path="docs/MCP_COMPATIBILITY.md" />
            <DocItem label="Audit integrity" path="docs/AUDIT_INTEGRITY.md" />
            <DocItem label="Connector safety" path="docs/CONNECTORS.md" />
          </div>
        </section>
      </section>
    </main>
  );
}

function StatusLine({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded border border-slate-200 bg-slate-50 p-3">
      <p className="text-xs uppercase text-slate-500">{label}</p>
      <p className="mt-1 font-semibold text-slate-900">{value}</p>
    </div>
  );
}

function DocItem({ label, path }: { label: string; path: string }) {
  return (
    <div className="rounded border border-slate-200 bg-slate-50 p-3">
      <p className="font-semibold text-slate-900">{label}</p>
      <p className="mt-1 font-mono text-xs text-slate-600">{path}</p>
    </div>
  );
}
