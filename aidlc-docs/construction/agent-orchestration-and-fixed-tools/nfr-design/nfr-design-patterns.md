# NFR Design Patterns: Agent Orchestration and Fixed Tools

## Design Status and Scope

These patterns realize the explicitly approved Unit 3 NFR Requirements and Functional Design. They use the existing single-process Python application, local Streamlit/Ollama, Pydantic contracts, and Unit 1/2 interfaces. No new service, dependency, model fallback, database, queue, or network endpoint is introduced. Explicit team approval is pending.

## End-to-End Budget and Deadline Propagation

- Start one monotonic deadline for each timed operation. Use 30 seconds end-to-end for quick lookups and 180 seconds for full-plan turns. Placement quiz generation and packet validation receive 30 seconds after required course-sequence evidence is available; student quiz-taking is excluded.
- Propagate remaining time through every Unit 3 orchestration step and Unit 1/2 call. Set each call timeout to no more than the remaining parent budget. Do not impose a numeric tool-call count cap; all calls consume the same applicable budget.
- A Plan Evidence Review call gets a sub-deadline of at most 30 seconds and never extends the enclosing 180-second deadline.
- At deadline expiry, stop waiting for the in-flight call, request cancellation/connection close when supported, start no further calls, and ignore late results after finalizing the response. Preserve completed supported results and disclose incomplete operations. Do not claim the underlying model computation was forcibly terminated if the client cannot guarantee cancellation.
- Include result assembly in the parent deadline; do not restart the timer between model calls, tools, or response formatting.

## Single-Model Local Inference

- Use the existing Ollama client with `qwen3:8b` as the only supported model, bound to localhost. No hosted model or student-data transfer is permitted.
- Apply the remaining task budget to each model call. Do not automatically retry, switch models, or fall back on connection failure, timeout, malformed output, or refusal. Keep the active conversation open and allow a student-initiated retry as a new turn.
- Request structured output for tool calls and generated quiz packets, parse it into existing typed contracts, and reject invalid names, arguments, schemas, evidence references, or rubric relationships before dispatch/display. Convert invalid output to a typed failure; do not loop to repair it automatically.

## Fixed Tools and Evidence

- Expose only registered Unit 1/2 capabilities through a fixed dispatcher. Validate every model-proposed tool name and payload against bounded Pydantic contracts.
- The model cannot set destination URLs/hosts, execute arbitrary Python/shell, or bypass Unit 1 adapters. Unit 1 alone accesses its approved public HTTPS hosts.
- Preserve source citations, issues, uncertainty, and partial status through response assembly. Only returned Unit 1/2 evidence supports factual course, requirement, or rating claims.
- Keep Unit 2 deterministic validation independent of the Plan Evidence Review result; reviewer output is typed and advisory and cannot alter deterministic status.

## Evidence-Grounded Quiz Generation

- Retrieve relevant sequence evidence before starting the 30-second generation/validation budget.
- Give local Ollama only the necessary sequence evidence and context. Request 10–15 multiple-choice questions and a matching answer key/score-band rubric, with citations to supplied evidence.
- Validate count, bounds, unique question/choice IDs, key references, rubric coverage, sequence course targets, and citations before delivery to Unit 4. Keep the key/rubric hidden from the student. On incomplete, invalid, unsupported, or late output, deliver no partial quiz and disclose unavailability.
- Unit 4 renders questions and owns active quiz/answer state. Unit 3 submits the completed packet, answers, and sequence evidence to Unit 2 for deterministic scoring. Structural validation does not prove academic correctness; evaluate grounding and key/rubric alignment in the approved scenario suite.

## Plan Evidence Review

- Invoke the logical reviewer once after Unit 2 deterministic plan validation. Its input is limited to the plan, deterministic findings, and relevant supplied roster/catalog evidence; it has no tools or network access.
- Use a sub-deadline of `min(30 seconds, remaining full-plan budget)`. Do not retry or select another model.
- Convert output to typed, evidence-linked advisory findings or explicit uncertainty. On timeout, failure, malformed output, or inconclusive review, disclose its status and retain deterministic results. Ignore results arriving after finalization.

## Failure Mapping and Data Handling

- Map timeout, local Ollama unavailability, malformed tool/model output, invalid calls, and insufficient evidence to explicit typed issues/statuses. User-facing errors omit stack traces, local paths, prompts, and internal details.
- Preserve completed results when later work fails. A failed quiz generation returns no partial packet; reviewer failure leaves deterministic plan findings intact; source results may remain partial when their contracts allow it.
- Keep student messages, profile, plans, quiz/key/rubric/answers, student-bearing tool payloads, and model prompts/results in local active memory only. Do not persist or log content; only non-sensitive status/timing metadata may be logged.

## Scalability and Availability Applicability

The product is a locally run, single-user prototype without a deployed service tier, accounts, or persistent student store. Horizontal scaling, cross-region availability, durable queues, and infrastructure failover are N/A. Failure handling uses typed unavailable/inconclusive states and student-initiated retry, consistent with the approved no-retry/no-fallback decision.

## Extension Compliance

| Extension / rule | Status | Rationale |
|---|---|---|
| Security Baseline — SECURITY-01 | N/A | No persistent student-data store is introduced. |
| SECURITY-02 | N/A | No network-facing intermediary is introduced. |
| SECURITY-03 | Compliant | Student and quiz content is not logged; only non-sensitive status/timing metadata may be logged. |
| SECURITY-04 | N/A | Unit 3 serves no HTML; Unit 4 owns presentation. |
| SECURITY-05 | Compliant | Tool inputs and generated packets are bounded and typed-validated. |
| SECURITY-06 | N/A | No identity/access policies are introduced. |
| SECURITY-07 | Compliant | Unit 3/Ollama has no arbitrary outbound access; Unit 1 owns fixed-host HTTPS. |
| SECURITY-08 | N/A | No authenticated resource endpoint is introduced. |
| SECURITY-09 | Compliant | No credentials/default accounts; failures disclose bounded status only. |
| SECURITY-10 | Compliant | Existing pinned stack and lockfile are reused; no dependency is added. |
| SECURITY-11 | Compliant | Fixed boundaries, input misuse, prompt/data separation, and no public Unit 3 endpoint are designed. |
| SECURITY-12 | N/A | The product has no accounts or authentication. |
| SECURITY-13 | Compliant | Typed validation/evidence integrity are enforced; model content is never executed. |
| SECURITY-14 | N/A | No deployed monitoring/alerting is introduced. |
| SECURITY-15 | Compliant | Timeouts/failures stop safely and preserve completed deterministic results. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Partial PBT — PBT-02 | N/A | No inverse/round-trip operation is introduced. |
| PBT-03 | Applicable in implementation | Dispatch, deadline, evidence, and non-interference invariants may guide selected properties. |
| PBT-07 | Applicable in implementation | Use structured generators for selected typed tool/result properties. |
| PBT-08 | Applicable in implementation | Preserve reproducibility/shrinking; CI and seed handling belong to later test stages. |
| PBT-09 | Compliant | Existing pinned Hypothesis selection is reused. |