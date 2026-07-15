# Next Tasks

Agent Sentinel v0.1.0 has completed Phase 11 final handoff. The project is feature-frozen for portfolio and internship applications.

## Now

### GitHub publication

- Published repository: https://github.com/haibaoseal/agent-sentinel
- Default branch: `main`.
- Visibility: public.
- Keep real credentials and local generated data out of Git.

### Final handoff assets

- Capture screenshots listed in `docs/SCREENSHOTS.md`.
- Record the 3-minute demo using `docs/DEMO_SCRIPT.md`.
- Review `docs/PORTFOLIO.md` and copy the final resume bullets.
- Review `docs/INTERVIEW_NOTES.md` before interviews.
- Create `git tag v0.1.0` only after final user review.
- Optionally create a GitHub release after screenshots and the demo video are ready.

### Verified locally

- `make check-memory` passes.
- `make test` passes with 99 backend tests.
- Post-interview hardening backend tests pass with 102 backend tests.
- `make eval` passes 50/50 scenarios with `unsafe_execution_count = 0`.
- `make demo-seed` passes.
- `make demo-reset` passes.
- `make lint` passes.
- `make final-check` passes.
- `docker compose up --build -d` starts API and web successfully.
- `curl http://localhost:8000/api/health/deep` returns HTTP 200.
- `curl http://localhost:3000` returns HTTP 200.

## Later

### Optional future improvements

- Add authentication and user roles.
- Add tenant isolation.
- Add production secret management.
- Add immutable external audit storage.
- Add signed replay exports.
- Add connector-specific policy rules for real systems.
- Add a governed MCP gateway or wrapper.
- Add real read-only connectors beyond GitHub.
- Add deployment automation for a hosted demo.

## Do Not Do Before Portfolio Release

- Do not enable real email sending.
- Do not enable real destructive actions.
- Do not enable real write connectors.
- Do not replace mock defaults with real external integrations.
- Do not add a new Phase 12 scope before screenshots, demo video, release tagging, and internship applications.
