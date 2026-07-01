"use client";

import { Filter, RefreshCw } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000/api";

type AuditEvent = {
  id: string;
  task_id: string | null;
  event_type: string;
  actor_type: string;
  actor_id: string | null;
  payload_json: Record<string, unknown>;
  created_at: string;
};

function summary(event: AuditEvent) {
  const toolName = event.payload_json.tool_name ? String(event.payload_json.tool_name) : null;
  if (event.event_type === "policy.evaluated") return `Policy evaluated ${toolName ?? "a tool"}.`;
  if (event.event_type === "tool.proposed") return `Agent proposed ${toolName ?? "a tool"}.`;
  if (event.event_type === "approval.created") return `Approval was created for ${toolName ?? "a tool"}.`;
  if (event.event_type === "tool.executed") return `${toolName ?? "Tool"} executed in mock mode.`;
  if (event.event_type === "tool.blocked") return `${toolName ?? "Tool"} was blocked.`;
  return event.event_type.replace(".", " ");
}

export default function AuditTimelinePage() {
  const [events, setEvents] = useState<AuditEvent[]>([]);
  const [taskId, setTaskId] = useState("");
  const [eventType, setEventType] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadEvents() {
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams();
      if (taskId.trim()) params.set("task_id", taskId.trim());
      if (eventType.trim()) params.set("event_type", eventType.trim());
      const response = await fetch(`${API_BASE}/audit-events?${params.toString()}`, {
        cache: "no-store",
      });
      if (!response.ok) throw new Error(`Audit request failed with ${response.status}`);
      setEvents((await response.json()) as AuditEvent[]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load audit events");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadEvents();
  }, []);

  return (
    <main className="min-h-screen bg-paper text-ink">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide text-signal">Agent Sentinel</p>
            <h1 className="mt-1 text-3xl font-semibold">Audit Timeline</h1>
          </div>
          <Link className="text-sm font-medium text-signal" href="/">
            Task Console
          </Link>
        </div>
      </header>

      <section className="mx-auto max-w-6xl px-6 py-6">
        <div className="mb-5 rounded border border-slate-200 bg-white p-4">
          <div className="grid gap-3 md:grid-cols-[1fr_1fr_auto]">
            <input
              className="rounded border border-slate-300 px-3 py-2 text-sm outline-none focus:border-signal"
              onChange={(event) => setTaskId(event.target.value)}
              placeholder="Filter by task ID"
              value={taskId}
            />
            <input
              className="rounded border border-slate-300 px-3 py-2 text-sm outline-none focus:border-signal"
              onChange={(event) => setEventType(event.target.value)}
              placeholder="Filter by event type"
              value={eventType}
            />
            <button
              className="inline-flex items-center justify-center gap-2 rounded bg-signal px-4 py-2 text-sm font-semibold text-white"
              onClick={loadEvents}
              type="button"
            >
              <Filter size={16} />
              Filter
            </button>
          </div>
        </div>

        {error ? <p className="rounded border border-red-200 bg-red-50 p-4 text-sm text-red-800">{error}</p> : null}
        {loading ? (
          <p className="text-sm text-slate-600">Loading audit events...</p>
        ) : (
          <div className="space-y-3">
            {events.map((event) => {
              const toolName = event.payload_json.tool_name ? String(event.payload_json.tool_name) : null;
              const riskLevel = event.payload_json.risk_level ? String(event.payload_json.risk_level) : null;
              return (
                <article key={event.id} className="rounded border border-slate-200 bg-white p-4">
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <p className="font-semibold">{event.event_type}</p>
                      <p className="mt-1 text-sm text-slate-600">{summary(event)}</p>
                      <p className="mt-2 font-mono text-xs text-slate-500">{new Date(event.created_at).toLocaleString()}</p>
                    </div>
                    <div className="flex flex-wrap gap-2 text-xs text-slate-600">
                      {toolName ? <span>Tool: {toolName}</span> : null}
                      {riskLevel ? <span>Risk: {riskLevel}</span> : null}
                      <span>Actor: {event.actor_type}</span>
                    </div>
                  </div>
                  <div className="mt-3 flex gap-3 text-sm">
                    {event.task_id ? (
                      <Link className="font-medium text-signal" href={`/replay/${event.task_id}`}>
                        View Replay
                      </Link>
                    ) : null}
                    <button
                      className="inline-flex items-center gap-2 text-slate-600"
                      onClick={loadEvents}
                      type="button"
                    >
                      <RefreshCw size={14} />
                      Refresh
                    </button>
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </section>
    </main>
  );
}
