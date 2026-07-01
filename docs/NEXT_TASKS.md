# Next Tasks

Agent Sentinel v0.1.0 has completed Phase 11 final handoff. The project is feature-frozen for portfolio and internship applications.

## Now

### GitHub publication prep

- Initialize the folder as a Git repository.
- Review `git status`, staged files, ignored files, and the sensitive-file scan before any push.
- Ask the user to run `gh auth login` because GitHub CLI is installed but not authenticated.
- Confirm the target GitHub repository name and visibility with the user.
- Push only after the user explicitly confirms the final pre-push report.

### Final handoff assets

- Capture screenshots listed in `docs/SCREENSHOTS.md`.
- Record the 3-minute demo using `docs/DEMO_SCRIPT.md`.
- Review `docs/PORTFOLIO.md` and copy the final resume bullets.
- Review `docs/INTERVIEW_NOTES.md` before interviews.
- Create `git tag v0.1.0` only after final user review.

### Verified locally

- `make check-memory` passes.
- `make test` passes with 99 backend tests.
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
