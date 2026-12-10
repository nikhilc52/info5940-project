# NFR Requirements Plan: Shared Contracts and Public Data Foundations

## Scope

Establish Unit 1 quality requirements and technology decisions using the approved project requirements and technical environment, and the approved Unit 1 Functional Design. Focus on source-call performance and rate handling, validation workload, catalog candidate processing/review, security boundaries, maintainability, and selective property-based testing.

## Plan

- [x] Read approved Unit 1 Functional Design, project requirements, technical environment, execution plan, and Unit 1 boundaries.
- [x] Confirm applicable extensions: limited prototype Security Baseline applies; Resiliency Baseline is disabled; partial PBT applies selectively.
- [x] Reuse established project-wide NFR targets and approved technologies where already specified.
- [x] Draft focused questions for unresolved source-call policy and PBT framework approval.
- [x] Resolve answers and ambiguities. The team selected one bounded retry for transient connection errors, HTTP 429 (respecting `Retry-After`), and HTTP 5xx; the team also approved Hypothesis as a development dependency. “Respect web scraping policies” is applied as a constraint to obey source terms and access guidance, published rate limits, and retry directives; do not bypass restrictions or continue requests where access is disallowed.
- [x] Define Unit 1 performance, source availability/failure disclosure, bounded resource use, maintainability, and verification requirements without weakening project-wide targets.
- [x] Select Hypothesis as the PBT framework and document its approved development-dependency path.
- [x] Validate extension compliance, consistency with Unit 1 Functional Design and project requirements, and Markdown content.
- [x] Generate `nfr-requirements.md` and `tech-stack-decisions.md`.
- [x] Present NFR Requirements artifacts for explicit review and approval before NFR Design; explicitly approved by the team on 2026-12-10.

## Clarification Gate

Answers are recorded in [shared-contracts-and-public-data-foundations-nfr-requirements-questions.md](shared-contracts-and-public-data-foundations-nfr-requirements-questions.md). Both selections are clear and mutually consistent.

## Extension Compliance

- **Security Baseline (limited prototype scope):** Applicable to public endpoint allow-listing, bounded inputs/responses, HTTPS, untrusted source content, and fail-safe handling. No student data enters this unit.
- **Resiliency Baseline:** N/A; disabled by team decision.
- **Property-Based Testing (partial):** PBT-09 framework selection applies because Functional Design records PBT-03 properties for downstream testing. PBT-07 and PBT-08 apply if property-based tests are selected. Use PBT selectively where example-based tests are difficult; resolve test style uncertainty before test implementation.
