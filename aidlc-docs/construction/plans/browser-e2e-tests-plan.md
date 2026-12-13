# Browser End-to-End Test Plan

## Scope

Exercise the real FastAPI pages in headless Chromium while replacing the hosted agent with a synthetic in-process fake. Cover both shells, session and transcript behavior, citations, quiz submission, reset, and bounded errors. No Ollama credential or external source call is needed.

## Steps

- [x] Inspect the current UI, FastAPI composition, test conventions, CI workflow, and browser tooling.
- [x] Add a pinned browser-testing dependency and lock it.
- [x] Add browser tests with a fake agent and live loopback FastAPI server.
- [x] Install the matching browser binary and run the browser tests locally.
- [x] Run the full suite and coverage gate; integrate browser setup into CI.
- [x] Update current test instructions, technical environment, summary, state, and audit records.
- [x] Validate changed content and whitespace.

## Applicability

Security Baseline applies to safe loopback serving, synthetic test data, and no credential use. Property-Based Testing is N/A to these concrete browser flows; the existing seeded tests continue. Resiliency Baseline is disabled.
