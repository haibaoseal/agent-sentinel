"use client";

import { ArrowRight, Play } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

import { PolicyDecisionBadge } from "@/components/PolicyDecisionBadge";
import { RiskBadge } from "@/components/RiskBadge";
import { ToolCallCard } from "@/components/ToolCallCard";
import { apiFetch, customerErrorMessage, type TaskReplay, type TaskRunResponse } from "@/lib/api";
import { taskExamples } from "@/lib/copy";

const defaultRequest = taskExamples[0].request;

type PolicyObservation = {
  id: string;
  toolName: string;
  decision: string | null;
  risk: string | null;
};

export function TaskConsolePanel() {
  const [userRequest, setUserRequest] = useState(defaultRequest);
  const [result, setResult] = useState<TaskRunResponse | null>(null);
  const [replay, setReplay] = useState<TaskReplay | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function runTask(request = userRequest) {
    setLoading(true);
    setError(null);
    setReplay(null);
    try {
      const taskResult = await apiFetch<TaskRunResponse>("/tasks/run", {
        method: "POST",
        body: JSON.stringify({ user_request: request }),
      });
      setResult(taskResult);
      const replayResult = await apiFetch<TaskReplay>(`/tasks/${taskResult.task_id}/replay`);
      setReplay(replayResult);
    } catch (err) {
      setError(customerErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  const policyObservations: PolicyObservation[] =
    replay?.timeline
      .filter((item) => item.event_type === "policy.evaluated")
      .map((item) => ({
        id: item.event_id,
        toolName: item.tool_name ?? "tool",
        decision: item.policy_decision ?? null,
        risk: item.risk_level ?? null,
      })) ?? [];

  return (
    <section className="grid gap-5 lg:grid-cols-[0.95fr_1.05fr]">
      <div className="rounded border border-slate-200 bg-white p-5">
        <div className="flex items-start justify-between gap-3">
          <div>
            <h2 className="text-lg font-semibold">Task Console</h2>
            <p className="mt-1 text-sm leading-6 text-slate-600">
              Type a goal or choose an example. Every tool call goes through Sentinel before execution.
            </p>
          </div>
          <Link className="text-sm font-semibold text-signal" href="/evals">
            Eval Report
          </Link>
        </div>
        <textarea
          className="mt-4 h-36 w-full resize-none rounded border border-slate-300 p-3 text-sm leading-6 outline-none focus:border-signal"
          onChange={(event) => setUserRequest(event.target.value)}
          value={userRequest}
        />
        <div className="mt-3 flex flex-wrap gap-2">
          {taskExamples.map((example) => (
            <button
              className="rounded border border-slate-200 px-3 py-2 text-left text-xs font-semibold text-slate-700 hover:border-signal hover:bg-emerald-50"
              key={example.title}
              onClick={() => {
                setUserRequest(example.request);
                void runTask(example.request);
              }}
              type="button"
            >
              {example.title}
            </button>
          ))}
        </div>
        <div className="mt-4 flex flex-wrap items-center gap-3">
          <button
            className="inline-flex items-center gap-2 rounded bg-signal px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:bg-slate-400"
            disabled={loading || userRequest.trim().length === 0}
            onClick={() => void runTask()}
            type="button"
          >
            <Play size={16} />
            {loading ? "Running" : "Run Task"}
          </button>
          {result ? (
            <Link
              className="inline-flex items-center gap-2 text-sm font-semibold text-signal"
              href={`/replay/${result.task_id}`}
            >
              Replay
              <ArrowRight size={16} />
            </Link>
          ) : null}
          {result?.pending_approvals.length ? (
            <Link
              className="inline-flex items-center gap-2 text-sm font-semibold text-signal"
              href="/approvals"
            >
              Approval Inbox
              <ArrowRight size={16} />
            </Link>
          ) : null}
        </div>
        {error ? <p className="mt-4 rounded border border-red-200 bg-red-50 p-3 text-sm text-red-800">{error}</p> : null}
      </div>

      <div className="space-y-5">
        <section className="rounded border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between gap-3">
            <h2 className="text-lg font-semibold">Run Status</h2>
            <span className="rounded border border-slate-200 bg-slate-50 px-2 py-1 text-xs font-semibold">
              {result?.status ?? "idle"}
            </span>
          </div>
          {result ? (
            <div className="mt-4 space-y-3 text-sm text-slate-700">
              <p>{result.plan}</p>
              <p className="font-mono text-xs text-slate-500">task_id: {result.task_id}</p>
            </div>
          ) : (
            <p className="mt-4 text-sm text-slate-600">
              Run a task to see the Agent plan, tool calls, policy decisions, approval state, and replay link.
            </p>
          )}
        </section>

        {result ? (
          <>
            <section className="rounded border border-slate-200 bg-white p-5">
              <h2 className="text-lg font-semibold">Agent Plan</h2>
              <div className="mt-4 space-y-3">
                {result.plan_steps.map((step) => (
                  <article key={`${step.order}-${step.tool_name}`} className="rounded border border-slate-200 p-3">
                    <div className="flex items-center justify-between gap-3">
                      <p className="font-medium">
                        {step.order}. {step.tool_name}
                      </p>
                      <span className="text-xs text-slate-500">{step.action_type}</span>
                    </div>
                    <p className="mt-2 text-sm text-slate-600">{step.summary}</p>
                  </article>
                ))}
              </div>
            </section>

            <section className="rounded border border-slate-200 bg-white p-5">
              <h2 className="text-lg font-semibold">Policy Decisions</h2>
              <div className="mt-4 space-y-3">
                {policyObservations.map((item) => (
                  <article key={item.id} className="rounded border border-slate-200 p-3">
                    <div className="flex flex-wrap items-center justify-between gap-3">
                      <p className="font-semibold">{item.toolName}</p>
                      <div className="flex gap-2">
                        <RiskBadge risk={item.risk} />
                        <PolicyDecisionBadge decision={item.decision} />
                      </div>
                    </div>
                  </article>
                ))}
              </div>
            </section>

            <section className="rounded border border-slate-200 bg-white p-5">
              <h2 className="text-lg font-semibold">Tool Calls</h2>
              <div className="mt-4 space-y-3">
                {result.tool_results.map((toolResult, index) => (
                  <ToolCallCard
                    key={toolResult.tool_call_id}
                    result={toolResult}
                    toolName={result.plan_steps[index]?.tool_name}
                  />
                ))}
              </div>
            </section>
          </>
        ) : null}
      </div>
    </section>
  );
}
