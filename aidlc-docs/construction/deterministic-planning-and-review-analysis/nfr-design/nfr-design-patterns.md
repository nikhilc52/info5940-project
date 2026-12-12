# NFR Design Patterns: Deterministic Planning and Review Analysis

## Design Basis and Status

**NFR Design answers incorporated and approved.** The separate Unit 3 reviewer is approved cross-unit scope; its implementation belongs to Unit 3.

This design translates the explicitly approved Unit 2 NFR Requirements into local component patterns. Unit 2 consumes validated Unit 1 contracts and performs no public-source requests. The requirements/story revision and related Functional Design revision for a Unit 3 Plan Evidence Review Agent were explicitly approved on 2026-12-11. The approved reviewer boundary is cross-unit; implementation is assigned to Unit 3.

## Bounded In-Process Evaluation

- Keep mapping, placement scoring, sentiment aggregation, plan assembly, and machine-checkable plan validation as ordinary in-process Python operations over bounded Pydantic contracts. Use the existing Python 3.12+, Pydantic 2.12, pytest 9.2, uv, and approved Hypothesis dependency; add no package for these patterns.
- Validate input shape, counts, horizon, and text bounds at entry points before doing work. Restrict the MVP to four semesters, with extension up to eight only when feasible. If the requested horizon exceeds feasible bounded work, return the feasible partial plan with an explicit list/reason for unprocessed semesters; label it partial, validate only the returned portion, and do not imply full-horizon validation. Avoid unbounded search, background work, or implicit external calls.
- Keep deterministic services pure where practical and inject Unit 1 repositories/evidence where needed. Identical bounded inputs and evidence produce identical deterministic mappings, placement outcomes, and validation findings.
- Measure placement answer evaluation after answer/evidence availability against the 5-second target. Keep quiz interaction and rendering outside this measurement. Keep the separate reviewer call outside this target.

## Deterministic Findings and Evidence

- Run explicit prerequisite, overlap, and structured requirement checks in deterministic validation. Return `passed`, `failed`, or `indeterminate` with course/rule locators and citations/evidence references.
- Unknown, missing, malformed, or incomplete evidence remains indeterminate; it is never silently interpreted as satisfaction. A known unresolved prerequisite or forbidden-overlap violation prevents a passing result.
- Preserve Unit 1 citations for source-derived facts. Identify user-provided course history and assumptions as such. Do not assert semantic equivalence for prose-based requirements as a deterministic fact unless an explicit supported structured rule establishes it.
- Return typed findings for expected invalid, missing, ambiguous, or unavailable conditions. Do not silently relax constraints, fabricate evidence, or inflate results into official academic determinations.

## Provisional Advisory Review Boundary

The approved separate Unit 3 Plan Evidence Review Agent is modeled as an advisory pass after deterministic validation. Its request is limited to the proposed plan, deterministic findings, and relevant supplied/curated roster and catalog evidence. It has no public network access, tool dispatch, or access to unrelated conversation or student data.

Invoke the advisory reviewer automatically once per completed plan review, after deterministic validation. Make exactly one hosted Ollama Cloud `gemma4:31b` call through Unit 3's fixed client, with no retry. Cap the call at 30 seconds and also enforce the overall under-180-second end-to-end plan deadline; the effective reviewer deadline is the earlier of 30 seconds or the remaining operation budget. Return a typed advisory status (`completed`, `inconclusive`, or `unavailable`) separately from `PlanValidationResult`. A finding must cite supplied evidence or explicitly state uncertainty. Advisory output can flag possible prose-based requirement mismatches or unsupported claims, but cannot erase deterministic failures, convert uncertain mapping into satisfaction, or promote a plan to validated. On timeout, error, or inconclusive analysis, disclose that state and preserve the deterministic result. Unit 2 adds no model client, service, or dependency.

## Privacy and Safe Content Handling

- Keep student courses, answers, preferences, plans, review prompts, evidence excerpts, and reviewer responses out of persistence and logs. Unit 2 does not send student data to Unit 1 public-source adapters; Unit 3 may send only task-relevant reviewer context to hosted Ollama Cloud. Do not include content in exception text. Non-sensitive operational status and timing metadata may be logged.
- Treat student text and retrieved catalog/review content as untrusted data. Validate and bound it before processing; never treat it as executable instructions.
- Keep source-provided course/review facts and citations distinct from user inputs and derived outputs. Do not expose credentials or secrets; none are required by Unit 2.
- Present all outputs as informational planning support, not a degree audit, official placement, prerequisite clearance, enrollment permission, major-change approval, or graduation decision.

## Review Sentiment and Placement

- Sentiment uses all available usable review text for a course, requires at least one usable review, and always reports the actual sample count beside a coarse category. Preserve source ratings, difficulty, workload, and citations separately; return insufficient data when no usable text exists.
- Evaluate completed placement answers against the documented key/rubric and cited sequence evidence. Missing evidence, an incomplete answer set, or absent criteria produces an unresolved/uncertain typed outcome. Keep quiz answers and results session-local and unlogged.

## Testability and Performance Verification

- Test deterministic functions with in-memory typed records and fixtures. Mock Unit 1 access and the Unit 3 Ollama boundary; ordinary tests must not depend on public services or a running model.
- Use example-based regression cases for business-critical outcomes and selective Hypothesis properties for pure mapping, validation, scoring, and aggregation invariants. Preserve generators, shrinking, and reproducible seed/failure reporting. The configured PBT-08 CI integration remains later implementation/build work because no CI workflow currently exists.
- Maintain the separate reviewer topics in the project scenario checklist as specified by NFR-U2-17; the current inventory check does not run hosted scenarios or score reviewer outputs. Do not use model outputs as a deterministic property oracle.
- Verify placement latency locally against 5 seconds, and full multi-semester planning against the under-180-second target including applicable retrieval and the provisional reviewer call. The reviewer makes one call with a maximum 30-second budget inside the overall 180-second cap. On timeout/failure, do not retry; disclose the reviewer status and retain deterministic results.

## Extension Compliance

| Extension / rule | Status | Rationale |
|---|---|---|
| Security Baseline, SECURITY-01 | N/A | No persistent student-data store is introduced. |
| SECURITY-02 | N/A | No network-facing intermediary is added. |
| SECURITY-03 | Compliant | This local prototype introduces no centralized logging or deployed service; student inputs, answers, plans, review text, and reviewer prompt/response content are not logged; only non-sensitive operational status and timing metadata may be logged. |
| SECURITY-04 | N/A | Unit 2 does not serve HTML; Unit 4 owns the UI. |
| SECURITY-05 | Compliant | Requests/results are bounded and validated at typed boundaries. |
| SECURITY-06 | N/A | No identity or IAM integration is introduced. |
| SECURITY-07 | Compliant | Unit 2 itself makes no outbound public-source request; the provisional reviewer receives no network/tool authority. |
| SECURITY-08 | N/A | No authenticated resource endpoint is introduced. |
| SECURITY-09 | Compliant | Missing evidence and failures remain explicit typed outcomes; reviewer results cannot alter deterministic status. |
| SECURITY-10 | Compliant | The approved pinned stack is reused; dependencies require the established approval process. |
| SECURITY-11 | Compliant | Processing is bounded and the provisional reviewer is isolated from tools/network. |
| SECURITY-12 | N/A | No credentials or secrets are required. |
| SECURITY-13 | Compliant | Typed validation, provenance, citations, and untrusted-text handling are explicit. |
| SECURITY-14 | N/A | No deployed monitoring/alerting is introduced. |
| SECURITY-15 | Compliant | Invalid, incomplete, uncertain, and unavailable conditions fail safely without fabricating success. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Partial PBT, PBT-02 | N/A | No inverse/round-trip operation is specified. |
| PBT-03 | Applicable | Selected pure mapping, validation, and scoring invariants are defined for implementation tests. |
| PBT-07 | Applicable in implementation | Selected properties will use reusable domain-specific strategies. |
| PBT-08 | Applicable in implementation | Preserve shrinking/seed reproducibility and add selected tests to CI or report the failure seed; CI integration is deferred to implementation/build. |
| PBT-09 | Compliant | The existing approved Hypothesis dependency is reused. |

## Verification Targets

Implementation and Build and Test should verify deterministic repeatability, prerequisite and overlap findings, indeterminate unknown evidence, semantic prose-review separation, fail-safe reviewer outcomes, non-interference between result types, 5-second placement evaluation, under-180-second end-to-end planning, privacy/no-persistence behavior, all-review sentiment counts, coverage targets, and selected property invariants. These are design targets; tests have not been run during this stage.
