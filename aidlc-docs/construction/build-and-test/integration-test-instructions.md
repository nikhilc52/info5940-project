# Integration Test Instructions

## Purpose

Verify the typed integration from Unit 1 data/source contracts through Unit 2 deterministic planning and Unit 3 orchestration, plus Unit 4 FastAPI session and browser boundaries.

## Automated Checks

Run `uv run pytest tests/integration`. The suite uses synthetic data, a fake agent, and in-process ASGI transport. It checks both UI shells and static asset responses, session lifecycle and multi-turn context, bounded agent failures, quiz creation, hidden answer keys, scoring, and invalid submissions. A separate cross-layer test checks typed source results and citation provenance through fixed-tool dispatch into deterministic plan validation. `uv run pytest` also includes these checks. Mocked model responses keep CI deterministic and inexpensive; live-model calls consume the project's limited API budget and can vary between runs. These tests do not establish live-model answer quality or cover browser rendering and live public-source retrieval.

## Automated Browser Workflows

After `uv sync --locked`, run `uv run playwright install chromium` once, then `uv run pytest tests/browser`. These tests launch real headless Chromium against the local FastAPI server with a synthetic in-process agent. They check both shells, hosted-processing disclosure, chat and follow-up rendering, collapsed citations, bounded errors, session reset, quiz rendering/submission, and hidden answer keys. They require no Ollama key and make no hosted-model or public-source calls. The full pytest suite and CI run them after Chromium setup. This verifies browser and application wiring, not live-model answer quality.

## Manual Unit 4 Smoke Scenarios

Run one shell at a time with a configured `.env`:

```powershell
uv run --env-file .env python -m aidvisor.ui.class_roster_demo
```

Then repeat with `uv run --env-file .env python -m aidvisor.ui.programs_of_study_demo` after stopping the first process.

For each shell, verify page load and static assets, hosted-processing disclosure, session creation, a simple catalog lookup with citations, a multi-turn follow-up, quiz rendering/submission without key disclosure, reset behavior, collapsed source details, and visible bounded error behavior. Verify the transcript/composer layout and that no activity panel appears. Do not use real student data.

The automated browser suite uses fixed synthetic responses. The documented manual scenarios check expected live-model behavior, and the user reports they passed. These outcomes remain separate from automated results; per-scenario evidence and model-quality scores were not supplied for that run.
