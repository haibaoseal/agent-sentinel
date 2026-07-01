import { PolicyDecisionBadge } from "@/components/PolicyDecisionBadge";
import { RiskBadge } from "@/components/RiskBadge";
import type { TimelineItem } from "@/lib/api";

type TimelineProps = {
  items: TimelineItem[];
};

export function Timeline({ items }: TimelineProps) {
  return (
    <div className="space-y-4">
      {items.map((item, index) => (
        <article key={item.event_id} className="rounded border border-slate-200 bg-white p-4">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <p className="text-sm font-semibold">
                {index + 1}. {item.title}
              </p>
              <p className="mt-2 text-sm leading-6 text-slate-700">{item.summary}</p>
            </div>
            <span className="rounded border border-slate-200 bg-slate-50 px-2 py-1 text-xs text-slate-600">
              {item.event_type}
            </span>
          </div>
          <div className="mt-3 flex flex-wrap gap-2">
            {item.tool_name ? (
              <span className="rounded border border-slate-200 bg-slate-50 px-2 py-1 text-xs">
                Tool: {item.tool_name}
              </span>
            ) : null}
            {item.risk_level ? <RiskBadge risk={item.risk_level} /> : null}
            <PolicyDecisionBadge decision={item.policy_decision} />
            {item.approval_status ? (
              <span className="rounded border border-slate-200 bg-slate-50 px-2 py-1 text-xs">
                Approval: {item.approval_status}
              </span>
            ) : null}
          </div>
          <details className="mt-3">
            <summary className="cursor-pointer text-sm font-medium text-signal">Event JSON</summary>
            <pre className="mt-2 max-h-72 overflow-auto rounded bg-slate-950 p-3 text-xs text-slate-100">
              {JSON.stringify(item.payload, null, 2)}
            </pre>
          </details>
        </article>
      ))}
    </div>
  );
}
