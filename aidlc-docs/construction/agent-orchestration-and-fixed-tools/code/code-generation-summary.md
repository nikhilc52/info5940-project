# Unit 3 Code Generation Summary

## Generated Components

| Path | Responsibility |
|---|---|
| `src/aidvisor/agent/contracts.py` | Bounded turn, fixed tool, quiz outcome, and deterministic/advisory result contracts. |
| `src/aidvisor/agent/ollama_client.py` | Local `qwen3:8b` Ollama client with localhost restriction, caller timeout, structured response support, and content-free errors. |
| `src/aidvisor/agent/tool_registry.py` | Fixed in-process function allowlist and Pydantic argument validation before dispatch. |
| `src/aidvisor/agent/orchestrator.py` | 30-second quick lookup and 180-second full-plan deadline handling, tool routing, follow-up, partial outcomes, and local response synthesis. |
| `src/aidvisor/agent/quiz_generation.py` | Evidence-grounded placement quiz generation using supplied Unit 1 course records and the shared Unit 2 quiz contract. |
| `src/aidvisor/agent/plan_review.py` | Evidence-bounded advisory review that preserves the original deterministic Unit 2 validation result. |
| `src/aidvisor/agent/__init__.py` | Unit 4-facing in-process exports. |
| `tests/unit3/` | Focused contract, registry, orchestration, quiz, reviewer tests, and an opt-in 19-case model scenario inventory. |

## Integration Contracts and Boundaries

Unit 1 is complete and provides typed source adapters, queries, records, citations, and the curated catalog repository. Unit 3 reuses Unit 1 `CourseRecord` and `SourceCitation`, Unit 2 `PlacementQuiz`, and Unit 2 advisory/deterministic plan contracts. Unit 3 owns composing and registering the task-appropriate Unit 1/2 functions as fixed tools for the agent. The current registry accepts explicitly bound in-process functions, and the quiz generator accepts sequence records assembled by Unit 3's orchestration. This composition uses the existing Unit 1 capabilities; it does not require a new combined Unit 1 facade or duplicate Unit 1/2 business behavior.

The quiz result contains a complete validated packet for Unit 4 to hold in active session memory. Unit 4 must render only the questions and choices and keep the packet's rubric/key out of student-visible output. Unit 3 does not own UI or session persistence. Plan-review output remains advisory and cannot mutate the deterministic validation result.

## Story Coverage

The generated components establish shared routing, privacy, evidence, and failure-handling primitives relevant to J1-S1 through J1-S6, J2-S1 through J2-S6, and J3-S1 through J3-S4. Full story workflows require Unit 3 to compose the task-appropriate registered tool set and route each task through it. In particular, Unit 3's J1-S6 contribution keeps prompts local and avoids content logging/persistence; Unit 4 remains responsible for session/UI privacy.

## Tests and Evaluation

Focused tests were generated for bounded contracts, fixed dispatch, unknown-call rejection, quiz insufficiency, deterministic/advisory separation, and the scenario inventory. A reproducible Hypothesis property checks that generated unknown tool names are never dispatched. The local-model inventory contains 19 cases covering citations, unsupported requests, quiz grounding/key alignment, insufficiency, review boundaries, and privacy. Ordinary tests do not call Ollama. Tests were not run in this stage; build and verification remain scheduled for the later Build and Test stage.

## Security and Extension Compliance

| Rule | Status | Rationale |
|---|---|---|
| SECURITY-01 | N/A | No persistence store is added. |
| SECURITY-02 | N/A | No network-facing intermediary is added. |
| SECURITY-03 | Compliant | Unit 3 adds no content logging or logger that could capture student/model content. |
| SECURITY-04 | N/A | No HTML endpoint or UI is added. |
| SECURITY-05 | Compliant | Tool arguments and generated typed packets are schema validated and bounded. |
| SECURITY-06 | N/A | No identity or permission policy is added. |
| SECURITY-07 | Compliant | Model endpoint is restricted to localhost; public retrieval remains a Unit 1 responsibility. |
| SECURITY-08 | N/A | No authenticated resource endpoint is added. |
| SECURITY-09 | Compliant | No credentials are introduced; errors omit internal details. |
| SECURITY-10 | Compliant | No dependencies are added; existing pinned dependencies and lockfile are reused. |
| SECURITY-11 | Compliant | Fixed tool bindings constrain dispatch; model content is not executed. |
| SECURITY-12 | N/A | No accounts or authentication are added. |
| SECURITY-13 | Compliant | Model output is parsed into typed contracts; advisory citations are checked against supplied evidence. |
| SECURITY-14 | N/A | No deployed monitoring infrastructure is added. |
| SECURITY-15 | Compliant | Model/dispatch failures map to bounded outcomes and do not promote uncertain results. |
| Resiliency Baseline | N/A | Disabled by the recorded project decision. |
| Partial PBT PBT-02 | N/A | No inverse or round-trip operation is introduced. |
| Partial PBT PBT-03 | Compliant | A dispatch non-interference invariant is covered by a selected property test. |
| Partial PBT PBT-07 | Compliant | The property generates bounded tool names and uses typed tool contracts. |
| Partial PBT PBT-08 | Compliant | Hypothesis uses a deterministic setting and retains shrinking. |
| Partial PBT PBT-09 | Compliant | Existing pinned Hypothesis dependency is reused. |

## Known Implementation Limits

- Unit 3's application composition must bind the completed Unit 1 retrieval/source functions and Unit 2 planner/evaluator functions into `FixedToolRegistry` for the agent tasks that need them.
- Synchronous tool functions execute in a worker thread. Unit 3 stops waiting at the deadline and ignores late results, but cannot guarantee that an already-running synchronous operation has stopped.
- The 19 local-model scenarios are an evaluation inventory, not a quality guarantee. Structural validation cannot prove academic correctness; grounding and answer-key alignment require the later scenario evaluation.
