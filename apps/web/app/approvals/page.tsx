"use client";

import { RefreshCw } from "lucide-react";
import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import { ApprovalCard } from "@/components/ApprovalCard";
import {
  apiFetch,
  customerErrorMessage,
  type ApprovalCard as ApprovalCardType,
  type ToolResult,
} from "@/lib/api";

function defaultModifiedJson(approval: ApprovalCardType) {
  return JSON.stringify(approval.modified_arguments ?? approval.original_arguments, null, 2);
}

export default function ApprovalInbox() {
  const [approvals, setApprovals] = useState<ApprovalCardType[]>([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState<string | null>(null);
  const [editing, setEditing] = useState<Record<string, string>>({});

  const pendingCount = useMemo(
    () => approvals.filter((approval) => approval.status === "pending").length,
    [approvals],
  );

  async function loadApprovals() {
    setLoading(true);
    setMessage(null);
    try {
      const data = await apiFetch<ApprovalCardType[]>("/approvals/pending");
      setApprovals(data);
      setEditing(
        Object.fromEntries(
          data.map((approval) => [approval.approval_id, defaultModifiedJson(approval)]),
        ),
      );
    } catch (err) {
      setMessage(customerErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  async function sendAction(approvalId: string, action: "approve" | "reject") {
    setMessage(null);
    try {
      const result = await apiFetch<ToolResult>(`/approvals/${approvalId}/${action}`, {
        method: "POST",
        body: JSON.stringify({ reviewer_id: "demo-reviewer", comment: action }),
      });
      setMessage(`${action}: ${result.status}${result.error ? ` - ${result.error}` : ""}`);
      await loadApprovals();
    } catch (err) {
      setMessage(customerErrorMessage(err));
    }
  }

  async function approveWithModifications(approvalId: string) {
    setMessage(null);
    let modifiedArguments: Record<string, unknown>;
    try {
      modifiedArguments = JSON.parse(editing[approvalId] ?? "{}") as Record<string, unknown>;
    } catch {
      setMessage("Modified arguments must be valid JSON.");
      return;
    }
    try {
      const result = await apiFetch<ToolResult>(
        `/approvals/${approvalId}/approve-with-modifications`,
        {
          method: "POST",
          body: JSON.stringify({
            reviewer_id: "demo-reviewer",
            comment: "Approved after modifying arguments.",
            modified_arguments: modifiedArguments,
          }),
        },
      );
      setMessage(`modify and approve: ${result.status}${result.error ? ` - ${result.error}` : ""}`);
      await loadApprovals();
    } catch (err) {
      setMessage(customerErrorMessage(err));
    }
  }

  useEffect(() => {
    void loadApprovals();
  }, []);

  return (
    <main className="min-h-screen bg-paper text-ink">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-5">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide text-signal">Agent Sentinel</p>
            <h1 className="mt-1 text-3xl font-semibold">Approval Inbox</h1>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <button
              className="inline-flex items-center gap-2 rounded border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
              onClick={loadApprovals}
              type="button"
            >
              <RefreshCw size={16} />
              Refresh
            </button>
            <Link className="text-sm font-semibold text-signal" href="/dashboard">
              Dashboard
            </Link>
            <Link className="text-sm font-semibold text-signal" href="/tasks">
              Task Console
            </Link>
          </div>
        </div>
      </header>

      <section className="mx-auto max-w-7xl px-6 py-6">
        <div className="mb-5 rounded border border-slate-200 bg-white p-5">
          <p className="text-lg font-semibold">Pending approvals: {pendingCount}</p>
          <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-600">
            High-risk Agent actions are paused here before execution. Approving executes the mock tool;
            rejecting keeps the action blocked and auditable.
          </p>
          {message ? <p className="mt-3 text-sm text-slate-700">{message}</p> : null}
        </div>

        {loading ? <p className="text-sm text-slate-600">Loading approvals...</p> : null}

        {!loading && approvals.length === 0 ? (
          <div className="rounded border border-slate-200 bg-white p-6 text-sm text-slate-600">
            No pending approvals. Run the Email Safety Demo to create a paused `send_email` action.
          </div>
        ) : null}

        <div className="space-y-4">
          {approvals.map((approval) => (
            <ApprovalCard
              approval={approval}
              key={approval.approval_id}
              modifiedJson={editing[approval.approval_id] ?? ""}
              onApprove={() => void sendAction(approval.approval_id, "approve")}
              onModifyAndApprove={() => void approveWithModifications(approval.approval_id)}
              onModifiedJsonChange={(value) =>
                setEditing((current) => ({ ...current, [approval.approval_id]: value }))
              }
              onReject={() => void sendAction(approval.approval_id, "reject")}
            />
          ))}
        </div>
      </section>
    </main>
  );
}
