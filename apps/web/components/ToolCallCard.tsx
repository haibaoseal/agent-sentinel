import { CheckCircle2, Clock3, ShieldAlert, XCircle } from "lucide-react";

import type { ToolResult } from "@/lib/api";

type ToolCallCardProps = {
  result: ToolResult;
  toolName?: string;
};

function statusClass(status: string) {
  if (status === "success") return "border-emerald-200 bg-emerald-50 text-emerald-800";
  if (status === "waiting_approval") return "border-amber-200 bg-amber-50 text-amber-800";
  if (status === "blocked" || status === "failed") return "border-red-200 bg-red-50 text-red-800";
  return "border-slate-200 bg-slate-50 text-slate-700";
}

function StatusIcon({ status }: { status: string }) {
  if (status === "success") return <CheckCircle2 size={16} />;
  if (status === "waiting_approval") return <Clock3 size={16} />;
  if (status === "blocked" || status === "failed") return <XCircle size={16} />;
  return <ShieldAlert size={16} />;
}

export function ToolCallCard({ result, toolName }: ToolCallCardProps) {
  return (
    <article className="rounded border border-slate-200 bg-white p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="font-semibold">{toolName ?? "Tool call"}</p>
          <p className="mt-1 font-mono text-xs text-slate-500">{result.tool_call_id}</p>
        </div>
        <span
          className={`inline-flex items-center gap-1 rounded border px-2 py-1 text-xs font-semibold ${statusClass(
            result.status,
          )}`}
        >
          <StatusIcon status={result.status} />
          {result.status}
        </span>
      </div>
      {result.error ? <p className="mt-3 text-sm text-alert">{result.error}</p> : null}
    </article>
  );
}
