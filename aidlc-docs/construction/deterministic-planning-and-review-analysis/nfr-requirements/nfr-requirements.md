# NFR Requirements: Deterministic Planning and Review Analysis

## Scope and Status

These requirements cover Unit 2 placement-answer evaluation, requirement mapping, deterministic plan checks and assembly/refinement, and local review sentiment. Unit 2 consumes Unit 1's validated records and performs no external requests. Unit 3 owns the separate Plan Evidence Review Agent call; its NFRs are cross-unit integration requirements and are stated here only where they constrain Unit 2 interfaces.

The team explicitly approved these NFR requirements on 2026-12-11, including the plan-review boundary recorded in the project requirements and stories.

## Performance and Quality

- **NFR-U2-01 — Placement evaluation latency:** After the completed answer set and required course-sequence evidence are available to Unit 2, placement answer evaluation shall complete within 5 seconds on a typical team laptop. This excludes Unit 3 quiz generation and delivery, student quiz-taking time, Unit 4 UI rendering, and the separate plan-review call.
- **NFR-U2-02 — End-to-end plan responsiveness:** Plan assembly/refinement shall remain within the approved project target of under 180 seconds for a full multi-semester plan on a typical team laptop. This end-to-end budget includes applicable Unit 1 retrieval and the separate Unit 3 Plan Evidence Review Agent call; a reviewer timeout or failure shall be disclosed and shall not suppress Unit 2 deterministic results.
- **NFR-U2-03 — Deterministic repeatability:** Identical bounded inputs and identical Unit 1 evidence shall yield the same deterministic mapping, validation, and placement-evaluation results. Nondeterministic model-review findings remain in a separate advisory result and do not alter deterministic outputs.
- **NFR-U2-04 — Check integrity:** Deterministic plan checks shall evaluate explicit machine-checkable prerequisites, forbidden overlaps, supported constraints, and structured requirement rules. Unknown or unavailable information shall produce an explicit unknown/indeterminate finding rather than being treated as satisfied. The reviewer cannot convert uncertain prose matches into deterministic satisfaction.
- **NFR-U2-05 — Coverage:** Deterministic Unit 2 code shall target at least 80% line coverage and 70% branch coverage, consistent with the approved project-wide target.

## Resource Bounds and Data Integrity

- **NFR-U2-06 — Bounded work:** Validate request types, horizon, course counts, requirement counts, question counts, answer counts, and text lengths before processing. Bound mapping and plan-evaluation work to the approved four-semester MVP horizon, with extension up to eight semesters only when feasible.
- **NFR-U2-07 — Evidence preservation:** Every source-derived course or requirement fact in a Unit 2 result shall retain its Unit 1 citation. Distinguish user-entered course history from roster-verified records, and preserve incomplete catalog coverage and uncertain matches as findings.
- **NFR-U2-08 — Fail-safe outcomes:** Invalid requests, missing data, ambiguous mappings, incomplete quiz answers, unknown prerequisite rules, or incomplete source evidence shall produce typed issues or indeterminate outcomes. Do not fabricate records or silently relax constraints.
- **NFR-U2-09 — Sentiment sample disclosure:** A categorical sentiment may be returned when at least one usable review exists; every result shall show the number of reviews used. Use all available usable reviews, keep source ratings separate, and return insufficient data when no usable text exists.

## Security and Privacy

- **NFR-U2-10 — Transient student data:** Unit 2 shall keep student-entered courses, placement answers, preferences, and plans in active process memory only. It shall not persist them, include them in logs, or send them to Unit 1 public-source adapters. Unit 3 may send only task-relevant context to hosted Ollama Cloud `gemma4:31b` as permitted by the approved project requirements.
- **NFR-U2-11 — Safe typed inputs:** Validate and bound all Unit 2 requests and results at typed boundaries. Treat student-entered text and retrieved catalog/review text as data, never as executable instructions.
- **NFR-U2-12 — Advisory reviewer boundary:** Unit 2 shall return deterministic validation independently of the Unit 3 Plan Evidence Review Agent. The hosted reviewer request's bounded input consists only of the proposed plan, deterministic findings, and relevant retrieved/curated roster and catalog evidence. The reviewer role has no tool-dispatch authority or arbitrary network access. Its output must be typed, cite supplied evidence or state uncertainty, and remain advisory. If it fails or is inconclusive, disclose that state and preserve deterministic results.
- **NFR-U2-13 — No authority inflation:** Neither deterministic outputs nor advisory findings are an official degree audit, placement decision, prerequisite clearance, enrollment permission, major-change approval, or graduation determination.

## Maintainability and Verification

- **NFR-U2-14 — Approved stack:** Use the existing Python 3.12+, Pydantic 2.12, pytest 9.2, and uv toolchain. Do not add dependencies for Unit 2 without the project approval process.
- **NFR-U2-15 — Test isolation:** Unit 2 tests shall use in-memory typed records and fixtures, not live Cornell/CU Reviews requests. Integration tests shall mock Ollama and public HTTP calls so failures are reproducible and do not depend on external services.
- **NFR-U2-16 — Selective property testing:** Use Hypothesis for selected pure mapping, validation, and scoring invariants where generated cases add value. Use domain-specific strategies, preserve shrinking and reproducible seeds, and retain example-based cases for business-critical scenarios. Run selected property tests in CI with a fixed seed or report the seed on failure, as required by the configured PBT-08 rule. The current CI workflow runs the seeded suite. The Unit 3 model reviewer remains outside deterministic property oracles; its scenario inventory is a checklist, not a hosted evaluator.
- **NFR-U2-17 — Plan-review evaluation separation:** Keep deterministic plan checks distinct from Plan Evidence Review Agent behavior. Maintain at least 15 realistic scenario descriptions across the approved scope, including plan-review topics for supplied-evidence grounding, uncertainty, and non-interference. The current automated test checks inventory size and representative categories only; it does not run hosted inference or score reviewer behavior. Mocked model responses keep CI deterministic and inexpensive; targeted manual live-model checks are separate because calls consume the project's limited API budget and outputs can vary. Reported manual checks verify expected behavior but are not per-scenario quality metrics. No accuracy guarantee is inferred from running a second model pass.

## Extension Compliance

| Extension / rule | Status | Rationale |
|---|---|---|
| Security Baseline — SECURITY-01 | N/A | Unit 2 introduces no persistence store for student data. |
| SECURITY-02 | N/A | No network-facing intermediary is introduced. |
| SECURITY-03 | N/A | This local prototype adds no deployed service or centralized logging system; student content must not be logged. |
| SECURITY-04 | N/A | Unit 2 does not serve HTML; the local FastAPI surface belongs to Unit 4. |
| SECURITY-05 | Compliant | Unit 2 request/result boundaries require bounded typed validation. |
| SECURITY-06 | N/A | No identity or IAM policy is introduced. |
| SECURITY-07 | N/A | Unit 2 has no network configuration or outbound access. |
| SECURITY-08 | N/A | No authenticated resource endpoint is introduced. |
| SECURITY-09 | Compliant | Typed failures, uncertainty, and unavailable outcomes are required; raw source text is not trusted as instructions. |
| SECURITY-10 | Compliant | Use the approved pinned stack and lockfile; new dependencies require approval. |
| SECURITY-11 | Compliant | Unit 2 performs no public requests and returns only bounded results; the Unit 3 Plan Evidence Review Agent has a separate no-tools/no-network boundary. |
| SECURITY-12 | N/A | Unit 2 requires no credentials or secrets. |
| SECURITY-13 | Compliant | Validate user-supplied and source-derived records and preserve evidence provenance. |
| SECURITY-14 | N/A | No deployed monitoring or alerting infrastructure is introduced. |
| SECURITY-15 | Compliant | Missing evidence, failures, and uncertain mappings remain explicit; model review cannot override deterministic outcomes. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Partial PBT — PBT-02 | N/A | No inverse/round-trip operation is specified for Unit 2. |
| PBT-03 | Applicable | Selected pure-function invariants are recorded in Unit 2 Functional Design for implementation tests. |
| PBT-07 | Applicable in implementation | Selected properties shall use reusable, domain-specific generators. |
| PBT-08 | Applicable in implementation | Selected property tests shall preserve shrinking and seed-based reproducibility and run in CI with a fixed seed or failure seed reporting; no CI workflow currently exists. |
| PBT-09 | Compliant | Hypothesis is already team-approved and pinned as a development dependency. |

## Verification Summary

Verify placement evaluation latency against the 5-second target using local representative input. Exercise deterministic repeatability, known and unknown prerequisite cases, overlap findings, uncertain catalog mappings, missing evidence, and sentiment sample counts. Test reviewer success, inconclusive output, and failure separately with a mocked hosted Ollama Cloud `gemma4:31b` client; assert the advisory result cannot alter deterministic status. Check the project coverage targets and selected Hypothesis properties during Build and Test. These are verification requirements; tests have not been run in this NFR stage.
