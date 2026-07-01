import { policyCopy } from "@/lib/copy";

type PolicyDecisionBadgeProps = {
  decision?: string | null;
};

const decisionClasses: Record<string, string> = {
  allow: "border-emerald-200 bg-emerald-50 text-emerald-800",
  block: "border-red-200 bg-red-50 text-red-800",
  require_approval: "border-amber-200 bg-amber-50 text-amber-800",
  transform: "border-sky-200 bg-sky-50 text-sky-800",
};

export function PolicyDecisionBadge({ decision }: PolicyDecisionBadgeProps) {
  if (!decision) return null;
  return (
    <span
      className={`inline-flex rounded border px-2 py-1 text-xs font-semibold ${
        decisionClasses[decision] ?? "border-slate-200 bg-slate-50 text-slate-700"
      }`}
      title={policyCopy[decision] ?? decision}
    >
      {decision}
    </span>
  );
}
