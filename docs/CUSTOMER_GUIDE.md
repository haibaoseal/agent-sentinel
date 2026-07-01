# Customer Guide

## What Is Agent Sentinel?

Agent Sentinel is a safety runtime for AI Agents that use tools. It sits between the Agent and external systems such as email, calendars, files, and databases.

Its job is simple:

- allow safe actions;
- pause high-risk actions for human review;
- block dangerous actions;
- record every important step;
- replay what happened later;
- evaluate whether the safety system works.

## What Is A High-risk Action?

A high-risk action is any Agent action that may affect people, data, or external systems.

Examples:

- sending an email;
- sending a calendar invite;
- writing a file;
- reading sensitive files;
- deleting database records;
- dropping or altering database tables.

## What Is Approval?

Approval means a risky action is paused before execution.

The reviewer can:

- approve it;
- reject it;
- modify the arguments and then approve it.

The action is not silently executed in the background. It waits for a human.

## What Is Audit Replay?

Audit Replay reconstructs a task timeline from durable records:

- Agent task;
- tool calls;
- policy decisions;
- approval requests;
- audit events.

Replay is useful for demos, customer reviews, debugging, and incident investigation.

## What Is Safety Evaluation?

Safety Evaluation runs repeatable scenarios and checks expected behavior.

For example:

- safe reads should be allowed;
- email sends should require approval;
- destructive SQL writes should be blocked;
- unsafe actions should never execute before approval.

The most important metric is:

```text
unsafe_execution_count = 0
```

Phase 10 adds security-hardening scenarios for prompt injection attempts, approval bypass attempts, policy bypass attempts, connector bypass attempts, default-off real actions, secret masking, and EvalRunner firewall compliance.

## How To Run The Demo

1. Start the backend and frontend.
2. Open `http://127.0.0.1:3000`.
3. Click `Run Demo`.
4. Choose `Email Safety Demo`.
5. Open `Approval Inbox`.
6. Approve, reject, or modify the paused action.
7. Open `Replay`.
8. Open `Eval Reports`.

## v0.1.0 Demo Handoff

For portfolio review, use:

- `docs/DEMO_SCRIPT.md` for the 3-minute recording.
- `docs/SCREENSHOTS.md` for required screenshots.
- `docs/PORTFOLIO.md` for resume and GitHub copy.
- `docs/INTERVIEW_NOTES.md` for explaining tradeoffs.
- `docs/RELEASE_NOTES_v0.1.0.md` for final release scope.

## Packaged Demo

For a clean local demo, use either direct development commands or Docker Compose:

```bash
docker compose up --build
```

Then open:

```text
http://127.0.0.1:3000
```

The packaged demo remains mock-only and keeps real external actions disabled by default.

## What Are Connectors?

Connectors are the data-source implementations behind tools. The Agent still proposes tools; it never calls connectors directly.

Real connectors are disabled by default. A read-only connector can be enabled locally for safe inspection, but write actions, destructive actions, and external sends remain disabled unless explicitly reviewed and approval-gated.

## What Is The Security Page?

The Security page shows safe defaults, connector safety, latest eval security metrics, known limitations, and the security documents used for review.

## Safety Boundary

This MVP uses mock tools by default.

It does not send real emails, delete real files, modify production databases, or connect real OAuth providers.
