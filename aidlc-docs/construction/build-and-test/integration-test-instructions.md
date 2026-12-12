# Integration Test Instructions

## Purpose

Verify the typed integration from Unit 1 data/source contracts through Unit 2 deterministic planning and Unit 3 orchestration, plus Unit 4 FastAPI session and browser boundaries.

## Automated Checks

The repository has no dedicated `tests/integration` directory. Run the full existing suite with `uv run pytest`; inspect the test names and results to distinguish cross-module coverage from isolated unit coverage. The suite does not replace end-to-end browser validation of Unit 4.

## Manual Unit 4 Smoke Scenarios

Run one shell at a time with a configured `.env`:

```powershell
uv run --env-file .env python -m aidvisor.ui.class_roster_demo
```

Then repeat with `uv run --env-file .env python -m aidvisor.ui.programs_of_study_demo` after stopping the first process.

For each shell, verify page load and static assets, hosted-processing disclosure, session creation, a simple catalog lookup with citations, a multi-turn follow-up, quiz rendering/submission without key disclosure, reset behavior, collapsed source details, and visible bounded error behavior. Verify the transcript/composer layout and that no activity panel appears. Do not use real student data.

The repository currently has no automated Unit 4 end-to-end integration tests. The user reports that all manual scenarios above passed. These user-reported outcomes are recorded separately from automated test counts; per-scenario evidence was not supplied for this run.
