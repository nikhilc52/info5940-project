# Unit Dependencies and Integration Sequence: Course AIdvisor

## Dependency Matrix

| Unit | Depends on | Provides to | Integration mode |
|---|---|---|---|
| Unit 1: Shared Contracts and Public Data Foundations | Pydantic, fixed approved source configuration, Cornell/CU Reviews/catalog public sources | Typed models, validated course and review records, structured curated requirements, provenance, source issues, coverage reports | Direct Python interfaces; read-only HTTPS at adapters only |
| Unit 2: Deterministic Planning and Review Analysis | Unit 1 contracts, roster/review records, curated requirement repository | Requirement mappings, plan validation findings, assembled/refined plans, derived sentiment results | Direct typed Python calls |
| Unit 3: Agent Orchestration and Fixed Tools | Unit 1 course-sequence evidence and contracts; Unit 2 placement evaluator and planning services; hosted Ollama Cloud `gemma4:31b` client | Evidence-grounded placement quiz and key/rubric, validated fixed tool calls, conversation responses with citations and uncertainty, separate advisory plan evidence review | Direct typed Python calls; Ollama Cloud over HTTPS |
| Unit 4: Local FastAPI Web UI and Session Integration | Unit 3 agent interface and shared response/session models from Unit 1 | Student chat workflow, active session state, rendered results and handoffs | Browser-to-Unit 4 same-origin loopback API; direct typed Python calls from Unit 4 to Unit 3 in-process |

## Capability-Level Dependencies

- Unit 1 establishes types and public data contracts before consumers implement against them.
- Unit 1 is complete: its source adapters, typed query/result contracts, validated records, and curated repository are the available capabilities. Unit 3 owns selecting and registering the task-appropriate Unit 1/2 functions as fixed tools for the agent; a single cross-capability retrieval facade is not a Unit 1 deliverable.
- Unit 2 consumes validated source data and catalog records. Its mapping, validation, and sentiment results are deterministic or locally derived and preserve source evidence.
- Unit 3 invokes approved services through fixed tools; it does not bypass adapters or replace deterministic findings. For placement, it sends supplied Unit 1 course-sequence evidence and minimum generation context to hosted Ollama Cloud `gemma4:31b`, validates the bounded quiz/key/rubric, then sends completed answers and the packet to Unit 2 for deterministic evaluation.
- For proposed plans, Unit 3 invokes its dedicated Plan Evidence Review Agent through hosted Ollama Cloud `gemma4:31b` using only the plan, Unit 2 deterministic findings, and relevant Unit 1 roster/catalog evidence. Advisory concerns are returned separately; deterministic results remain authoritative for machine-checkable rules.
- Unit 4 calls Unit 3 and renders returned evidence. For placement quizzes, it renders Unit 3-generated questions/choices and holds the quiz packet and answers (not shown to the student) in active session memory; Unit 3 owns quiz generation and orchestration, Unit 2 owns scoring, and Unit 4 owns rendering/session state. Unit 4 does not send that state to public endpoints.
- Unit 4 presents deterministic validation and advisory review findings separately and clearly labels unavailable or inconclusive advisory review.

## Integration Sequence

1. **Unit 1 contracts and source access:** Freeze shared model shapes and provenance conventions, then implement source adapters and structured catalog repository against them.
2. **Unit 2 domain capabilities:** Integrate mapping, validation, planning orchestration, and sentiment with Unit 1 result types; exercise each capability against representative dependent story needs.
3. **Unit 3 agent and tools:** Register fixed typed tool definitions against shared contracts and route calls to Units 1 and 2; request course-sequence-grounded placement quiz/key/rubric JSON from hosted Ollama Cloud `gemma4:31b`, validate it, orchestrate multi-turn delivery, and route completed answers to Unit 2; verify evidence and uncertainty survive the response path.
4. **Unit 4 UI and session:** Connect the UI to the agent and render complete outputs; verify session-only handling and visible citations, limitations, and handoffs.
5. **Cross-unit story integration:** Walk each approved story through the relevant capability chain before treating the corresponding unit sequence as complete. Keep the team moving as one; this sequence does not assign parallel owners.

## Interface and Data Rules

- Use direct Python calls with shared Pydantic request/response models; do not add message brokers, service APIs, or inter-process calls between units.
- Source adapters alone issue read-only HTTPS requests, using fixed approved hosts and validated bounded parameters.
- Catalog ingestion creates structured public records with source URLs and retrieval times. Each candidate re-scrape receives a lightweight human review before replacing curated data.
- Student profile, conversation, and plan remain in active local session memory, never in persistent storage/logs and never in external source requests.
- Every factual course, requirement, or rating result retains citations; uncertainty and known validation findings pass through the complete chain.

## Textual Integration View

Unit 1 provides shared contracts and validated public records to Unit 2. Unit 2 provides deterministic planning and derived sentiment results to Unit 3. Unit 3 provides conversational responses to Unit 4. Unit 4 renders those responses to the student while keeping student state in local session memory. All units run within one local application process; Unit 3 calls hosted Ollama Cloud `gemma4:31b` over HTTPS, and public source adapters access only approved HTTPS sources.

## Extension Compliance

- **Security Baseline (limited prototype scope):** Compliant. The dependency rules preserve fixed endpoints, data validation, local session privacy, and safe propagation of untrusted content.
- **Resiliency Baseline:** N/A; disabled by team decision.
- **Property-Based Testing (partial):** N/A for dependency sequencing; configured testing requirements apply in later construction work.
