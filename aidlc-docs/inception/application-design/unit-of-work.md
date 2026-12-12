# Units of Work: Course AIdvisor

## Purpose and Constraints

The units below are development groupings for one local Python application. They are organized by technical capability, use stable typed contracts, and progress in dependency order. Each capability must be completed across the stories that depend on it before moving to the next capability. The team moves as one person; this plan assigns no owners or parallel work.

All runtime modules remain inside one local FastAPI application process, with hosted Ollama Cloud `gemma4:31b` as a runtime dependency. The browser UI communicates with Unit 4 through a same-origin loopback API; Unit 4 calls Unit 3 in-process. Public Cornell and CU Reviews data is accessed only through fixed-host read-only adapters. Student profile, conversation, and plan data remain in active process memory and are never written to persistent stores or logs; Unit 3 sends only task-relevant context to Ollama Cloud for inference.

## Unit 1: Shared Contracts and Public Data Foundations

**Capability:** Typed domain models, provenance, source adapters, and curated program catalog data.

**Responsibilities:**

- Define shared Pydantic records and request/result contracts for courses, programs, reviews, citations, source issues, student session snapshots, and plans.
- Implement fixed-host Cornell roster and CU Reviews adapters that validate inputs and responses and preserve provenance.
- Implement Cornell catalog ingestion, structured requirement records, coverage validation against the undergraduate program table, and the curated read-only repository.
- Support a lightweight human review for every candidate catalog re-scrape before replacement of the active curated snapshot.
- Keep student data out of adapters and persistent catalog records.

**Story coverage:** Provides grounded facts and types needed by every story; directly supports course and requirement facts in J1-S3, J1-S4, J2-S1 through J2-S6, and J3-S1 through J3-S4. J3-S4 uses sourced course alternatives only when they are available.

**Boundary:** Public source access and public curated program data only. No mapping decisions, plan validation, UI, agent orchestration, or student persistence.

## Unit 2: Deterministic Planning and Review Analysis

**Capability:** Deterministic placement answer assessment, requirement mapping, plan validation, plan assembly/refinement, and local review sentiment scoring.

**Responsibilities:**

- Map completed and proposed courses to curated requirements, returning apparent satisfied/remaining status, citations, and uncertainty.
- Validate represented requirement coverage, known prerequisite ordering, forbidden overlaps, and supported constraints; unresolved violations prevent a validated status.
- Assemble and refine plans within the approved four-semester MVP horizon and return typed findings to callers.
- Produce deterministic validation findings for machine-checkable prerequisites, overlaps, and explicitly represented requirement rules; do not claim deterministic confirmation of prose-based semantic fit.
- Compute a locally derived CU Reviews sentiment score with review count, citations, and an insufficient-data indicator; keep it distinct from source ratings.
- Evaluate answers to the Unit 3-generated placement quiz against its supplied answer key/rubric and relevant course-sequence evidence; return a suggested starting point, rationale, and uncertainty. Unit 3 generates the evidence-grounded quiz and rubric and orchestrates the multi-turn interaction; Unit 4 renders questions and owns quiz/answer state in the active session.
- Use source and catalog records through the shared typed interfaces from Unit 1.

**Story coverage:** Implements core outcomes for J1-S2 through J1-S5, J2-S1 through J2-S6, and course review comparison in J1-S3 and J3-S1.

**Boundary:** Deterministic domain results, placement answer evaluation, and derived review sentiment. No quiz generation or delivery, conversational policy selection, UI/session ownership, arbitrary network access, or official academic decisions.

## Unit 3: Agent Orchestration and Fixed Tools

**Capability:** Local conversation service, evidence-grounded placement quiz generation, and validated capability selection.

**Responsibilities:**

- Manage multi-turn requests through hosted Ollama Cloud `gemma4:31b` and orchestrate placement quiz delivery/evaluation; expose a fixed registry of narrow tools.
- Invoke a dedicated Plan Evidence Review Agent through hosted Ollama Cloud `gemma4:31b` for proposed plans, with supplied roster/catalog evidence and deterministic findings; return only evidence-linked advisory concerns or uncertainty without overriding deterministic outcomes. This is a logical agent role in the existing process, not a separately deployed service.
- Generate 10–15 multiple-choice placement questions designed to take about 10 minutes for someone experienced with the subject, together with a matching key/rubric, using only supplied relevant course-sequence evidence; validate the generated packet against typed contracts before it is delivered. If evidence cannot ground a reliable quiz, disclose the limitation rather than inventing question content.
- Preserve deterministic findings, source issues, and uncertainty when explaining results; do not invent facts or claim official advising authority.
- Validate tool names and arguments with typed contracts, dispatch to source/planning capabilities, and return cited structured evidence. Treat user messages, retrieved review text, and model-generated quiz content as untrusted data; keep endpoints outside model control.

**Story coverage:** Supports conversational intake, follow-up, explanation, refinement, and advising handoff across all three journeys, especially J1-S1, J1-S2, J1-S5, J2-S4, J2-S5, J2-S6, J3-S2, J3-S3, and J3-S4.

**Boundary:** Calls hosted Ollama Cloud `gemma4:31b` and in-process application interfaces only. Unit 3 owns quiz question/key/rubric generation and conversational orchestration, but not quiz UI rendering or session persistence, source adapters, deterministic placement scoring or planning rules, or official academic decisions; its plan review remains advisory and evidence-bounded.

## Unit 4: Local FastAPI Web UI and Session Integration

**Capability:** User-facing chat, active session state, and presentation of grounded results.

**Demo presentation:** Provide two fixed-size, purely local decorative front-end variants: one modeled on the Cornell Class Roster Fall 2026 Browse page and one on the Cornell Programs of Study page. Both contain the same chat textbox and use the same underlying hosted model/application services. Navigation and page chrome need not be functional; neither variant accesses Cornell at runtime, and responsive layout is not required.

**Responsibilities:**

- Collect messages and supported student context; render Unit 3-generated quiz questions and choices, capture answers, and hold the active quiz packet (including its non-displayed answer key and rubric), profile, conversation, and plan only in local session memory; clear state at session end/reset.
- Connect UI to the agent through fixed typed interfaces.
- Render deterministic validation results separately from evidence-linked advisory reviewer findings, including unavailable or inconclusive review status.
- Render course and requirement citations, sentiment labels, plan findings, uncertainty, missing data, and advising handoffs clearly.
- Avoid exposing internal module boundaries as separate product features and avoid logging or persisting student content.

**Story coverage:** Delivers the student outcomes and privacy behavior in every story, including explicit session privacy in J1-S1 and J1-S6 and user-facing handoffs in J2-S5, J2-S6, and J3-S3.

**Boundary:** UI presentation, loopback HTTP endpoints, and active in-memory session state only. It renders quiz content generated by Unit 3 and captures answers but does not generate quiz questions/rubrics, score answers, access external sources, select model tools, or own authoritative planning logic.

## Placement Quiz Ownership and Flow

| Step | Owner | Responsibility and boundary |
|---|---|---|
| Generate | Unit 3 | Retrieve relevant public course-sequence evidence through Unit 1; use hosted Ollama Cloud `gemma4:31b` to create 10–15 multiple-choice questions and the matching hidden answer key/score-band rubric; attach evidence citations and validate the typed packet. Do not invent a quiz when the supplied evidence is insufficient. |
| Deliver and hold state | Unit 4 | Render questions and choices, capture answers, and hold the quiz packet (including hidden key/rubric) and answers in active session memory only. Do not generate questions or score answers. |
| Evaluate | Unit 2 | Receive the completed quiz packet, answers, and cited sequence evidence; deterministically apply the supplied key/rubric and return a suggested starting course, rationale, citations, or unresolved/uncertain outcome. Do not generate or deliver the quiz. |
| Explain | Unit 3 | Explain the Unit 2 result and its limits conversationally; never present it as official placement, prerequisite clearance, or enrollment permission. |

Flow: **Unit 1 sequence evidence → Unit 3 sends minimal generation context to hosted Ollama Cloud `gemma4:31b` and validates the returned quiz/key/rubric → Unit 4 question display and answer capture → Unit 3 submits packet/answers/evidence → Unit 2 deterministic scoring → Unit 3 explanation.** Quiz state remains local and transient; public source adapters receive only minimum public lookup parameters.
## Sequencing and Completion Rule

Complete Unit 1 contracts and source data capabilities across all dependent stories first. Then complete Unit 2 deterministic planning and review analysis across every dependent story. Next complete Unit 3 orchestration across those same supported capabilities. Complete Unit 4 UI integration so the full story outcomes are presented end-to-end. At each step, integrate via the fixed typed Python interfaces and preserve complete story coverage; the sequence is not a team ownership or parallelization plan.

## Greenfield Code Organization

Use one Python package rooted at `src/aidvisor/`, grouped by capability, with a mirrored `tests/` tree. A starter layout is:

```text
src/aidvisor/
  models/
  sources/
    roster.py
    cu_reviews.py
    catalog.py
  catalog/
  planning/
    mapping.py
    validation.py
    orchestrator.py
    sentiment.py
  agent/
  ui/
tests/
  models/
  sources/
  catalog/
  planning/
  agent/
  ui/
```

This layout describes logical modules in the single local application. It introduces no separately deployed services or network APIs. Exact files may follow implementation needs while retaining the stable capability boundaries and shared contracts.

## Extension Compliance

- **Security Baseline (limited prototype scope):** Compliant. The units preserve fixed source adapters, typed validation, transient local session data, task-relevant hosted inference, untrusted-input handling, and no student-content logging/persistence.
- **Resiliency Baseline:** N/A; disabled by team decision.
- **Property-Based Testing (partial):** N/A for unit decomposition. Applicable test design and configured PBT requirements will be addressed in later construction stages.
