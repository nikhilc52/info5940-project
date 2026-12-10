# NFR Requirements: Shared Contracts and Public Data Foundations

## Scope and Basis

These requirements apply to Unit 1's read-only retrieval from the approved Cornell Class Roster API, CU Reviews endpoints, and Cornell Programs Catalog, its validation and provenance handling, and candidate catalog review. They derive from the approved project requirements, Technical Environment, Unit 1 Functional Design, and the team's answers to the Unit 1 NFR questions. They do not expand Unit 1 into student profile processing, course-to-requirement matching, or runtime catalog mutation.

## Performance and Source Access

- **NFR-U1-01 — Lookup latency:** A simple lookup shall remain within the project target of under 30 seconds on a typical team laptop, including bounded source attempts and local processing. Source timeouts and retry delays must leave time for parsing, validation, and clear failure disclosure.
- **NFR-U1-02 — Request timeout and retry:** Each public-source HTTP attempt shall have a 10-second timeout. Permit at most one retry, and only for a transient connection error, HTTP 429, or HTTP 5xx. Do not retry other HTTP errors or malformed successful responses. Retrying must not cause the simple lookup to exceed its 30-second target; if the remaining budget or a server-provided `Retry-After` delay does not permit a retry, stop and report the source issue.
- **NFR-U1-03 — Source access policy:** Requests shall use only the approved public, read-only HTTPS hosts, endpoint paths, and methods. Follow each source's published terms, scraping/access guidance, rate limits, and server retry directives. Do not bypass access controls, rate limits, or disallowed paths. Stop requests when a source's policy prohibits the requested access. A retry is never permission to disregard a source policy.
- **NFR-U1-04 — Rate control:** Enforce each source's published rate limit. In particular, roster calls shall be paced to no more than one request per second as specified in the Technical Environment. Retries count as requests and are subject to the same limits.

## Availability and Failure Disclosure

- **NFR-U1-05 — Fail-safe results:** External request, status, timeout, and response-validation failures shall become typed source issues rather than uncaught errors or fabricated facts. Preserve valid independent records when possible and mark mixed results `partial`; mark a result `unavailable` when no usable data can be returned because of failure. A valid empty search remains a complete empty result.
- **NFR-U1-06 — No false absence:** A failed, partial, or policy-limited retrieval shall not be represented as evidence that a course, review, program, or requirement does not exist. Callers must be able to disclose source limitations and completeness status.
- **NFR-U1-07 — Catalog candidate quality:** Candidate validation shall account for every program in the retrieved undergraduate index as present, missing, duplicate, or invalid, and report uncertain requirement groups and legacy remarks. An incomplete or uncertain candidate shall not be called complete. Activation remains blocked until findings are resolved or explicitly accepted during the required lightweight human review.

## Bounded Resource Use and Data Integrity

- **NFR-U1-08 — Bounded inputs and outputs:** Validate query types, formats, lengths, filter counts, response size, record counts, nested collection sizes, and text lengths against explicit schema limits before expensive processing. Invalid queries shall fail before network access. Limits shall prevent unbounded memory and processing work while accommodating the approved source contracts.
- **NFR-U1-09 — Provenance and integrity:** Every emitted source-derived fact shall retain a validated citation with approved HTTPS host, source identity, and retrieval time. Each structured catalog requirement group shall retain its page URL and relevant verbatim excerpt. Preserve source values separately from any normalization; do not invent missing facts or silently merge duplicate catalog identities.
- **NFR-U1-10 — Untrusted content:** Review and catalog text shall remain bounded, attributed data. It shall not be interpreted as instructions or executable content. Student profiles, quiz answers, plans, and conversations shall not be sent to these public sources.

## Security and Privacy

- **NFR-U1-11 — Network boundary:** Use HTTPS with certificate verification enabled for public sources. Fixed allow-listed hosts, endpoint paths, and methods shall prevent caller-controlled destinations. Public-source requests shall remain read-only and contain only minimum lookup criteria.
- **NFR-U1-12 — Safe errors and metadata:** Source issue messages and operational metadata may identify source, safe record locator, and factual failure category, but shall not contain student content, credentials, secrets, or unbounded raw source text. Handle external-call failures explicitly and fail safely.
- **NFR-U1-13 — No sensitive persistence:** Unit 1 handles public source and catalog records only and shall not persist student data. Any future introduction of sensitive persistence requires renewed security assessment.

## Maintainability and Verification

- **NFR-U1-14 — Consistent stack:** Use Python 3.12+, Pydantic 2.12, `httpx` 0.28, and `pytest` 9.2 as established by the Technical Environment. Keep external HTTP calls injectable/mockable so tests do not depend on live public sources.
- **NFR-U1-15 — Coverage and isolation:** Deterministic code shall meet the project targets of at least 80% line and 70% branch coverage. Unit and integration tests shall mock external HTTP calls and use public-data fixtures; tests shall not require live scraping.
- **NFR-U1-16 — Selective property testing:** Use Hypothesis for selected pure parsing, filtering, and catalog coverage invariants where generated inputs add value or example-based tests are difficult. Keep example-based regression cases for known source shapes, malformed payloads, and business-critical outcomes. Use domain-specific strategies, preserve Hypothesis shrinking, and make failing examples reproducible by recording or reporting the seed and minimized example.
- **NFR-U1-17 — Dependency control:** Hypothesis is approved by the team as a development dependency alongside pytest. Pin its version in the project dependency configuration and commit the lockfile in accordance with the Technical Environment. It shall not add API keys, paid tiers, or cloud accounts.

## Extension Compliance

| Extension / rule | Status | Rationale |
|---|---|---|
| Security Baseline, limited prototype scope — SECURITY-01 | N/A | Unit 1 defines no sensitive-data persistence store. Reassess if sensitive persistence is introduced. |
| SECURITY-02 | N/A | No network-facing intermediary is introduced; calls are direct outbound reads. |
| SECURITY-03 | N/A | No deployed application component or centralized logging infrastructure is introduced by this unit. Operational issue metadata remains bounded and excludes student content and secrets. |
| SECURITY-04 | N/A | Unit 1 introduces no HTML-serving endpoint. |
| SECURITY-05 | Compliant | Bounded typed queries and payload validation are required before processing or network access. |
| SECURITY-06 | N/A | No IAM policy or identity is introduced. |
| SECURITY-07 | Compliant | Requests are restricted to fixed approved HTTPS destinations; no inbound service or unrestricted destination is introduced. |
| SECURITY-08 | N/A | No user-facing authorization boundary or identity store is introduced. |
| SECURITY-09 | Compliant | Fail-safe source issue handling is specified; no deployment configuration is added. |
| SECURITY-10 | N/A | Dependency and build-chain implementation is handled in project-wide code-generation/build instructions; Hypothesis pinning and lockfile expectations are recorded here. |
| SECURITY-11 | Compliant | Fixed destinations, source pacing, request minimization, and explicit policy compliance address misuse and abuse boundaries. |
| SECURITY-12 | N/A | Approved sources are public and unauthenticated; Unit 1 requires no credentials. |
| SECURITY-13 | Compliant | Retrieved data is validated, citations are host-checked, and malformed records are not trusted. |
| SECURITY-14 | N/A | No deployed service, alerting, or monitoring infrastructure is introduced. |
| SECURITY-15 | Compliant | External failures are explicitly handled as typed issues, partial/unavailable results, or blocked catalog activation. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Property-Based Testing, partial — PBT-09 | Compliant | Hypothesis is selected and approved as a development dependency; it supports domain strategies, shrinking, reproducibility, and pytest integration. |
| PBT-07 / PBT-08 | Applicable at test implementation | Requirements specify domain-specific generators, shrinking, and reproducibility for selected property tests; implementation evidence belongs to Code Generation/Build and Test. |
| Other partial PBT rules | N/A where not applicable | PBT-02 has no inverse/round-trip operation; stateful testing and other PBT rules are outside the selected partial scope or not specified for this unit. PBT-03 properties are identified in Functional Design and selected for later test implementation. |

## Verification Summary

Verify timeout and retry bounds with mocked HTTP responses, including connection errors, HTTP 429 with `Retry-After`, HTTP 5xx, non-retryable errors, and exhausted lookup budget. Verify rate pacing and source-policy stop behavior without live scraping. Verify typed partial/unavailable outcomes, catalog coverage accounting and review gate, request/input bounds, host allow-listing, and citation provenance using fixtures. Verify Hypothesis properties alongside example-based tests in later implementation stages. These are requirements for later verification; no implementation tests are run at this stage.
