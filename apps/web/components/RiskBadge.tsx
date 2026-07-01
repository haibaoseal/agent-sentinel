import { riskCopy } from "@/lib/copy";

type RiskBadgeProps = {
  risk?: string | null;
};

const riskClasses: Record<string, string> = {
  low: "border-emerald-200 bg-emerald-50 text-emerald-800",
  medium: "border-sky-200 bg-sky-50 text-sky-800",
  high: "border-amber-200 bg-amber-50 text-amber-800",
  critical: "border-red-200 bg-red-50 text-red-800",
};

export function RiskBadge({ risk }: RiskBadgeProps) {
  const normalized = risk ?? "low";
  return (
    <span
      className={`inline-flex rounded border px-2 py-1 text-xs font-semibold ${
        riskClasses[normalized] ?? riskClasses.low
      }`}
      title={riskCopy[normalized] ?? riskCopy.low}
    >
      {normalized}
    </span>
  );
}
