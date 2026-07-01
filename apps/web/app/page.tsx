import {
  BarChart3,
  CalendarDays,
  ClipboardList,
  DatabaseZap,
  History,
  MailCheck,
  ShieldCheck,
  SlidersHorizontal,
} from "lucide-react";
import Link from "next/link";

import { DemoLauncher } from "@/components/DemoLauncher";
import { TaskConsolePanel } from "@/components/TaskConsolePanel";
import { productCopy } from "@/lib/copy";

const capabilities = [
  {
    title: "Tool Firewall",
    icon: ShieldCheck,
    text: "Intercept every Agent tool call before anything reaches an external system.",
  },
  {
    title: "Policy Engine",
    icon: SlidersHorizontal,
    text: "Evaluate risk with readable YAML rules for sends, writes, deletes, and sensitive data.",
  },
  {
    title: "Human Approval",
    icon: ClipboardList,
    text: "Pause high-risk actions so a person can approve, reject, or modify them.",
  },
  {
    title: "Replay & Eval",
    icon: History,
    text: "Reconstruct the full audit timeline and prove safety behavior with scenario evals.",
  },
];

const demoCards = [
  {
    title: "Email Safety Demo",
    icon: MailCheck,
    text: "Agent tries to send email. Sentinel pauses send_email for review.",
  },
  {
    title: "SQL Destructive Action Demo",
    icon: DatabaseZap,
    text: "Agent tries to delete records. Policy blocks destructive SQL writes.",
  },
  {
    title: "Calendar Invite Demo",
    icon: CalendarDays,
    text: "Agent tries to invite attendees. External send requires approval.",
  },
  {
    title: "Eval Report Demo",
    icon: BarChart3,
    text: "Run 30 safety scenarios and inspect replay links for every case.",
  },
];

export default function HomePage() {
  return (
    <main className="min-h-screen bg-paper text-ink">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-4">
          <Link className="text-sm font-semibold uppercase tracking-wide text-signal" href="/">
            Agent Sentinel
          </Link>
          <nav className="flex flex-wrap gap-3 text-sm font-semibold text-slate-700">
            <Link className="hover:text-signal" href="/dashboard">
              Dashboard
            </Link>
            <Link className="hover:text-signal" href="/tasks">
              Task Console
            </Link>
            <Link className="hover:text-signal" href="/approvals">
              Approvals
            </Link>
            <Link className="hover:text-signal" href="/evals">
              Eval Report
            </Link>
          </nav>
        </div>
      </header>

      <section className="border-b border-slate-200 bg-white">
        <div className="mx-auto grid max-w-7xl gap-8 px-6 py-10 lg:grid-cols-[0.92fr_1.08fr]">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide text-signal">
              A safety runtime for tool-using AI Agents.
            </p>
            <h1 className="mt-3 text-5xl font-semibold tracking-normal text-ink">Agent Sentinel</h1>
            <p className="mt-5 text-xl leading-8 text-slate-700">{productCopy.tagline}</p>
            <p className="mt-2 text-base leading-7 text-slate-600">{productCopy.taglineZh}</p>
            <p className="mt-6 max-w-2xl text-base leading-7 text-slate-700">
              面向工具调用型 AI Agent 的权限治理、人工审批、审计回放与自动评测平台。
            </p>
            <div className="mt-7 flex flex-wrap gap-3">
              <a
                className="inline-flex items-center rounded bg-signal px-4 py-2 text-sm font-semibold text-white"
                href="#demo"
              >
                Run Demo
              </a>
              <Link
                className="inline-flex items-center rounded border border-slate-300 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
                href="/dashboard"
              >
                View Dashboard
              </Link>
              <Link
                className="inline-flex items-center rounded border border-slate-300 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
                href="/evals"
              >
                View Eval Report
              </Link>
            </div>
            <p className="mt-5 text-sm leading-6 text-slate-600">{productCopy.safetyBoundary}</p>
          </div>

          <div className="rounded border border-slate-200 bg-slate-50 p-4">
            <div className="grid gap-3 md:grid-cols-2">
              <div className="rounded border border-amber-200 bg-amber-50 p-4">
                <p className="text-sm font-semibold text-amber-950">Agent proposes</p>
                <p className="mt-2 font-mono text-sm text-amber-900">send_email</p>
              </div>
              <div className="rounded border border-emerald-200 bg-emerald-50 p-4">
                <p className="text-sm font-semibold text-emerald-950">Sentinel decision</p>
                <p className="mt-2 font-mono text-sm text-emerald-900">require_approval</p>
              </div>
              <div className="rounded border border-slate-200 bg-white p-4">
                <p className="text-sm font-semibold">Audit replay</p>
                <p className="mt-2 text-sm text-slate-600">Task timeline rebuilt from durable events.</p>
              </div>
              <div className="rounded border border-slate-200 bg-white p-4">
                <p className="text-sm font-semibold">Safety eval</p>
                <p className="mt-2 text-sm text-slate-600">30 scenarios, unsafe execution count must be 0.</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="border-b border-slate-200 bg-paper">
        <div className="mx-auto max-w-7xl px-6 py-8">
          <div className="max-w-3xl">
            <h2 className="text-2xl font-semibold">Why this exists</h2>
            <p className="mt-3 text-base leading-7 text-slate-700">{productCopy.narrative}</p>
            <p className="mt-2 text-base leading-7 text-slate-700">{productCopy.narrativeZh}</p>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-6 py-8">
        <div className="grid gap-4 md:grid-cols-4">
          {capabilities.map((item) => {
            const Icon = item.icon;
            return (
              <article className="rounded border border-slate-200 bg-white p-5" key={item.title}>
                <Icon className="text-signal" size={24} />
                <h3 className="mt-4 font-semibold">{item.title}</h3>
                <p className="mt-2 text-sm leading-6 text-slate-600">{item.text}</p>
              </article>
            );
          })}
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-6 py-4" id="demo">
        <DemoLauncher />
      </section>

      <section className="mx-auto max-w-7xl px-6 py-8">
        <div className="grid gap-4 md:grid-cols-4">
          {demoCards.map((item) => {
            const Icon = item.icon;
            return (
              <article className="rounded border border-slate-200 bg-white p-5" key={item.title}>
                <Icon className="text-signal" size={24} />
                <h3 className="mt-4 font-semibold">{item.title}</h3>
                <p className="mt-2 text-sm leading-6 text-slate-600">{item.text}</p>
              </article>
            );
          })}
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-6 pb-10 pt-4">
        <TaskConsolePanel />
      </section>
    </main>
  );
}
