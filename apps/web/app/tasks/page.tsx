import Link from "next/link";

import { TaskConsolePanel } from "@/components/TaskConsolePanel";

export default function TasksPage() {
  return (
    <main className="min-h-screen bg-paper text-ink">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-5">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide text-signal">Agent Sentinel</p>
            <h1 className="mt-1 text-3xl font-semibold">Task Console</h1>
          </div>
          <nav className="flex flex-wrap gap-3 text-sm font-semibold text-slate-700">
            <Link className="hover:text-signal" href="/">
              Home
            </Link>
            <Link className="hover:text-signal" href="/dashboard">
              Dashboard
            </Link>
            <Link className="hover:text-signal" href="/approvals">
              Approvals
            </Link>
            <Link className="hover:text-signal" href="/evals">
              Evals
            </Link>
          </nav>
        </div>
      </header>
      <section className="mx-auto max-w-7xl px-6 py-6">
        <TaskConsolePanel />
      </section>
    </main>
  );
}
