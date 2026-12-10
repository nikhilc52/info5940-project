# Logical Components: Shared Contracts and Public Data Foundations

## Component View

Unit 1 uses separate source adapters with independently adjustable request controls. The calling service owns one monotonic deadline per simple-lookup operation and passes it to adapters as they are called sequentially. The components share domain contracts and result semantics, but there is no centralized cross-source HTTP policy service, concurrent request coordinator, or cross-operation cache.

```mermaid
flowchart TD
    Query["Typed Query and operation deadline"] --> Adapter["Selected Source Adapter"]
    Adapter --> Policy["Per-source policy, timeout, retry budget, and pacing"]
    Policy --> Source["Approved HTTPS source, read-only"]
    Source --> Parser["Source parser and record validator"]
    Parser --> Contracts["Shared typed records, citations, issues, and completeness"]
    Contracts --> Catalog["Catalog candidate validator"]
    Catalog --> Review["Lightweight human review"]
    Review --> Gate["Activation gate"]
```

### Text Alternative

The calling service creates one monotonic deadline for the complete simple lookup and passes it with each sequential typed adapter call. Each adapter validates its query and uses its own approved endpoint/access policy, timeout, retry, and pacing controls within the remaining time. It parses and validates the response and returns records with citations and typed issues. Catalog candidates continue through validation and a lightweight human review before activation.

## Logical Components and Responsibilities

| Component | Responsibility | Independence and boundaries |
|---|---|---|
| Cornell Roster Adapter | Validate course queries; call only roster HTTPS endpoints; pace requests to no more than one per second; apply timeout, one eligible retry, and lookup budget; validate roster records and citations. | Owns roster-specific endpoint/access settings and request behavior. No shared request coordinator. |
| CU Reviews Adapter | Resolve course identity and retrieve reviews from the approved `get-by-info` and `get-reviews` endpoints; apply its own timeout, retry, pacing, and text bounds; validate reviews and provenance. | Owns CU Reviews-specific policy settings. Review text remains untrusted source data. |
| Programs Catalog Adapter | Retrieve the undergraduate program index and program pages from the reviewed allowlist; apply its own timeout, retry, pacing, and response bounds; parse program and requirement records with group-level evidence. | Owns catalog-specific endpoint/access settings and retrieval behavior. |
| Source Policy Settings (per adapter) | Hold reviewed HTTPS hosts, endpoint path families, read-only methods, policy notes, rate limits, and bounds for that source. Pause the source if permission, path, or limits are unclear. | Configuration belongs to each adapter for independent adjustment; callers and model outputs cannot override it. No runtime policy scraper/evaluator. |
| Source Request Controls (per adapter) | Enforce the 10-second per-attempt timeout, at most one eligible retry, `Retry-After`, per-source pacing, and remaining under-30-second lookup budget. | Repeated independently within each adapter. No shared cross-source retry budget or circuit breaker. |
| Lookup Caller Deadline | Create one monotonic deadline at the start of the simple lookup and pass it to each adapter call in sequence. Stop starting work when the deadline expires. | Owns only the end-to-end operation budget; it does not centralize or override any source-specific request policy. |
| Source Parser and Validator (per source) | Validate response envelope and independent records, omit malformed points with issues, preserve valid points, and produce citations and retrieval times. | Source schema remains isolated; common typed contracts normalize result shape without merging source-specific parsing logic. |
| Shared Domain Contracts | Define typed queries, records, citations, issues, and `complete`/`partial`/`unavailable` source results. | Shared data definitions only; they do not perform network access or coordinate adapters. |
| Catalog Candidate Validator | Compare candidate program records with the retrieved index and report missing, duplicate, invalid, uncertain, or legacy findings. | Consumes catalog records; does not activate a candidate. |
| Lightweight Human Review and Activation Gate | Record candidate review, finding dispositions, and time; block activation while findings are unresolved and unaccepted; expose accepted uncertainty and coverage gaps. | Maintenance workflow only; runtime consumers use the active curated repository read-only. |

## Request and Result Flow

1. The calling service creates one monotonic deadline for the complete simple lookup.
2. Validate a bounded typed query before any source call.
3. Select the source-specific adapter and pass the same deadline. The adapter checks its manually reviewed policy configuration and rejects an unclear, disallowed, or out-of-allowlist request.
4. Perform source calls sequentially under that adapter's timeout, retry, and rate controls, stopping when the shared operation deadline is reached. No results are cached across operations; identical calls may be deduplicated within one operation.
5. Parse and validate each independent returned record. Return valid records, citations, retrieval times, and typed issues. A failure ends the current operation with the appropriate issue/status; no cooldown affects later operations.
6. For catalog data, validate candidate inventory and findings, then require lightweight human review before any activation.

## Operational Constraints

- No outbound request contains student identity, profile, quiz answers, plan, or conversation.
- No adapter accepts a caller/model-provided host, arbitrary path, or non-read-only method.
- Retry behavior never overrides `Retry-After`, source pacing, access policies, or the under-30-second simple-lookup target.
- The same monotonic deadline is passed through sequential adapter calls; each adapter checks remaining time before waiting, attempting, or retrying.
- A new source requires review and addition to its own approved configuration; unclear permission pauses that source.
- No parallel calls, cross-operation cache, shared request-policy component, circuit breaker, or cooldown is part of this design.

## Extension Applicability

- **Security Baseline (limited prototype scope):** Compliant for applicable controls through source-specific allowlists, bounded validation, untrusted-content handling, explicit failure paths, and data minimization. Deployment, identity, centralized logging, and sensitive-store controls are N/A for the components defined here.
- **Resiliency Baseline:** N/A; disabled. The explicitly approved one-retry behavior remains bounded to each operation.
- **Property-Based Testing (partial):** Hypothesis remains the selected framework. Domain-specific generators, shrinking, reproducibility, and selected Functional Design invariants are implementation requirements; demonstrate them in later code and test stages.
