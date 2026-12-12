# Security Test Instructions

## Scope

Verify the local FastAPI boundary against the approved limited Security Baseline and Unit 4 NFR Design. This prototype is loopback-only and is not approved for public deployment.

## Checks

- Confirm Uvicorn binds to `127.0.0.1` with one worker.
- Confirm state-changing requests reject foreign Host/Origin values and CORS is disabled.
- Confirm request bodies are bounded before JSON parsing and Pydantic schemas bound fields and arrays.
- Confirm unknown/expired session tokens fail safely and one process-wide lock prevents concurrent agent calls.
- Confirm HTML responses carry the approved CSP, HSTS, nosniff, frame, and referrer headers; docs/OpenAPI and directory listing are unavailable.
- Confirm browser rendering uses safe text/DOM construction and citations are restricted to approved source hosts.
- Confirm logs and error responses do not expose session tokens, student content, model output, stack traces, paths, or exception details.
- Inspect dependency lock changes and run an approved vulnerability scanner when one is available; no scanner is configured in this project currently.

The automated Python suite is not a penetration test. The user reports that all documented manual/browser security checks passed; this is recorded separately from automated test results. Per-check evidence was not supplied for this run.
