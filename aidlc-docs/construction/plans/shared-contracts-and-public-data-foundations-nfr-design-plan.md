# NFR Design Plan: Shared Contracts and Public Data Foundations

## Scope

Translate the approved Unit 1 NFR requirements into logical design patterns and components for bounded public-source retrieval, policy-compliant retry and pacing, source failure handling, safe catalog processing, and selected property-based testing. Preserve the approved local-only boundary, read-only source access, under-30-second simple-lookup target, and reviewed catalog activation gate.

## Plan

- [x] Read the approved Unit 1 NFR requirements and technology decisions.
- [x] Recheck Unit 1 functional contracts, source boundaries, project performance/privacy targets, and extension configuration.
- [x] Evaluate resilience, scalability, performance, security, and logical-component design decisions.
- [x] Prepare clarification questions for the remaining decisions in all applicable categories.
- [x] Resolve answers and ambiguities. The team selected per-operation failure without cooldowns, sequential calls, no cross-operation cache, a manually reviewed per-source access allowlist with fail-closed handling, and independent source-adapter controls.
- [x] Design logical patterns and components for request policy enforcement, rate pacing, bounded retries, time budget, parsing, and source result disclosure.
- [x] Define the concurrency and request-reuse approach: sequential calls and no cross-operation cache; repeated calls remain subject to source policies and rate limits.
- [x] Resolve the consistency-review clarification: the calling service creates one monotonic deadline for the simple-lookup operation and passes it to each sequential adapter call; each adapter applies its independent controls within that deadline.
- [x] Validate consistency with approved NFR Requirements, limited Security Baseline, partial PBT, and Markdown content.
- [x] Generate `nfr-design-patterns.md` and `logical-components.md`.
- [x] Present NFR Design artifacts for explicit review and approval before Code Generation; explicitly approved by the team on 2026-12-10.

## Clarification Gate

Answers are recorded in [shared-contracts-and-public-data-foundations-nfr-design-questions.md](shared-contracts-and-public-data-foundations-nfr-design-questions.md). All five category decisions are clear and consistent with the approved NFR Requirements.

The consistency-review clarification is answered in [the review clarification file](shared-contracts-and-public-data-foundations-nfr-design-review-questions.md): the caller creates one monotonic operation deadline and passes it to each adapter. This resolves deadline ownership while preserving independent per-source controls.

## Extension Compliance

- **Security Baseline (limited prototype scope):** Applies to allow-listed HTTPS access, policy enforcement, bounded processing, safe handling of untrusted source text, and fail-safe behavior. No student data enters Unit 1.
- **Resiliency Baseline:** N/A; disabled by team decision. Resilience questions are limited to the already approved source retry/failure boundary and any local per-source cooldown choice.
- **Property-Based Testing (partial):** PBT-09 framework selection is complete with approved Hypothesis. PBT-07 and PBT-08 apply to selected property tests in later implementation; PBT-03 invariants remain grounded in Functional Design.
