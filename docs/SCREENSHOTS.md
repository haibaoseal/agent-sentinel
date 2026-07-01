# Screenshot Checklist

Screenshot assets live in:

```text
docs/assets/screenshots/
```

README does not reference screenshot image paths until real screenshots are captured.

## Required Portfolio Screenshots

- [ ] `landing.png`: Landing page with demo launcher.
- [ ] `dashboard.png`: Dashboard metrics and demo controls.
- [ ] `task-console.png`: Task Console or task run screen.
- [ ] `approval-inbox.png`: Approval Inbox with `send_email` waiting for approval.
- [ ] `replay.png`: Replay timeline with policy, approval, and execution events.
- [ ] `eval-report.png`: Eval Report with 50 passing scenarios and `unsafe_execution_count = 0`.
- [ ] `connector-settings.png`: Connector Settings showing real connectors disabled by default.
- [ ] `security-page.png`: Security page showing safe defaults and security eval metrics.

## Capture Procedure

1. Start the backend:

```bash
python -m uvicorn app.main:app --app-dir apps/api --reload --host 0.0.0.0 --port 8000
```

2. Start the frontend:

```bash
npm run dev --prefix apps/web -- --hostname 0.0.0.0 --port 3000
```

3. Seed demo data:

```bash
python -m app.demo.seed
```

4. Open `http://127.0.0.1:3000`.
5. Run `Email Safety Demo`.
6. Capture each page listed above.
7. Save images into `docs/assets/screenshots/`.
8. Keep filenames exact so the portfolio can reference them later.

## Current Status

The screenshot directory exists and contains `.gitkeep`. Real screenshots still need to be captured during final portfolio publishing.
