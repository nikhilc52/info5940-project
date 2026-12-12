# Functional Design Plan: Agent Orchestration and Fixed Tools

> **Superseded model baseline (2026-12-12):** This approved plan was written for local Ollama. Current functional design uses hosted Ollama Cloud `gemma4:31b` and task-relevant context transmission; completed checklist items below record the earlier design stage.

## Plan Status

Functional Design artifacts, including the explicit Unit 3 placement quiz generation scope, were explicitly approved by the team on 2026-12-11. Unit 3 design scope includes grounded quiz and key/rubric generation, multi-turn agent orchestration, and its interfaces with Unit 2 evaluation and Unit 4 session/UI ownership.

## Unit Context

- **Unit:** Unit 3 — Agent Orchestration and Fixed Tools.
- **Dependencies:** Unit 1 typed course-sequence records and public data/source interfaces; Unit 2 deterministic placement evaluator, mapping/planning services and advisory result contracts; Unit 4 session/UI interface; model client (then local Ollama, now hosted Ollama Cloud `gemma4:31b`).
- **Stories:** Supports conversational intake, follow-up, explanation, refinement, and advising handoff across all three journeys, especially J1-S1, J1-S5, J2-S4, J2-S5, J2-S6, J3-S2, J3-S3, and J3-S4.
- **Boundary:** Local multi-turn conversation service, evidence-grounded placement quiz/key/rubric generation and delivery orchestration, fixed tool registry, typed argument validation and dispatch, evidence/citation/uncertainty preservation, and a separate Plan Evidence Review Agent. No UI/session ownership, source adapters, deterministic planning logic, arbitrary network access, or official academic decisions.
- **Relevant requirements:** FR-01 through FR-04, FR-10, FR-13 through FR-16, FR-18 through FR-24; NFR-01 through NFR-05, NFR-07 through NFR-12, and NFR-15.

## Execution Steps

- [x] Read Unit 3 definition, dependencies, story map, approved requirements, Unit 1 and Unit 2 contracts/artifacts, and relevant security/extension rules.
- [x] Define conversation turn inputs/outputs, missing-context detection, follow-up behavior, and bounded response responsibilities.
- [x] Define the fixed tool registry, typed argument validation, tool-selection and dispatch rules, and invalid/unknown tool outcomes.
- [x] Define evidence flow, citation requirements, uncertainty, source issues, and deterministic-versus-advisory result presentation contracts.
- [x] Define the Plan Evidence Review Agent input allowlist, evidence-bounded finding format, invocation conditions, and non-interference rules.
- [x] Define local Ollama failure, timeout, malformed output, incomplete response, and unavailable-review behavior while preserving available deterministic results.
- [x] Define evidence-grounded placement quiz/key/rubric generation, typed validation, multi-turn orchestration, and Unit 2/Unit 4 boundaries.
- [x] Update business logic, business rules, and domain entity artifacts for Unit 3 quiz generation; validate content and extension applicability.
- [x] Reconcile the quiz-generation change with approved stories, Unit 1/2 contracts, Unit 4 session/UI ownership, and all cross-unit documents.
- [x] Obtain explicit team approval (team approved on 2026-12-11).

## Extension Applicability

- **Security Baseline (limited prototype scope):** Applicable to typed tool inputs, prompt-injection handling, fixed local model/source boundaries, and student-content privacy.
- **Resiliency Baseline:** N/A; disabled by the team's recorded decision.
- **Property-Based Testing (partial):** Applicable later to deterministic routing/validation invariants only where useful; model reviewer quality requires scenario-based evaluation.
