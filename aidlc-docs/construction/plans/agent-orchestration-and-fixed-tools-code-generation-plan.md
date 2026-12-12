# Code Generation Plan: Agent Orchestration and Fixed Tools

> **Superseded model baseline (2026-12-12):** This approved plan records the earlier local `qwen3:8b` implementation. The current target is hosted Ollama Cloud `gemma4:31b`; the source code and current code-generation summary reflect the hosted API. Retain the checked steps below as historical implementation records.

## Plan Status

Approved Unit 3 Code Generation plan, with a user-authorized composition remediation recorded below. Functional Design, NFR Requirements, and NFR Design are explicitly approved. This plan remains the source of truth for Unit 3 Code Generation and the follow-up facade integration.

## Unit Context

- **Unit:** Unit 3 — Agent Orchestration and Fixed Tools.
- **Workspace:** `C:/Users/nikhi/OneDrive/Documents/GitHub/info5940-project`.
- **Project:** Existing greenfield Python 3.12+ monolith, currently with Unit 1 and Unit 2 code under `src/`; Unit 3 extends the existing application package at `src/aidvisor/`.
- **Stories:** J1-S1 through J1-S6, J2-S1 through J2-S6, and J3-S1 through J3-S4, as assigned to Unit 3 by the approved Unit Map. Unit 3's J1-S6 contribution is local-only Ollama processing, minimum necessary public lookup parameters through Unit 1, and preventing student/quiz content from being persisted or logged; Unit 4 owns session storage and UI privacy behavior.
- **Dependencies:** Unit 1 shared Pydantic contracts, fixed-host public-data interfaces and evidence; Unit 2 planning, placement evaluation, and deterministic validation; local Ollama with `qwen3:8b`; Unit 4's typed service/session boundary is an integration consumer and is not implemented in this unit.
- **Approved constraints:** Direct in-process Python interfaces; fixed typed tool registry; local-only Ollama; no new dependencies; 30-second quick lookup and quiz-generation budgets; 180-second full-plan budget; 30-second reviewer sub-deadline; no numeric ordinary tool-call cap; stop waiting at deadlines and disclose incomplete work; no automatic retry/model fallback; session-only student data; preserve evidence and deterministic findings.

## Exact Code and Documentation Locations

- Application code: `src/aidvisor/agent/`.
- Unit tests: `tests/unit3/`.
- Markdown implementation summary: `aidlc-docs/construction/agent-orchestration-and-fixed-tools/code/`.
- Modify existing contract exports only when needed to expose the agreed shared contracts; do not duplicate Unit 1/2 domain models.
- Do not modify Unit 1/2 business logic or implement Unit 4 UI/session ownership. No database, deployment service, hosted model client, new dependency, or arbitrary network interface is in scope.

## Story Traceability

| Story | Unit 3 implementation contribution |
|---|---|
| J1-S1 | Interpret conversational academic context, ask focused follow-ups, and route supported requests through fixed tools. |
| J1-S2 | Generate and validate the evidence-grounded placement quiz/key/rubric; orchestrate Unit 4 delivery and Unit 2 evaluation. |
| J1-S3 | Orchestrate sourced course/review retrieval and explain cited facts and Unit 2 derived sentiment without conflating them. |
| J1-S4 | Orchestrate grounded plan generation and explain citations, deterministic validation, separate advisory review, and uncertainty. |
| J1-S5 | Route plan refinements to Unit 2 and present refreshed deterministic and advisory outcomes without changing them. |
| J1-S6 | Keep prompts and results on local Ollama; pass only minimal public lookup parameters through Unit 1; do not persist or log student/quiz content. Unit 4 owns session state and UI privacy behavior. |
| J2-S1 | Orchestrate requirement mapping and explain cited represented, remaining, uncertain, or unrepresented outcomes. |
| J2-S2 | Orchestrate minor exploration and bounded planning; explain assumptions, gaps, and supported advising handoffs. |
| J2-S3 | Coordinate grounded comparison and plan evidence review; explain supported interests, deterministic findings, and advisory concerns separately. |
| J2-S4 | Interpret revision requests, route them to Unit 2 planning services, and explain cited trade-offs. |
| J2-S5 | Orchestrate informational Economics requirement mapping and clearly hand off unsupported eligibility decisions. |
| J2-S6 | Orchestrate cited ORIE mapping/checks and preserve uncertainty and non-clearance disclaimers. |
| J3-S1 | Orchestrate cited course/review retrieval and explain source ratings separately from Unit 2 derived sentiment. |
| J3-S2 | Ask relevant follow-ups and relate supported course options to stated interests without unsupported career claims. |
| J3-S3 | Identify unsupported/official decisions and provide a grounded advising handoff. |
| J3-S4 | Provide bounded supportive general guidance and recommend a human advisor for individualized decisions. |

## Generation Steps

- [x] **Step 1 — Inspect existing contracts and interfaces.** Confirm exact Unit 1/2 request/result types, evidence/citation structures, `PlacementQuiz` and rubric validators, catalog/roster retrieval, plan/refinement/validation methods, and packaging conventions. Reuse existing types; record any actual interface mismatch before changing implementation scope. **Finding:** Unit 1 is complete and exposes typed records, queries, source adapters, and a curated catalog repository. Unit 2 exposes pure functions for mapping, plan validation/assembly, sentiment, and placement evaluation. Unit 3 owns composing these completed capabilities into task-appropriate fixed tools for the agent; no single cross-capability facade is required, and no Unit 1/2 business logic is duplicated.
- [x] **Step 2 — Define Unit 3 typed contracts.** Added `contracts.py` with bounded turn/tool/quiz/reviewer outcome types; reused shared citations and Unit 2 placement/review contracts.
- [x] **Step 3 — Implement local Ollama client.** Added `ollama_client.py`, pinned to `qwen3:8b` and localhost; it uses `httpx`, caller timeouts, JSON schema requests, and content-free typed failure categories. No retry, fallback, or content logging.
- [x] **Step 4 — Implement fixed typed tool registry and dispatcher.** Added `tool_registry.py` with immutable allowlist entries, Pydantic validation, and fixed in-process function bindings. Unit 3's composition layer is responsible for registering the relevant completed Unit 1/2 capabilities for each agent task; the registry cannot call arbitrary destinations.
- [x] **Step 5 — Implement deadline and evidence-preserving orchestration.** Added `orchestrator.py` with 30/180-second turn budgets, validated sequential calls without a numeric cap, bounded waiting, partial-result preservation, a local synthesis call, follow-up support, and retry-by-new-turn messaging. A timed-out synchronous function running in a worker thread may continue internally; Unit 3 stops waiting and does not use its late result, consistent with the approved cancellation limitation.
- [x] **Step 6 — Implement placement quiz generation.** Added `quiz_generation.py` using Unit 1 `CourseRecord` evidence supplied by Unit 3's orchestration/tools and Unit 2 `PlacementQuiz` validation. Enforces the 30-second generation budget, question/rubric contract, exact supplied citations, matching sequence label, and in-sequence score bands; no quiz packet is returned on failure. Unit 3 selects and invokes the completed Unit 1 capabilities needed to assemble the sequence evidence.
- [x] **Step 7 — Implement advisory plan reviewer.** Added `plan_review.py`; it sends only the proposed plan, deterministic result, and supplied citations, uses `min(30 seconds, remaining budget)`, validates advisory citations, and returns the original deterministic object unchanged on success or failure.
- [x] **Step 8 — Integrate Unit 3 public interfaces and exports.** Added package exports in `src/aidvisor/agent/__init__.py`; the API is in-process and stores no session state.
- [x] **Step 9 — Generate focused deterministic unit tests.** Added five focused files under `tests/unit3/`, including deterministic dispatch/rejection, request bounds, partial call behavior, quiz insufficiency, reviewer non-interference, and a selected reproducible Hypothesis property. Tests were generated but not run in this Code Generation stage.
- [x] **Step 10 — Add local-model scenario inventory.** Added an opt-in checklist with 19 realistic scenario descriptions. Ordinary pytest verifies inventory size and representative categories; it makes no Ollama call and does not evaluate model output or treat it as a property oracle.
- [x] **Step 11 — Write Unit 3 code summary and update progress.** Added the implementation summary. The code provides shared orchestration primitives; Unit 3's task-specific registration and composition of Unit 1/2 capabilities remains integration work, so no story is marked fully complete by this unit implementation alone.
- [x] **Step 12 — Reconcile implementation boundaries.** Confirmed planned source/test/docs locations, no new dependencies, fixed localhost model, no persistence/logging or Unit 4 UI, reuse of Unit 1/2 contracts, and no model-controlled host/code execution. Unit 3 owns composing completed Unit 1/2 capabilities into the agent's task-specific fixed tool set; it does not require a new Unit 1 facade or duplicate business logic.

## Approval Gate

Plan approved by the user on 2026-12-11. The generated Unit 3 code was explicitly approved by the user on 2026-12-11; Code Generation is complete for this unit.

## User-Authorized Composition Remediation

- [x] Add `AgentApplication.respond(snapshot, message)` and `create_agent_application` in `src/aidvisor/agent/application.py`.
- [x] Register the fixed Unit 1/2 tool bindings in Unit 3 composition, including roster/review lookup, reviewed catalog access and progress mapping, plan validation/assembly, and placement assessment.
- [x] Export the facade/factory, reconcile the Unit 3 code summary and Unit 4 integration boundary, and review upstream requirement/story coverage.
- [x] Generate focused tests for the new composition. The composition tests were added and subsequently run as part of Build and Test; final results are recorded in `aidlc-docs/construction/build-and-test/build-and-test-summary.md`.

## Source Citation Presentation Follow-up

- [x] Collect citation and issue metadata recursively from nested typed tool results so Unit 4 receives provenance from composed lookup results.
- [x] Direct response synthesis to omit inline source labels/URLs and leave citation presentation to the UI's sources section.

## Curated Catalog Search Follow-up

- [x] Replace the model-facing full catalog listing tool with bounded title/ID search that returns only matching records; retain exact program-ID lookup for direct retrieval.

## Course Answer Detail Follow-up

- [x] Render the full Cornell roster description and prerequisites together without truncation; route prerequisite questions through Gemma synthesis for a direct natural-language explanation, retaining the field-based answer as a bounded fallback.

## Placement Quiz Generation Follow-up

- [x] Require the rubric in the generation-only JSON schema, specify that correct choices belong inside rubric items, accept harmless JSON wrappers, validate citations as typed values, and classify hosted-model timeouts as unavailable.
- [x] Register quiz generation as a typed conversational tool, gather only the requested roster sequence under a shared deadline, ask for missing sequence details, and place the validated packet into the same session quiz renderer without exposing its key to synthesis or generic result rendering.
- [x] Treat the final supplied course as the quiz target; ground questions in matching prerequisite-course descriptions scoped by the target's prerequisites field, and exclude the target description from model input.
- [x] Require a positive target-readiness threshold in the highest score band so the UI can explain the score criterion for the target recommendation.

## Iterative Course-Plan Workflow Follow-up

- [x] Route explicit and continuing plan requests through the 180-second planning operation and persist bounded typed plan context in the active session.
- [x] Feed fixed-tool outputs back into iterative planning turns so program and roster evidence can inform later tool calls.
- [x] Require an actual typed `PlanningResult` before clearing the active plan workflow or claiming the plan was generated.
- [x] Require a starting roster term and term-matching roster-confirmed records for generated course candidates; give actionable recovery guidance when assumed offerings are rejected.

## Planning Contract Diagnostics Follow-up

- [x] Split provider, JSON parsing, response-field, tool-call, workflow-state, and follow-up validation failures into distinct bounded diagnostics.
- [x] Report only safe validation locations/messages; never include raw model output, tool arguments, or rejected values.
- [x] Validate each tool call before dispatch and use the validated typed calls for execution.
- [x] Surface unexpected planner failures using the exception class only, without exposing prompt or model content.
- [x] Preserve a typed `PlanningResult` when final Gemma narration is malformed by rendering a deterministic, caveated course schedule and validation findings.
- [x] Hide verbose individual findings when deterministic plan validation is indeterminate; retain the overall indeterminate status in the fallback and typed-result display.
- [x] Review the patch and run Python AST parsing plus `git diff --check`; tests were not run.

## Extension Compliance

- **Security Baseline (limited prototype scope):** Applicable controls are built into the plan: fixed typed dispatch, localhost-only model, no student-content logs/persistence, bounded failures, and no arbitrary execution.
- **Resiliency Baseline:** N/A; disabled by the team's recorded decision. Follow the approved no-retry/no-fallback behavior.
- **Property-Based Testing (partial):** PBT-02 N/A; selected dispatch/result invariants may use PBT-03, structured generators under PBT-07, and reproducible shrinking/settings under PBT-08. PBT-09 is satisfied by the existing pinned Hypothesis dependency. LLM behavior is scenario-evaluated, not property-oracled.

