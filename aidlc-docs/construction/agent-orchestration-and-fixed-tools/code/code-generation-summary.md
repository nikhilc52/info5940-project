# Unit 3 Code Generation Summary

> **Hosted-model update (2026-12-12):** The current implementation targets Ollama Cloud `gemma4:31b` through `https://ollama.com/api/chat`, using server-side `OLLAMA_API_KEY`. JSON is requested in the prompt and validated locally against typed contracts because Ollama Cloud does not support schema-constrained structured outputs. Task-relevant context is sent to the hosted model; student content is not logged or persisted.

## Generated Components

| Path | Responsibility |
|---|---|
| `src/aidvisor/agent/contracts.py` | Bounded turn, fixed tool, typed session-only course-plan workflow state, conversational quiz request/session packet, and deterministic result contracts. |
| `src/aidvisor/agent/application.py` | Unit 4-facing `AgentApplication` typed facade for conversation turns and placement quiz generation/assessment; factory composes hosted Ollama Cloud `gemma4:31b`, the fixed registry, and default Unit 1/2 bindings. |
| `src/aidvisor/agent/ollama_client.py` | Hosted Ollama Cloud `gemma4:31b` chat client using HTTPS, server-side API key, caller timeout, prompt-requested JSON, and typed errors with bounded credential-redacted provider details. |
| `src/aidvisor/agent/tool_registry.py` | Fixed in-process function allowlist, Pydantic argument validation, and extraction of citations/source issues from nested typed tool results. |
| `src/aidvisor/agent/orchestrator.py` | 30-second quick lookup, 90-second conversational quiz, and 180-second iterative full-plan handling; planning tool results are returned to Gemma for subsequent fixed-tool decisions, with typed workflow-state updates and bounded failures. Quiz packets bypass model synthesis so the answer key is not exposed. |
| `src/aidvisor/agent/quiz_generation.py` | Prerequisite-knowledge placement quiz generation using supplied Unit 1 course records and the shared Unit 2 quiz contract; excludes the target course description, filters prerequisite records against named target requirements, and requires a rubric whose highest band defines a positive target-readiness threshold. |
| `src/aidvisor/agent/__init__.py` | Unit 4-facing in-process exports. |
| `tests/unit3/` | Focused contract, registry, orchestration, and quiz tests, plus an opt-in model scenario inventory. |

## Integration Contracts and Boundaries

Unit 1 is complete and provides typed source adapters, queries, records, citations, and the curated catalog repository. Unit 3 reuses Unit 1 `CourseRecord` and `SourceCitation`, Unit 2 `PlacementQuiz`, and Unit 2 deterministic plan contracts. `create_agent_application` constructs the stable UI-facing facade and by default registers fixed typed bindings for roster search, CU Reviews plus derived sentiment, bounded curated-program title/ID search, exact program lookup, requirement mapping, plan validation/assembly, placement assessment, and conversational quiz generation. Catalog search runs locally against the reviewed `data/catalog/active.json` and returns only matching records to the model; no full-catalog listing tool is exposed. Roster/review traffic goes only through the fixed Unit 1 adapters. Callers can provide a narrower task-specific allowlist or model for isolated use. This uses existing Unit 1/2 capabilities without duplicating their business logic.

The quiz result contains a complete validated packet for Unit 4 to hold in active session memory. Both conversational requests and the placement quiz panel use the same fixed generation capability: the student lists prerequisite course(s) first and the target course last; the tool retrieves only those records from the selected roster term under a shared 30-second retrieval deadline. Generation receives prerequisite course descriptions plus the target identity and prerequisite field, but never the target description. If the target prerequisite field names course codes, only matching supplied course records can support questions; at least one prerequisite-course description is required. Missing prerequisite evidence produces an insufficiency result; the generator never falls back to target-course topics. Missing sequence details produce a focused follow-up; unconfirmed requested courses do not produce a partial quiz. The conversation result enters the same session packet/rendering path as the panel result. Unit 4 renders only questions and choices and keeps the packet's rubric/key out of student-visible output and model synthesis. Unit 3 does not own UI or session persistence. Unit 2 deterministic validation remains the sole plan check.

## Story Coverage

The generated components establish shared routing, privacy, evidence, and failure-handling primitives relevant to J1-S1 through J1-S6, J2-S1 through J2-S6, and J3-S1 through J3-S4. `AgentApplication.respond(snapshot, message)` is the stable in-process boundary for Unit 4. Default composition supplies the fixed tool allowlist; Unit 4 does not assemble services or choose dispatch targets. In particular, Unit 3's J1-S6 contribution sends only task-relevant context to hosted Ollama Cloud and avoids content logging/persistence; Unit 4 owns local active-session state and the hosted-processing disclosure.

The current runnable UI displays a hosted-processing notice before model interaction and a single task-specific waiting label based on fixed-tool progress callbacks. It does not display a dedicated agent activity area, hidden chain-of-thought, or raw tool arguments. Status labels include only validated course codes and roster terms when available. Failed tools display bounded diagnostics without rejected values. The orchestrator supplies Pydantic argument schemas for every registered tool, requires an explicit JSON response shape, and tolerates surrounding prose/fences while still parsing and validating the object. It tells the model to omit inline source labels and URLs because the UI renders clickable source links below the answer. Ordinary simple course lookups use a concise direct roster response; prerequisite questions go through Gemma synthesis so it can explain the course description alongside explicit prerequisite requirements. The fallback preserves both full fields without truncating the description. The current Ollama client targets hosted `gemma4:31b`.

Course-plan requests enter a dedicated 180-second operation and keep a bounded typed workflow state in the active UI session. The orchestrator iterates: each round's fixed-tool results are supplied to Gemma before the next tool decision, allowing program lookup, roster retrieval, and plan assembly to form one evidence-led workflow. Short confirmations continue the active workflow. A plan is reported as generated only after a typed plan result is returned; the plan assembler still requires caller-supplied roster-supported candidates and does not invent offerings.

The current orchestrator has no numeric `tool_calls` entry limit in quick lookup or full-plan replies. The agent and UI result contracts likewise have no 100-result ceiling. Each call still passes typed validation, duplicate calls in planning are skipped, and the end-to-end operation deadline limits execution. A missing or non-list `tool_calls` field remains invalid in a full-plan reply; removing the count limit does not make that response shape valid.

Course-plan requests require a starting roster term and use only roster-confirmed scheduled courses with exact term-matching `CourseRecord` evidence. Assumed or user-proposed offerings are not accepted in the generated plan path.

Planning failures now identify the failing boundary: hosted-provider envelope/service errors, unparseable JSON, missing response fields, malformed tool calls, invalid workflow-state fields, or an invalid follow-up type. Unexpected planner exceptions expose only the exception class. Diagnostics are bounded and omit model response text, tool arguments, and rejected values. Every proposed tool call is validated before dispatch.

If Gemma's final planning JSON lacks a usable response after `build_or_refine_plan` has returned a typed `PlanningResult`, the orchestrator now presents a deterministic fallback from that result. It groups courses by planned semester, includes roster record terms, and marks the answer partial with an explicit warning. Failed validation findings remain visible; indeterminate validation is shown by status without enumerating each unavailable prerequisite or catalog rule. The fallback does not claim prerequisite or program coverage that the evidence could not establish.

## Tests and Evaluation

Focused tests were generated for bounded contracts, fixed dispatch, unknown-call rejection, quiz insufficiency, deterministic-result preservation, and the scenario inventory. A reproducible Hypothesis property checks that generated unknown tool names are never dispatched. The hosted-model inventory covers citations, unsupported requests, quiz grounding/key alignment, insufficiency, deterministic plan outcomes, and privacy. Ordinary tests do not call Ollama. Tests were not run during this unit's code-generation stage; see the [current Build and Test Summary](../../build-and-test/build-and-test-summary.md) for current project results.

## Security and Extension Compliance

| Rule | Status | Rationale |
|---|---|---|
| SECURITY-01 | N/A | No persistence store is added. |
| SECURITY-02 | N/A | No network-facing intermediary is added. |
| SECURITY-03 | Compliant | Unit 3 adds no content logging or logger that could capture student/model content. |
| SECURITY-04 | N/A | No HTML endpoint or UI is added. |
| SECURITY-05 | Compliant | Tool arguments and generated typed packets are schema validated and bounded. |
| SECURITY-06 | N/A | No identity or permission policy is added. |
| SECURITY-07 | Compliant | Model requests use the fixed Ollama Cloud API host; public retrieval remains a Unit 1 responsibility. |
| SECURITY-08 | N/A | No authenticated resource endpoint is added. |
| SECURITY-09 | Compliant | No student accounts or default credentials are introduced. The Ollama API key is configured server-side and excluded from logs; errors omit internal details. |
| SECURITY-10 | Compliant | No dependencies are added; existing pinned dependencies and lockfile are reused. |
| SECURITY-11 | Compliant | Fixed tool bindings constrain dispatch; model content is not executed. |
| SECURITY-12 | N/A | No accounts or authentication are added. |
| SECURITY-13 | Compliant | Model output is parsed into typed contracts; citations are checked against supplied evidence. |
| SECURITY-14 | N/A | No deployed monitoring infrastructure is added. |
| SECURITY-15 | Compliant | Model/dispatch failures map to bounded outcomes and do not promote uncertain results. |
| Resiliency Baseline | N/A | Disabled by the recorded project decision. |
| Partial PBT PBT-02 | N/A | No inverse or round-trip operation is introduced. |
| Partial PBT PBT-03 | Compliant | A dispatch non-interference invariant is covered by a selected property test. |
| Partial PBT PBT-07 | Compliant | The property generates bounded tool names and uses typed tool contracts. |
| Partial PBT PBT-08 | Compliant | Hypothesis uses a deterministic setting and retains shrinking. |
| Partial PBT PBT-09 | Compliant | Existing pinned Hypothesis dependency is reused. |

## Known Implementation Limits

- Plan and validation tools apply existing typed Unit 2 logic to their supplied request; course/program context must remain grounded in outputs from registered source/catalog tools.
- Synchronous tool functions execute in a worker thread. Unit 3 stops waiting at the deadline and ignores late results, but cannot guarantee that an already-running synchronous operation has stopped.
- The 19 hosted-model scenarios are an evaluation inventory, not a quality guarantee. Prompted JSON and structural validation cannot prove academic correctness; grounding and answer-key alignment require the later scenario evaluation.
