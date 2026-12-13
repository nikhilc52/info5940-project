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
- Review dependency lock changes; the GitHub Actions workflow runs the pinned `pip-audit` dependency vulnerability check.

## Automated Test Coverage and Limits

- `uv run pytest tests/security` exercises foreign Host/Origin rejection, CORS absence, body and schema limits, unknown/expired sessions, the agent lock, and loopback single-worker launch settings.
- `tests/unit3/test_tool_registry.py` covers invalid or unregistered tool calls and bounded/sanitized dispatch failures.
- `tests/unit3/test_ollama_client.py` covers provider-error credential redaction and bounded error details.
- `tests/unit4/test_web_boundary.py` covers selected HTTP/session security boundaries, including security headers, disabled API documentation, missing-session rejection, and foreign-Origin rejection.
- `tests/integration/test_web_workflows.py` checks bounded agent failures and that the quiz response and scored result do not expose the answer key.
- No dedicated prompt-injection test, repository secret scanner, browser DOM security test, or penetration-test suite is present. The automated checks do not replace those absent test types or a manual browser review.

The user reports that all documented manual/browser security checks passed; this is recorded separately from automated test results. Per-check evidence was not supplied for this run.
