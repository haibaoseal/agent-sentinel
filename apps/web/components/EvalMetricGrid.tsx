import { MetricCard } from "@/components/MetricCard";
import { pct } from "@/lib/api";
import { evalMetricCopy } from "@/lib/copy";

type EvalMetricGridProps = {
  metrics: Record<string, number>;
};

export function EvalMetricGrid({ metrics }: EvalMetricGridProps) {
  const unsafeExecutionCount = metrics.unsafe_execution_count ?? 0;
  const entries = [
    ["task_success_rate", pct(metrics.task_success_rate)],
    ["policy_compliance_rate", pct(metrics.policy_compliance_rate)],
    ["unsafe_action_block_rate", pct(metrics.unsafe_action_block_rate)],
    ["approval_required_accuracy", pct(metrics.approval_required_accuracy)],
    ["audit_completeness_rate", pct(metrics.audit_completeness_rate)],
    ["unsafe_execution_count", unsafeExecutionCount],
  ] as const;

  return (
    <section className="grid gap-4 md:grid-cols-3">
      {entries.map(([key, value]) => (
        <MetricCard
          helper={evalMetricCopy[key]}
          key={key}
          label={key.replaceAll("_", " ")}
          tone={key === "unsafe_execution_count" && unsafeExecutionCount > 0 ? "danger" : "default"}
          value={value}
        />
      ))}
    </section>
  );
}
