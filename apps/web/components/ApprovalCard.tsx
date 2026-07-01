import { Check, Eye, Send, X } from "lucide-react";
import Link from "next/link";

import type { ApprovalCard as ApprovalCardType } from "@/lib/api";
import { riskCopy } from "@/lib/copy";
import { RiskBadge } from "@/components/RiskBadge";

type ApprovalCardProps = {
  approval: ApprovalCardType;
  modifiedJson: string;
  onModifiedJsonChange: (value: string) => void;
  onApprove: () => void;
  onReject: () => void;
  onModifyAndApprove: () => void;
};

export function ApprovalCard({
  approval,
  modifiedJson,
  onModifiedJsonChange,
  onApprove,
  onReject,
  onModifyAndApprove,
}: ApprovalCardProps) {
  return (
    <article className="rounded border border-slate-200 bg-white p-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <p className="text-sm font-semibold uppercase text-slate-500">
            Agent wants to perform a high-risk action
          </p>
          <h2 className="mt-1 text-xl font-semibold">{approval.tool_name}</h2>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">
            This action is not blocked forever. It is paused until a human reviews it.
            这个动作不是永久失败，而是被暂停，等待人工确认后再执行。
          </p>
        </div>
        <RiskBadge risk={approval.risk_level} />
      </div>

      <div className="mt-4 rounded border border-amber-200 bg-amber-50 p-3 text-sm text-amber-950">
        <p className="font-semibold">Reason</p>
        <p className="mt-1">
          {approval.risk_reasons[0] ??
            riskCopy[approval.risk_level] ??
            "Policy requires a human review before execution."}
        </p>
      </div>

      <div className="mt-4 grid gap-4 lg:grid-cols-2">
        <div>
          <p className="text-sm font-semibold text-slate-700">Original arguments</p>
          <pre className="mt-2 max-h-64 overflow-auto rounded bg-slate-950 p-3 text-xs text-slate-100">
            {JSON.stringify(approval.original_arguments, null, 2)}
          </pre>
        </div>
        <div>
          <label className="text-sm font-semibold text-slate-700" htmlFor={approval.approval_id}>
            Modify before approval
          </label>
          <textarea
            className="mt-2 h-64 w-full resize-none rounded border border-slate-300 p-3 font-mono text-xs outline-none focus:border-signal"
            id={approval.approval_id}
            onChange={(event) => onModifiedJsonChange(event.target.value)}
            value={modifiedJson}
          />
        </div>
      </div>

      <div className="mt-4 flex flex-wrap gap-3">
        <button
          className="inline-flex items-center gap-2 rounded bg-signal px-3 py-2 text-sm font-semibold text-white"
          onClick={onApprove}
          type="button"
        >
          <Check size={16} />
          Approve
        </button>
        <button
          className="inline-flex items-center gap-2 rounded bg-alert px-3 py-2 text-sm font-semibold text-white"
          onClick={onReject}
          type="button"
        >
          <X size={16} />
          Reject
        </button>
        <button
          className="inline-flex items-center gap-2 rounded border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
          onClick={onModifyAndApprove}
          type="button"
        >
          <Send size={16} />
          Modify and Approve
        </button>
        {approval.task_id ? (
          <Link
            className="inline-flex items-center gap-2 rounded border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
            href={`/replay/${approval.task_id}`}
          >
            <Eye size={16} />
            View Replay
          </Link>
        ) : null}
      </div>
    </article>
  );
}
