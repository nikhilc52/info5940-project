# Application Design: Course AIdvisor

## Design Summary

Course AIdvisor is a local FastAPI web application backed by a hosted Ollama Cloud `gemma4:31b` agent, fixed source tools, and deterministic domain services. FastAPI serves locally authored HTML/CSS/JavaScript pages and a same-origin API; request handlers call the typed Python application facade in-process. The agent's service boundaries remain internal; students see cited findings, plan status, uncertainty, and advising handoffs through chat. The demo has two fixed-size, purely local decorative front-end shells: one modeled on the Cornell Class Roster Fall 2026 Browse page and one on the Cornell Programs of Study page. Both use the same hosted model and application services. Decorative page controls are nonfunctional; neither shell loads Cornell pages or data at runtime, and responsive layout is not required.

## Architectural Decisions

1. Separate responsibilities: FastAPI serves the local UI/API and owns transient session state; the agent owns conversation and fixed tool selection; requirement mapping and plan validation are separate in-process domain services.
2. Dedicated source adapters: Cornell Roster and CU Reviews each have fixed-host adapters. Cornell catalog requirements are obtained by scraping public catalog pages, structured into requirement records, and exposed through a separate read-only curated repository.
3. Complete program inventory: Use the catalog table of currently offered undergraduate programs as the coverage basis. Compare curated records to that inventory and disclose missing, ambiguous, or invalid entries.
4. Between-semester refresh: Scrape intermittently between semester transitions; record retrieval timing and source URLs. Validate and request a straightforward human review of every candidate snapshot before it replaces curated records.
5. Legacy catalog remarks: Preserve remarks with source context and flag them as potentially transitional during each re-scrape review. Do not silently interpret them as current requirements. Mark affected mappings uncertain if status cannot be established.
6. Privacy: Keep student profile, conversation, and plan only in active local session memory. Do not persist or log student information. Send only task-relevant context to hosted Ollama Cloud `gemma4:31b`; public API requests contain only minimum lookup parameters.
7. Trust and validation: Validate tool arguments and source data; use deterministic mapping and validation; attach citations to factual claims; disclose unavailable and uncertain data; never claim official audit or advising authority.
8. Direct calls: Use explicit dependency injection and typed Python interfaces, with no message broker or network service layer. This may be revisited if timeline constraints change.
9. Review sentiment: Provide a locally derived sentiment score from available CU Reviews text, with citations and review count. Keep it distinct from CU Reviews' source ratings; define the score scale and aggregation during Functional Design.
10. Placement quiz: When prior knowledge is unclear for a course sequence, the chat may offer a 10–15 question multiple-choice assessment designed to take about 10 minutes for someone experienced with the subject. The UI holds answers in active session memory, the agent routes them through a typed placement assessment interface, and the result is an explainable suggested starting point with uncertainty. Declining or insufficient evidence leaves placement unresolved; this is not an official placement decision. Quiz generation and orchestration are Unit 3 responsibilities; deterministic answer scoring is Unit 2 responsibility.

## Main Request Path

1. The browser submits a student message to the same-origin FastAPI endpoint; FastAPI reads the active in-memory session snapshot.
2. The agent sends conversation context to hosted Ollama Cloud `gemma4:31b` and offers a fixed registry of tools.
3. Tool handlers validate arguments and call the planning orchestrator or source adapters.
4. The orchestrator fetches approved public data, computes review sentiment locally, reads curated program records, maps requirements, and validates plans.
5. Typed results return to the agent with provenance and issues. The agent explains without changing deterministic findings.
6. FastAPI returns typed response data to the browser, which renders the response, citations, uncertainty, and plan findings. Session state remains in local process memory.

## Placement Assessment Path

When prior knowledge is unclear for a course sequence, the agent may offer the quiz through the chat UI. Unit 3 sends relevant cited course-sequence evidence and the minimum generation context to hosted Ollama Cloud `gemma4:31b`, validates the returned questions and matching answer key/rubric, then orchestrates delivery through the conversation. Unit 4 renders questions and keeps the quiz packet and answers in active session memory. On completion, Unit 3 sends the packet, answers, and evidence to Unit 2 for deterministic scoring, which returns a suggested starting point, rationale, and uncertainty. The agent explains the result; if the student declines or evidence is insufficient, it asks for relevant background or states the limitation. Quiz answers are not persisted or sent to public-source adapters.

## Catalog Maintenance Path

1. Scrape the Cornell catalog's undergraduate program table to establish expected program IDs.
2. Scrape listed program pages and structure the requirement text into program/requirement records; retain source URLs, retrieval timestamps, and legacy remarks.
3. Validate parsed records and compare coverage with the program table.
4. Present each re-scraped snapshot for a lightweight human review, especially missing/duplicate records, ambiguous requirements, and transitional remarks.
5. Update the curated public snapshot only after validation and that review; expose retrieval timing and coverage report to requirement mapping.

## Design Scope and Deferrals

This is a high-level component design. Detailed prerequisite parsing, course matching, plan generation algorithms, catalog selectors, refresh execution procedure, and validation thresholds belong in Functional Design and later construction. No new vendor, cloud service, user account, persistent student store, enrollment capability, or official degree-audit behavior is added.

## Extension Compliance for Application Design

- **Security Baseline (limited prototype-standard scope):** Compliant for this design artifact. It specifies Pydantic validation, fixed source hosts, HTTPS, a local application with one fixed hosted inference endpoint, separation of validation and orchestration, safe handling of untrusted text, server-side API key handling, and no student-content persistence/logging. Cloud IAM, centralized log services, deployment monitoring, and at-rest encryption are N/A to the approved prototype architecture or deferred to implementation where relevant.
- **Resiliency Baseline:** N/A; disabled by team decision.
- **Property-Based Testing (partial):** PBT-02, PBT-03, PBT-07, PBT-08, and PBT-09 are the configured blocking rules; detailed test framework and test properties are addressed during Functional Design/NFR Requirements. This high-level Application Design stage does not select a test framework or prescribe generated tests. Other PBT rules are advisory under partial enforcement.

## Related Artifacts

- [Components](components.md)
- [Component methods](component-methods.md)
- [Services](services.md)
- [Component dependencies and data flow](component-dependency.md)
