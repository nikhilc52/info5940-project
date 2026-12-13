# Automated Quality Tests Plan

## Scope

Add deterministic request-level integration and security tests for the local FastAPI app, plus a local-only performance measurement. Use synthetic fixtures and a fake agent. Keep hosted-model and public-source timing outside CI.

## Steps

- [x] Inspect the current procedures, web contracts, test patterns, and CI command.
- [x] Add integration tests for sessions, multi-turn context, quiz scoring, and bounded failures.
- [x] Add security tests for request limits, origin/host checks, session rejection, and response disclosure.
- [x] Add a local performance measurement with recorded latency statistics and no hosted calls.
- [x] Update test instructions and workflow records to match actual coverage and commands.
- [x] Run focused and full pytest suites, then review the diff and check whitespace.

## Applicability

Security Baseline: applicable to HTTP boundaries and disclosure checks. Property-Based Testing: existing framework remains enabled; these request scenarios are concrete examples. Resiliency Baseline: disabled in project state.
