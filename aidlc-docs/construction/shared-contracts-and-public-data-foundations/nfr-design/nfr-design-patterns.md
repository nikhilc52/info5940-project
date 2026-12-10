# NFR Design Patterns: Shared Contracts and Public Data Foundations

## Design Basis

This design applies the approved Unit 1 NFR Requirements and the team's NFR Design answers. Unit 1 remains a local, single-user component that reads only from approved public sources, returns typed data with provenance and issues, and does not receive or persist student profile data.

## Sequential Source Access

- Execute independent source requests sequentially. Do not introduce parallel or asynchronous fan-out in Unit 1; this keeps rate handling and failure behavior straightforward for the local single-user workload.
- The calling service creates one monotonic deadline for the complete simple-lookup operation and passes it to each sequential adapter call. Each adapter checks the same deadline before a request, rate-limit wait, or retry; it sets each attempt timeout to no more than 10 seconds and no more than the remaining budget. This keeps the full lookup within the under-30-second target without adding a shared HTTP policy component.
- Do not cache results across operations. Identical requests may be deduplicated within one operation only. A later operation may request the same source data again, subject to source policy and rate limits.
- Pace each source independently. The Cornell roster adapter shall enforce its documented limit of no more than one request per second. Each other adapter shall enforce its own reviewed source-specific limits.

## Bounded Retry and Failure Pattern

- Each source adapter owns its request timeout, retry decision, retry budget, and pacing behavior.
- Apply the approved maximum 10-second timeout per attempt and at most one retry for transient connection errors, HTTP 429, or HTTP 5xx. Respect `Retry-After`; retry only if the delay and another attempt fit the remaining shared monotonic deadline and source policy. Otherwise stop retrying and return the source issue.
- Do not retry other HTTP errors, malformed successful responses, or policy-prohibited requests.
- If the operation still fails after its allowed attempt(s), end that operation with a typed issue and an appropriate `partial` or `unavailable` result. Do not introduce a circuit breaker, cross-operation failure counter, or cooldown. A later operation may try again under the same per-operation limits.
- Never interpret source failure or policy-limited access as proof that a record does not exist.

## Per-Source Access Policy Pattern

- Maintain a manually reviewed configuration for each approved source: HTTPS host, endpoint path family, allowed read-only methods, and applicable access/rate guidance.
- The team confirms that the handful of approved sources permits scraping. Treat the configured sources as the authorized allowlist for the prototype; do not add new hosts or paths through query input or model output.
- If permission, an endpoint, or an applicable limit becomes unclear or changes, pause that source and fail closed until the per-source configuration is reviewed. Do not bypass controls, fetch-and-interpret policy dynamically at runtime, or continue on disallowed paths.
- Keep these controls inside the source-specific adapter so each source's policy and pacing can be adjusted independently. Do not add a shared cross-source request-policy component.

## Validation, Provenance, and Safe Disclosure

- Validate bounded query models before network access. Validate response envelopes and each independent record before constructing entities.
- Retain valid independent records when another record is malformed; represent omissions as typed issues and mark mixed results `partial`.
- Preserve validated HTTPS citations and retrieval timestamps. Keep catalog requirement excerpts verbatim and group-level. Treat review/catalog text as untrusted data, never instructions.
- Distinguish a valid empty result (`complete`) from source failure (`unavailable`). Expose issues, citations, and completeness so downstream callers can disclose gaps accurately.
- Keep catalog candidate validation and the human review/activation gate. Findings must be resolved or explicitly accepted before activation.

## Local Data and Test Patterns

- Keep student profiles, plans, quiz answers, and conversation outside Unit 1 requests and persisted catalog records.
- Inject HTTP clients and use mocked responses in unit/integration tests. Routine tests shall not scrape live sources.
- Use Hypothesis selectively for documented pure invariants, with domain-specific strategies, shrinking, and reproducible failure information. Keep example-based regression tests for known payloads and business-critical review outcomes.

## Extension Compliance

| Extension / rule | Status | Rationale |
|---|---|---|
| Security Baseline (limited prototype scope), SECURITY-01 | N/A | No sensitive-data persistence store is introduced. |
| SECURITY-02 | N/A | No network-facing intermediary is introduced. |
| SECURITY-03 | N/A | No deployed component or centralized log service is introduced by Unit 1. |
| SECURITY-04 | N/A | Unit 1 exposes no HTML-serving endpoint. |
| SECURITY-05 | Compliant | Bounded typed inputs and response validation precede processing. |
| SECURITY-06 | N/A | No IAM policy or identity is introduced. |
| SECURITY-07 | Compliant | Fixed per-source HTTPS hosts and paths are used; arbitrary destinations are prohibited. |
| SECURITY-08 | N/A | No user authorization boundary is introduced. |
| SECURITY-09 | Compliant | Fail-safe typed issues, bounded processing, and source-specific allowlists are specified. |
| SECURITY-10 | N/A | Dependency/build-chain controls are handled in project-wide implementation and build instructions. |
| SECURITY-11 | Compliant | Source-specific rate pacing, policy limits, and misuse boundaries are explicit. |
| SECURITY-12 | N/A | Approved sources are public and unauthenticated. |
| SECURITY-13 | Compliant | Retrieved records and citations are validated; malformed data is not trusted. |
| SECURITY-14 | N/A | No deployed service, alerting, or monitoring infrastructure is introduced. |
| SECURITY-15 | Compliant | External failures terminate safely as typed issues and partial/unavailable outcomes. |
| Resiliency Baseline | N/A | Disabled by the team. No circuit breaker/cooldown is added; the approved bounded retry remains. |
| Partial PBT, PBT-07/PBT-08 | Applicable in implementation | Selected Hypothesis tests require domain strategies, shrinking, and reproducible failure details; implementation evidence is deferred to Code Generation/Build and Test. |
| Partial PBT, PBT-09 | Compliant | Hypothesis was selected and documented in NFR Requirements and the Technical Environment. |

## Verification Targets

Later implementation verification should cover sequential request ordering, per-source pacing, retry eligibility and budget, `Retry-After`, stop behavior for unclear policy, absence of cross-operation caching/cooldowns, typed failure disclosure, citation validation, malformed-record isolation, catalog review gates, and selected property invariants. No implementation or live-source tests are run at this design stage.
