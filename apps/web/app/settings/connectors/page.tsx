"use client";

import { AlertTriangle, CheckCircle2, DatabaseZap, FileText, RefreshCw, Shield } from "lucide-react";
import { useEffect, useState } from "react";

import {
  apiFetch,
  customerErrorMessage,
  type ConnectorHealth,
  type ConnectorStatus,
} from "@/lib/api";

type ConnectorState = {
  connectors: ConnectorStatus[];
  health: ConnectorHealth | null;
};

function boolLabel(value: boolean) {
  return value ? "Enabled" : "Disabled";
}

function statusTone(enabled: boolean) {
  return enabled ? "text-red-700 bg-red-50 border-red-200" : "text-emerald-700 bg-emerald-50 border-emerald-200";
}

export default function ConnectorSettingsPage() {
  const [state, setState] = useState<ConnectorState>({ connectors: [], health: null });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadConnectors() {
    setLoading(true);
    setError(null);
    try {
      const [connectors, health] = await Promise.all([
        apiFetch<ConnectorStatus[]>("/connectors"),
        apiFetch<ConnectorHealth>("/connectors/health"),
      ]);
      setState({ connectors, health });
    } catch (err) {
      setError(customerErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadConnectors();
  }, []);

  return (
    <main className="min-h-screen bg-paper text-ink">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-5">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide text-signal">Agent Sentinel</p>
            <h1 className="mt-1 text-3xl font-semibold">Connector Settings</h1>
          </div>
          <button
            className="inline-flex items-center gap-2 rounded border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
            onClick={loadConnectors}
            type="button"
          >
            <RefreshCw size={16} />
            Refresh
          </button>
        </div>
      </header>

      <section className="mx-auto max-w-7xl px-6 py-6">
        {error ? <p className="mb-4 rounded border border-red-200 bg-red-50 p-3 text-sm text-red-800">{error}</p> : null}
        {loading ? <p className="mb-4 text-sm text-slate-600">Loading connector settings...</p> : null}

        <div className="rounded border border-amber-200 bg-amber-50 p-4 text-sm text-amber-950">
          <div className="flex items-center gap-2 font-semibold">
            <AlertTriangle size={17} />
            Real connectors are disabled by default.
          </div>
          <p className="mt-2">
            Read-only connectors can be enabled for safe inspection. Write and destructive actions remain disabled unless explicitly enabled and approval-gated.
          </p>
          <p className="mt-2">
            真实连接器默认关闭。只读连接器可以用于安全查看真实数据。写操作和删除操作默认关闭，并且必须经过审批。
          </p>
        </div>

        <div className="mt-5 grid gap-4 md:grid-cols-4">
          <div className="rounded border border-slate-200 bg-white p-4">
            <p className="text-sm text-slate-500">Connector mode</p>
            <p className="mt-1 text-2xl font-semibold">{state.health?.connector_mode ?? "unknown"}</p>
          </div>
          <div className={`rounded border p-4 ${statusTone(Boolean(state.health?.real_connectors_enabled))}`}>
            <p className="text-sm">Real connectors</p>
            <p className="mt-1 text-2xl font-semibold">{boolLabel(Boolean(state.health?.real_connectors_enabled))}</p>
          </div>
          <div className={`rounded border p-4 ${statusTone(Boolean(state.health?.write_enabled))}`}>
            <p className="text-sm">Real writes</p>
            <p className="mt-1 text-2xl font-semibold">{boolLabel(Boolean(state.health?.write_enabled))}</p>
          </div>
          <div className={`rounded border p-4 ${statusTone(Boolean(state.health?.destructive_enabled))}`}>
            <p className="text-sm">Destructive actions</p>
            <p className="mt-1 text-2xl font-semibold">{boolLabel(Boolean(state.health?.destructive_enabled))}</p>
          </div>
        </div>

        <div className="mt-6 space-y-5">
          {state.connectors.map((connector) => (
            <section className="rounded border border-slate-200 bg-white p-5" key={connector.name}>
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <div className="flex items-center gap-2">
                    <DatabaseZap size={18} />
                    <h2 className="text-xl font-semibold capitalize">{connector.name}</h2>
                  </div>
                  <p className="mt-2 text-sm text-slate-600">
                    Mode: {connector.mode} · Credential: {connector.credential_source}
                  </p>
                </div>
                <div className="flex flex-wrap gap-2 text-xs font-semibold">
                  <span className="rounded border border-emerald-200 bg-emerald-50 px-2 py-1 text-emerald-700">
                    Read-only: {boolLabel(connector.read_only)}
                  </span>
                  <span className="rounded border border-slate-200 bg-slate-50 px-2 py-1 text-slate-700">
                    Real: {boolLabel(connector.real_connector_enabled)}
                  </span>
                  <span className="rounded border border-red-200 bg-red-50 px-2 py-1 text-red-700">
                    Writes: {boolLabel(connector.write_enabled)}
                  </span>
                </div>
              </div>

              <div className="mt-4 overflow-x-auto">
                <table className="min-w-full text-left text-sm">
                  <thead className="border-b border-slate-200 text-xs uppercase text-slate-500">
                    <tr>
                      <th className="py-2 pr-4">Capability</th>
                      <th className="py-2 pr-4">Action</th>
                      <th className="py-2 pr-4">Risk</th>
                      <th className="py-2 pr-4">Read-only</th>
                      <th className="py-2 pr-4">Approval</th>
                      <th className="py-2">Enabled</th>
                    </tr>
                  </thead>
                  <tbody>
                    {connector.capabilities.map((capability) => (
                      <tr className="border-b border-slate-100" key={capability.name}>
                        <td className="py-2 pr-4 font-mono text-xs">{capability.name}</td>
                        <td className="py-2 pr-4">{capability.action_type}</td>
                        <td className="py-2 pr-4">{capability.risk_level}</td>
                        <td className="py-2 pr-4">{boolLabel(capability.read_only)}</td>
                        <td className="py-2 pr-4">{boolLabel(capability.requires_approval)}</td>
                        <td className="py-2">
                          {capability.enabled ? (
                            <span className="inline-flex items-center gap-1 text-emerald-700">
                              <CheckCircle2 size={14} />
                              Enabled
                            </span>
                          ) : (
                            <span className="inline-flex items-center gap-1 text-slate-500">
                              <Shield size={14} />
                              Disabled
                            </span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div className="mt-4 grid gap-3 md:grid-cols-2">
                <div className="rounded border border-slate-200 bg-slate-50 p-3">
                  <p className="text-sm font-semibold">Disabled tools</p>
                  <p className="mt-1 text-sm text-slate-600">{connector.disabled_tools.join(", ") || "None"}</p>
                </div>
                <div className="rounded border border-slate-200 bg-slate-50 p-3">
                  <div className="flex items-center gap-2 text-sm font-semibold">
                    <FileText size={15} />
                    Docs
                  </div>
                  <p className="mt-1 text-sm text-slate-600">docs/CONNECTORS.md · docs/SECURITY_MODEL.md</p>
                </div>
              </div>
            </section>
          ))}
        </div>
      </section>
    </main>
  );
}
