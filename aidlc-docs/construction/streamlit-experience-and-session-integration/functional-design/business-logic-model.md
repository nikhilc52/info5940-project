# Business Logic Model: Local FastAPI Web UI and Session Integration

## Purpose and Boundary

Unit 4 serves Course AIdvisor through a local FastAPI application, owns transient active-session state, and calls Unit 3 through its fixed typed in-process interface. A browser frontend uses locally authored HTML/CSS/JavaScript and same-origin endpoints. Unit 4 does not select tools, access Cornell sources, generate or grade quizzes, perform planning, or make official decisions.

The demo has two independently launched decorative front-end variants: a Cornell Class Roster Fall 2026 Browse-inspired shell and a Cornell Programs of Study-inspired shell. Both call the same chat interface, Unit 3 agent, hosted Ollama Cloud `gemma4:31b` model, and application services. A launch choice selects presentation only; each launch starts a fresh session. The shells are fixed-size and local, with inert navigation/page controls, no Cornell runtime requests, and no responsive-layout requirement.

## Interaction and Session Flow

1. The user launches one of the two demo variants. Uvicorn starts the selected FastAPI application on loopback; the browser receives a clean static page and an anonymous in-memory session.
2. The user may provide relevant academic details upfront in conversational messages. Unit 4 does not require a structured profile form or personal identifiers. If context required for an operation is missing, Unit 3 asks follow-up questions through the same chat.
3. On each chat submission, the browser posts the new message to the same-origin FastAPI endpoint. Unit 4 appends it to the active in-memory session, constructs the minimum typed snapshot, and calls Unit 3 once. It does not resubmit historical messages as new input; it returns the updated display transcript through a typed response.
4. Unit 4 appends and renders the returned assistant message and typed results. If the response contains a placement quiz, Unit 4 renders all questions in a single form, permits answering in any order, and submits the completed answer set through the Unit 3 interface. The answer key and item-level rubric remain session-only and are never rendered. After submission, show the weighted score, the minimum score needed to reach the target-course readiness band, and score-band minimums/rationales. This is an informational readiness criterion, not official placement or prerequisite clearance.
5. For citations and source issues, Unit 4 keeps the main answer readable and puts source citations and limitations in a compact expandable section below the response. Tool activity and deterministic plan findings/status render in a separate collapsed work-details section labeled with measured elapsed time; specific uncertainty remains visible.
6. Partial typed results survive hosted model or tool failures. Unit 4 shows the returned issues and a bounded failure/uncertainty message while leaving the active conversation available for another turn.
7. A clear end/reset action discards the profile, transcript, plan, quiz packet/key/rubric, and answers and returns the selected shell to a clean anonymous start. An incomplete quiz is abandoned on reset; the user can request a new one conversationally.
8. Two independent launch choices start separate FastAPI processes on the same loopback port; only one demo runs at a time. Each launch starts a fresh session, and switching variants does not carry conversation content.

## Extension Compliance

| Extension / rule | Status | Rationale |
|---|---|---|
| Security Baseline (limited prototype scope) | Compliant with privacy-specific logging boundary | Inputs are transient and typed; no credentials are requested; student content is excluded from files, logs, browser storage, telemetry, and persistence. Content-free status/timing operational logging is allowed. The local prototype has no deployed logging intermediary or centralized logging service. |
| Resiliency Baseline | N/A | Disabled by the recorded team decision. |
| Property-Based Testing (partial) | Applicable in implementation | Session clearing and typed presentation/state invariants may inform selected tests; use conventional UI scenarios where clearer. |
