# Build and Test Summary

## Current Results

Remeasured with the full seeded suite and branch coverage on 2026-12-14 during the final cross-document review after the UI, tool-call, and plan-validation reconciliation:

| Check | Result |
|---|---|
| Full automated suite | **174 passed, 0 failed**, including all 4 Chromium browser tests |
| Unit 1 | **88.66% line / 70.56% branch — pass** |
| Unit 2 | **91.99% line / 76.04% branch — pass** |
| Unit 3 | **84.95% line / 71.85% branch — pass** |
| Coverage gate | **Pass**; minimum 80% line and 70% branch for each unit |

Commands used:

```powershell
uv run pytest --hypothesis-seed=20261212 --cov=shared_contracts_and_public_data_foundations --cov=aidvisor.planning --cov=aidvisor.agent --cov-branch --cov-report=term --cov-report=json:.coverage-report.json
uv run python scripts/check_coverage.py .coverage-report.json
uv build
```

## Scope and Limits

- The coverage numbers above apply to Units 1–3. Unit 4 has no approved numeric coverage target.
- The full suite includes 4 real Chromium browser tests, 5 request-level and cross-layer integration tests, 4 HTTP security tests, and 1 local ASGI performance measurement, alongside the existing unit tests. The performance test records latency without a pass/fail threshold.
- Unit 3 now returns a fixed Cornell College Academic Advising link for known unsupported or official-decision requests. Six focused examples cover five handoff categories and an ordinary supported requirement question; no hosted model call is needed for the fixed handoff. The browser suite also checks that the URL renders as a clickable link in both page shells.
- Automated tests use synthetic data and mocked model/source responses so CI remains deterministic and inexpensive. The browser suite checks both real page shells with a fake agent. Live-model checks are limited to separate, targeted manual runs because each call consumes the project's limited API budget and model outputs can vary. The automated suite does not establish live-model answer quality; live public-source retrieval, hosted-model timing, and penetration testing were not measured in this run.
- Documented manual browser and hosted-model smoke tests check expected behavior and were reported as passing by the user. No per-scenario evidence or elapsed-time measurements were supplied, so these reports are separate from the automated results above and do not establish model-quality rates.
- Package build and the coverage gate passed on 2026-12-14. Locked dependency sync and `pip-audit` passed in the earlier Playwright run; they were not repeated for this source-only change. The local project package is skipped by pip-audit because it is not published on PyPI.
- The README launcher modules resolve to the current FastAPI demo entry points. The automated Chromium workflows exercised both page shells against an isolated local server. A live Ollama Cloud session was not rerun in this review, so the browser results do not establish hosted inference quality.

## Extension Compliance

### Security Baseline — Limited Prototype Scope

| Rule | Status | Rationale |
|---|---|---|
| SECURITY-01 | N/A | Student/session data is memory-only; the local snapshot contains public course/catalog information, not student records. |
| SECURITY-02 | N/A | No load balancer, API gateway, or CDN handles external traffic. |
| SECURITY-03 | N/A | This is a local prototype, not a deployed shared service; application code does not log student content, tokens, or model output. |
| SECURITY-04 | Compliant | Unit 4 HTTP smoke test verifies CSP, HSTS, nosniff, frame, and referrer headers. |
| SECURITY-05 | Compliant | Pydantic schemas and pre-parse body bounds are present; malformed and oversized inputs receive bounded errors. |
| SECURITY-06 | N/A | No cloud IAM roles or application permission policies are defined. |
| SECURITY-07 | Compliant | The demo binds to loopback; no cloud firewall or subnet rules are configured. |
| SECURITY-08 | Compliant | Session-bound routes validate opaque per-tab tokens; session creation is intentionally public and creates no existing resource access. |
| SECURITY-09 | Compliant | API docs are disabled, directory listing is not enabled, and top-level failures are generic. |
| SECURITY-10 | Compliant | Dependencies and CI actions are pinned; pip-audit found no known dependency vulnerabilities after the lxml fix. The local package was skipped because it is not on PyPI. |
| SECURITY-11 | Compliant | The service is loopback-only; body limits, origin checks, and request admission address local misuse cases. |
| SECURITY-12 | N/A | The student UI has no user login; the developer API key is server-side and excluded from source control. |
| SECURITY-13 | Compliant | Untrusted HTTP input is schema-validated, dependencies are locked with hashes, and the UI loads no remote scripts. |
| SECURITY-14 | N/A | No deployed service or centralized monitoring/alerting system exists for this local prototype. |
| SECURITY-15 | Compliant | Generic top-level errors, fail-closed session checks, and async lock cleanup cover request failure paths. |

### Property-Based Testing — Partial Enforcement

| Rule | Status | Rationale |
|---|---|---|
| PBT-02 | N/A | No inverse or round-trip transformation was introduced in Unit 4. |
| PBT-03 | Compliant | Generated-token tests cover session isolation, expiry, and clear invariants. |
| PBT-07 | Compliant | The reusable token strategy generates valid 32-byte opaque tokens in base64url form. |
| PBT-08 | Compliant | Hypothesis shrinking remains enabled; local and CI runs use a fixed seed. |
| PBT-09 | Compliant | The existing exact-pinned Hypothesis dependency is reused. |

PBT-06 stateful model testing is applicable to session state but is advisory under the selected partial enforcement mode. The current tests check generated invariants rather than random command sequences against a separate reference model.

## Generated Instructions and Workflow

- `build-instructions.md`
- `unit-test-instructions.md`
- `integration-test-instructions.md`
- `performance-test-instructions.md`
- `security-test-instructions.md`
- `.github/workflows/build-and-test.yml`
- `scripts/check_coverage.py`
