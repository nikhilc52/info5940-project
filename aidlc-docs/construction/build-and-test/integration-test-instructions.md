# Integration Test Instructions

## Purpose

Verify the typed integration from Unit 1 data/source contracts through Unit 2 deterministic planning and Unit 3 orchestration, plus Unit 4 FastAPI session and browser boundaries.

## Automated Checks

Run `uv run pytest tests/integration`. The suite uses synthetic data, a fake agent, and in-process ASGI transport. It checks both UI shells and static asset responses, session lifecycle and multi-turn context, bounded agent failures, quiz creation, hidden answer keys, scoring, and invalid submissions. A separate cross-layer test checks typed source results and citation provenance through fixed-tool dispatch into deterministic plan validation. `uv run pytest` also includes these checks. This does not cover browser rendering, live public-source retrieval, or hosted-model behavior.

## Manual Unit 4 Smoke Scenarios

Run one shell at a time with a configured `.env`:

```powershell
uv run --env-file .env python -m aidvisor.ui.class_roster_demo
```

Then repeat with `uv run --env-file .env python -m aidvisor.ui.programs_of_study_demo` after stopping the first process.

For each shell, verify page load and static assets, hosted-processing disclosure, session creation, a simple catalog lookup with citations, a multi-turn follow-up, quiz rendering/submission without key disclosure, reset behavior, collapsed source details, and visible bounded error behavior. Verify the transcript/composer layout and that no activity panel appears. Do not use real student data.

The repository still has no automated browser end-to-end test. The user reports that the manual scenarios above passed; these outcomes remain separate from automated results, and per-scenario evidence was not supplied for that run.
