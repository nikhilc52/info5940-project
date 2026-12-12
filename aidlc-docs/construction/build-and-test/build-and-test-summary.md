# Build and Test Summary

## Results

| Check | Result |
|---|---|
| Locked dependency sync | Passed with `uv sync --locked` |
| Package build | Passed; source archive and wheel created under `dist/` |
| Automated tests | 148 passed, 0 failed (`python -m pytest --hypothesis-seed=20261212` with branch coverage) |
| Unit 4 tests | 5 passed; session invariants and FastAPI security boundary covered |
| Unit 1 coverage | **88.66% line / 70.56% branch — meets target** |
| Unit 2 coverage | **92.21% line / 76.29% branch — meets target** |
| Unit 3 coverage | **84.68% line / 70.69% branch — meets target** |
| Dependency audit | Passed; no known vulnerabilities in scanned dependencies |
| GitHub Actions workflow | **Passed (user-reported successful run)** |
| Whitespace check | Passed with `git diff --check` |
| Manual browser, hosted-model, security, and timing checks | **Passed (user-reported completion)** |
| Automated load testing | Not required; Technical Environment specifies no load testing for a single-user local app |

The dependency audit initially reported `lxml 6.0.2` as vulnerable (fixed version `6.1.0`). The direct dependency and lockfile were updated to `lxml 6.1.0`; the subsequent audit found no known vulnerabilities. The local project package itself was skipped by pip-audit because it is not published on PyPI.

## Build Artifacts

- `dist/info5940_course_aidvisor_foundations-0.1.0.tar.gz`
- `dist/info5940_course_aidvisor_foundations-0.1.0-py3-none-any.whl`

## Test Coverage and Limits

- The expanded full suite passed: 148 tests, 0 failures. New Unit 3 tests cover successful and rejected quiz generation, retrieval/composition paths, source metadata extraction, quick-lookup synthesis and fallbacks, and full-plan validation/recovery behavior.
- New `tests/unit4/test_sessions.py` uses generated 256-bit base64url tokens to check session isolation, idle expiry, and clear behavior with shrinking enabled and deterministic generation.
- New `tests/unit4/test_web_boundary.py` checks required HTML security headers, disabled docs/OpenAPI, missing-session rejection, and foreign-Origin rejection through an ASGI transport without making hosted model calls.
- Hosted-agent chat and quiz flows have no automated end-to-end test. The user reports completing all documented manual checks, including browser/live-model workflows, security checks, and manual timing checks, with all checks passing. No per-check evidence or elapsed-time measurements were supplied, so these are recorded as user-reported results rather than independently verified results.
- Approved deterministic-code targets are at least 80% line and 70% branch coverage for Units 1–3. All three units meet target: Unit 1 88.66% / 70.56%; Unit 2 92.21% / 76.29%; Unit 3 84.68% / 70.69%. The coverage checker passes.
- `pytest-cov` is pinned in the development dependencies. `scripts/check_coverage.py` and the GitHub Actions workflow enforce each unit's line/branch targets.

## Integration, Performance, and Security

- No dedicated integration-test directory or automated load-test harness exists. Full-suite tests exercise cross-module contracts. The user reports that the documented browser smoke scenarios and manual timing checks passed; these were not independently rerun for this update.
- The user reports that the GitHub Actions workflow successfully ran. Its configured gates are locked dependency sync, the seeded full suite and coverage gate, package build, and pinned pip-audit.
- Automated load testing was deemed unnecessary by the approved [Technical Environment](../../inception/requirements/technical-environment.md), which states that the app serves one local user. Manual timing checks were reported as passing above.
- `pip-audit` reported no known vulnerabilities after the lxml update.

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

## Overall Status

- **Build:** Passed
- **Automated tests:** Passed (148/148)
- **Coverage:** Passed for all approved targets — Unit 1 88.66% line / 70.56% branch; Unit 2 92.21% / 76.29%; Unit 3 84.68% / 70.69%
- **Manual checks:** User reports all documented browser/hosted-model, security, and timing checks passed; details are recorded as user-reported
- **Dependency audit:** Passed after upgrading `lxml` to `6.1.0`
- **Operations:** Not started, per the user's explicit instruction

## Generated Instructions and Workflow

- `build-instructions.md`
- `unit-test-instructions.md`
- `integration-test-instructions.md`
- `performance-test-instructions.md`
- `security-test-instructions.md`
- `.github/workflows/build-and-test.yml`
- `scripts/check_coverage.py`

## Retrospective Conformance Verification — 2026-12-12

- `uv sync --locked`: passed during this review.
- `uv build`: passed during this review; both source archive and wheel were produced.
- Seeded full suite with branch coverage: 148 passed; `scripts/check_coverage.py` passed all Unit 1–3 thresholds at 88.66% / 70.56%, 92.21% / 76.29%, and 84.68% / 70.69% line / branch coverage.
- Local server smoke check: both FastAPI demo shells returned their expected page and the shared JavaScript asset. A non-credential placeholder satisfied the startup-only key check; no hosted-model request was made.
- README verification rerun on 2026-12-12: 148 tests passed with the documented seeded pytest command; the coverage checker passed all three unit thresholds; `uv build` created the source archive and wheel.
- Live Ollama interaction and user-reported browser/security/timing checks were not independently repeated in this review. Their earlier statuses remain labeled user-reported above.
