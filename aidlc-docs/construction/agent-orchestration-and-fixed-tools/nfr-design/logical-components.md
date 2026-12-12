# Logical Components: Agent Orchestration and Fixed Tools

## Design Status

This design implements Unit 3 NFR Requirements as revised for hosted Ollama Cloud `gemma4:31b`, using the single-process Python/FastAPI application. FastAPI serves Unit 4 on loopback; Unit 3 remains in-process and is not exposed as a separate endpoint. Ollama Cloud is the single approved external model service; no additional remote service, persistent student-data store, queue, or model fallback is introduced. FastAPI/Uvicorn authorization is recorded in the Unit 4 revision.

## Logical Components

| Component | Responsibility | Design constraints |
|---|---|---|
| Turn and Budget Coordinator | Classify quick lookup, quiz generation, or full plan; create a monotonic deadline and pass remaining time through the turn. | 30 seconds for quick lookup; 30 seconds for quiz generation/validation after evidence is ready; 180 seconds for a full plan. No numeric call-count cap. |
| Unit 3 Application Facade | Compose the hosted model, fixed typed Unit 1/2 tool bindings, and conversation orchestrator; expose one typed `respond(snapshot, message)` boundary to Unit 4. | Stateless across turns; no student-content persistence or logging; callers may restrict the tool allowlist. |
| Fixed Tool Registry and Dispatcher | Unit 3 composes completed Unit 1/2 functions into a task-appropriate fixed tool set and validates payloads before invocation. | No arbitrary URLs, code, shell, or direct source calls from the model. |
| Ollama Cloud Client | Submit bounded conversation, quiz-generation, or review requests to hosted `gemma4:31b` over HTTPS. | One supported model; each call uses no more than remaining parent budget; no retry or fallback. |
| Quiz Evidence Assembler | Collect relevant Unit 1 course-sequence evidence and construct minimal generation input. | No student identifiers or unrelated conversation; public calls remain inside Unit 1 adapters. |
| Placement Quiz Generator and Validator | Generate questions/key/rubric with Ollama; parse and validate against `PlacementQuiz` contracts. | 10–15 questions; evidence citations; consistent IDs/key/rubric; invalid or late output is not delivered; key/rubric remain hidden. |
| Plan Evidence Review Adapter | Invoke reviewer once after Unit 2 deterministic validation; return typed advisory result. | Only plan, deterministic findings, and relevant supplied roster/catalog evidence; no tools/network; deadline is min(30 seconds, remaining plan budget). |
| Result and Evidence Assembler | Combine completed typed results while preserving citations, issues, deterministic findings, advisory status, and uncertainty. | No invented evidence or altered Unit 2 status; discard late results after response finalization. |
| Failure and Disclosure Mapper | Translate timeout, model error, malformed output, invalid tool call, and insufficient evidence to safe typed/user-facing outcomes. | No stack traces, prompt contents, or local paths; preserve completed results; retry is student-initiated. |
| Unit 4 Session/UI Boundary | Render quiz questions, hold active quiz/answer state, and present responses. | No quiz generation/scoring; no student-content persistence/logging. |

## Interaction and Deadline Flow

1. At turn start, classify a quick lookup or full plan and start the respective 30- or 180-second end-to-end clock. A quiz-generation/validation subtask starts its 30-second budget once required evidence is available and remains subject to any enclosing request budget.
2. The model may propose a tool only from the fixed registry. The dispatcher validates it and calls Unit 1/2 with the remaining time. No call-count cap is imposed.
3. Completed tool results return with citations, issues, and uncertainty. The assembler retains them while later work proceeds.
4. For plans, Unit 2 deterministic validation completes before the one reviewer call. The reviewer receives at most 30 seconds or the remaining parent budget, whichever is shorter.
5. At deadline, stop waiting, request cancellation/close when supported, start no further calls, ignore late results, and return completed supported results with an incomplete status. Do not claim the underlying model process was terminated if that is not guaranteed.
6. For quiz generation, validate the entire packet before Unit 4 displays a question. On failure/timeout return no partial quiz. Unit 4 holds the packet/answers only in active session memory; Unit 2 scores completed answers deterministically.
7. On Ollama failure, preserve completed fixed-tool results and permit a student-initiated retry in a later turn; never retry or switch models automatically.

## Scalability, Availability, and Security Boundaries

This local single-user prototype does not need horizontal scaling, durable queues, a cache, multi-region availability, or cross-process model services. Reliability comes from bounded deadlines, safe typed failures, and preserving completed results. Tool inputs/outputs are typed and bounded; user/source/model text remains untrusted data; Ollama calls use authenticated HTTPS to ollama.com; only Unit 1 adapters access approved public hosts. Student/session/model content is not persisted or logged.

## Extension Compliance

| Extension | Status | Rationale |
|---|---|---|
| Security Baseline (limited prototype scope) | Compliant | Typed allowlists, fixed hosted-model boundary, evidence validation, safe failure mapping, server-side credentials, and privacy are represented. |
| Resiliency Baseline | N/A | Disabled; approved no-retry/no-fallback behavior is retained. |
| Property-Based Testing (partial) | Applicable in implementation | Deadline, dispatch, evidence-preservation, and non-interference invariants may inform selected properties; model behavior remains scenario-evaluated. |
