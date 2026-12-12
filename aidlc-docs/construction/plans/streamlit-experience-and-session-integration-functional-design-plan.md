# Functional Design Plan: Local FastAPI Web UI and Session Integration

> **Model-change update (2026-12-12):** The local-model references below predate the user's selection of hosted Ollama Cloud `gemma4:31b`. Current Unit 4 requirements include a visible hosted-processing disclosure and preserve transient local UI/session handling.

> **Revision (2026-12-12):** The original approved Streamlit design is superseded by the user's FastAPI selection and expanded Class Roster screenshot. Current Unit 4 functional design artifacts specify the FastAPI loopback API, transient server-memory session, and chat placement over the notices/Browse area. This revised presentation awaits review with the updated NFR package.

## Plan Status

Planning is complete. Unit 1–3 Functional Design, NFR, and Code Generation artifacts were reviewed as upstream context. This Unit 4 plan and its questions await team answers and explicit approval of the resulting Functional Design artifacts.

## Unit Context

- **Unit:** Unit 4 — Local FastAPI Web UI and Session Integration.
- **Dependencies:** Unit 1 shared response/session and domain contracts; Unit 3 conversational agent, placement quiz generation, and fixed typed service interface; Unit 2 results carried through Unit 3. All calls are direct and in-process.
- **Stories:** J1-S1 through J1-S6, J2-S1 through J2-S6, and J3-S1 through J3-S4 as the student-facing delivery layer, with privacy and session handling central to J1-S1/J1-S6, placement quiz handling in J1-S2, and visible advising handoffs in J2-S5/J2-S6/J3-S3.
- **Boundary:** Local FastAPI browser/API interaction, active in-memory session state, typed calls to Unit 3, and presentation of returned outcomes. Unit 4 does not query public sources, select tools, generate quiz/key/rubric content, score quizzes, perform planning, or issue official academic decisions.
- **Relevant requirements:** FR-01 through FR-23; NFR-01 through NFR-16, especially usability, local operation, data minimization, session clearing, network boundaries, test isolation, and LLM evaluation.

## Demo Presentation Scope

The team plans two fixed-size, purely local decorative front-end variants for first-glance demo realism: one modeled on the Cornell Class Roster Fall 2026 Browse page and one on the Cornell Programs of Study page. Both integrate the same Course AIdvisor chat textbox and use the same underlying local model and application services; choosing a shell changes presentation only. Navigation and page controls are decorative and need not work. Neither variant accesses Cornell pages or data at runtime, and responsive layout is not required. This changes Unit 4 presentation only and does not change product capabilities or requirements.

## Execution Steps

- [x] Read Unit 4 definition, dependency order, all mapped stories, approved requirements, application components/methods/services, and Unit 1–3 design and code contracts.
- [x] Confirm the Unit 4 boundary: Streamlit UI/session ownership and rendering; no source, agent policy, quiz generation, quiz scoring, or planning logic.
- [x] Assess design ambiguity across session initialization/reset, transient state contents, quiz state/display, typed agent integration, forms/chat interaction, result/citation/finding display, unsupported handoffs, failures, privacy, and accessibility/usability behavior.
- [x] Create the Unit 4 Functional Design plan and dedicated multiple-choice clarification file with `[Answer]:` tags and final Other option.
- [x] Collect all Unit 4 question answers and check for ambiguity or contradictions; add a clarification file if required. All 13 answers are complete and consistent. Question 4 reset behavior and Question 13 separate launches are reconciled as clearing on end/reset and starting a fresh independent session per launch.
- [x] Define student interaction flows, rendering behavior, and state transitions, including reset and session-end behavior.
- [x] Define presentation rules for citations, source limitations, deterministic findings, advisory findings/status, placement outcomes, uncertainty, and handoffs.
- [x] Define typed Unit 3 integration, error and partial-result behavior, and privacy boundaries without duplicating upstream domain logic.
- [x] Create `business-logic-model.md`, `business-rules.md`, `domain-entities.md`, and `frontend-components.md` under `aidlc-docs/construction/streamlit-experience-and-session-integration/functional-design/`.
- [x] Reconcile artifacts with all 16 stories and Unit 1–3 contracts; document extension applicability and validate content.
- [x] Obtain explicit team approval of the complete Unit 4 Functional Design artifacts (user approved on 2026-12-11).

## Extension Applicability

- **Security Baseline (limited prototype scope):** Applicable to Streamlit input handling, local-only session contents, secret/credential minimization, exception presentation, and assurance that student content is not written to logs or persistent storage. Assess each enabled SECURITY rule in the completed design.
- **Resiliency Baseline:** N/A; disabled in `aidlc-docs/aidlc-state.md`.
- **Property-Based Testing (partial):** Design-stage applicability is to identify candidate state transition or rendering-contract invariants for later testing. Only configured blocking rules apply; do not prescribe PBT where ordinary UI scenarios are clearer. Ask before choosing test style if uncertain.
