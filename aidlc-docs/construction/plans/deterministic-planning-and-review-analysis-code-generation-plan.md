# Code Generation Plan: Deterministic Planning and Review Analysis

## Plan Status

Part 1 — Planning approved by the team on 2026-12-11. The proposed requirements/story revisions and corresponding Unit 2 Functional Design revision for advisory plan review were explicitly approved by the team on 2026-12-11. This document is the single source of truth for Unit 2 Code Generation.

## Unit Context

- **Project type:** Greenfield multi-unit Python monolith with Unit 1 code already generated; Unit 2 adds a capability package without moving or duplicating Unit 1 files.
- **Workspace root:** `C:/Users/nikhi/OneDrive/Documents/GitHub/info5940-project`.
- **Application code location:** `src/aidvisor/planning/`; shared Unit 1 contracts remain in `src/shared_contracts_and_public_data_foundations/`.
- **Test location:** `tests/unit2/`; use in-memory typed fixtures and mock Unit 1/Ollama boundaries. Do not call live sources or a hosted model.
- **Documentation location:** `aidlc-docs/construction/deterministic-planning-and-review-analysis/code/` (Markdown only).
- **Unit 2 responsibility:** Placement answer evaluation, requirement mapping, deterministic prerequisite/overlap/structured-rule validation, bounded plan assembly/refinement, and local review sentiment.
- **Stories:** J1-S2, J1-S3, J1-S4, J1-S5, J2-S1 through J2-S6, and J3-S1, as applicable to Unit 2's capability boundary.
- **Dependencies:** Unit 1 Pydantic contracts, citations, course/review/requirement records, source result states, and read-only active catalog repository. Unit 3 owns conversation/tool orchestration and the hosted Ollama Cloud `gemma4:31b` Plan Evidence Review Agent. Unit 4 owns UI and active session state.
- **Integration:** Direct typed Python calls in one process. No REST/API layer, database, new source adapter, or separate deployment is part of Unit 2.
- **Approved stack:** Python 3.12+, Pydantic 2.12, pytest 9.2, uv, and existing Hypothesis 6.148.2 development dependency. Do not add dependencies.
- **NFR constraints:** Placement evaluation under 5 seconds after answers/evidence are available; complete multi-semester planning under 180 seconds including applicable retrieval and the provisional reviewer call. Reviewer call is Unit 3 scope, invoked once automatically per completed plan review, with no retry and a maximum of 30 seconds within the overall budget. Preserve deterministic results if review is inconclusive/unavailable. No student-content persistence or logging; only non-sensitive status/timing metadata may be logged.
- **Partial horizon:** If an eight-semester request exceeds feasible bounded work, return a labeled partial plan and explain unprocessed semesters and reasons. Validate only the returned portion; do not imply that the complete requested horizon was validated.
- **Scope approval:** Requirements/story and Unit 2 Functional Design revisions separating deterministic checks from advisory review were explicitly approved on 2026-12-11. Unit 2 implements the typed `AdvisoryPlanReviewResult` boundary only; Unit 3 implements the Ollama reviewer and Unit 4 presents the result.

## Story Traceability

| Story | Unit 2 implementation contribution |
|---|---|
| J1-S2 | Evaluate completed placement answers and return a suggested starting course, rationale, cited sequence evidence, or uncertainty. Quiz delivery/session handling remain Units 3 and 4. |
| J1-S3 | Derive local categorical review sentiment from all usable reviews, preserve citations/source ratings, and return visible sample size. |
| J1-S4 | Map course history to requirements, assemble a bounded four-semester plan, and return deterministic validation/findings and evidence. |
| J1-S5 | Refine only requested supported choices and rerun affected mapping and deterministic checks. |
| J2-S1 | Map completed courses against selected curated program requirements, preserving represented, remaining, uncertain, and unrepresented states. |
| J2-S2 | Explore an additional minor within the requested feasible horizon with explicit assumptions and coverage gaps. |
| J2-S3 | Compare candidates against requirements and supported constraints; apply stated interests among plans meeting the same requirements and hard constraints. |
| J2-S4 | Provide deterministic revision operations and rationale inputs for the agent to explain trade-offs. |
| J2-S5 | Support informational Economics major-change requirement mapping and surface unsupported/uncertain outcomes for handoff. |
| J2-S6 | Support cited ORIE requirement mapping and deterministic course-sequence checks without asserting graduation clearance. |
| J3-S1 | Provide local derived review sentiment with citations and sample count alongside Unit 1 course/review facts. |

## Numbered Generation Steps

### Step 1 — Confirm Approved Scope and Extend the Existing Package Configuration

- [x] Confirm explicit approval of the proposed requirements/story revision and Unit 2 Functional Design revision for deterministic checks plus advisory review on 2026-12-11.
- [x] Add `src/aidvisor/__init__.py` and `src/aidvisor/planning/__init__.py` as the Unit 2 capability package, retaining all Unit 1 files in place.
- [x] Update `pyproject.toml` package inclusion so both the existing Unit 1 package and the new `aidvisor` package are included; add no dependency.
- [x] Keep application code in `src/`, tests in `tests/`, and summaries in the Unit 2 `code/` documentation directory.

### Step 2 — Generate Bounded Unit 2 Contracts

- [x] Create `src/aidvisor/planning/contracts.py` with immutable Pydantic request/result and finding types for mapping, plan validation/assembly/refinement, sentiment, placement assessment, and the separate advisory result.
- [x] Reuse and type against Unit 1 `CourseRecord`, `ReviewRecord`, `ProgramRequirementRecord`/`RequirementGroup`, `SourceCitation`, `SourceIssue`, and source completeness rather than copying those models.
- [x] Include explicit status and uncertainty/finding states, citations/provenance, user-entered versus roster-confirmed facts, and bounded inputs/results.
- [x] Include the separate typed `AdvisoryPlanReviewResult` boundary approved in Unit 2 Functional Design. Do not implement the Unit 3 hosted model reviewer in Unit 2.

### Step 3 — Implement Deterministic Requirement Mapping

- [x] Create `src/aidvisor/planning/mapping.py` for mapping completed/proposed courses to represented program requirements using Unit 1 curated records.
- [x] Preserve satisfied, remaining, uncertain, unrepresented, unmatched, and unsupported/prose-based candidate mappings; only explicit supported structured matches may count as deterministic satisfaction.
- [x] Retain source citations and catalog coverage findings; never treat incomplete catalog coverage or absent data as proof of no requirement.

### Step 4 — Implement Deterministic Plan Validation

- [x] Create `src/aidvisor/planning/validation.py` for explicit known prerequisites, forbidden overlaps, and supported structured constraints.
- [x] Return passed, failed, or indeterminate with exact affected course/rule references and evidence; known unresolved violations cannot pass.
- [x] Keep semantic prose interpretation outside deterministic validation. Ensure the separate advisory result cannot change deterministic status or make an uncertain match satisfied.

### Step 5 — Implement Bounded Plan Assembly and Refinement

- [x] Create `src/aidvisor/planning/planning.py` for bounded plan assembly and targeted refinement using mapping and validation contracts.
- [x] Support the four-semester MVP horizon and feasible extension up to eight semesters; return an explicitly partial plan with unprocessed semesters and reasons if the requested horizon exceeds feasible bounded work.
- [x] Validate only the returned partial horizon and clearly avoid claims that the complete requested horizon is validated.
- [x] Rank alternatives by stated interests/preferences only after they meet the same requirements and hard constraints; preserve graduation-progress priority where applicable.
- [x] Preserve assumptions, source issues, evidence, and explainable rationale; refinement changes only requested supported choices and reruns affected checks.

### Step 6 — Implement Review Sentiment Aggregation

- [x] Create `src/aidvisor/planning/sentiment.py` for local coarse sentiment categories from all usable Unit 1 review text.
- [x] Always return the usable sample count and citations; use one or more usable reviews, return insufficient data for zero usable texts, and keep source-provided ratings/difficulty/workload separate.
- [x] Bound text processing and do not log or persist review content.

### Step 7 — Implement Placement Answer Assessment

- [x] Create `src/aidvisor/planning/placement.py` to evaluate complete answer sets against the quiz and matching rubric generated by Unit 3, using cited course-sequence evidence supplied with the request.
- [x] Return a suggested starting course and explainable rationale only when evidence supports it; incomplete answers, missing sequence evidence, or absent rubric produce unresolved/uncertain outcomes.
- [x] Keep evaluation local and target under 5 seconds after answers and evidence are available; do not implement quiz delivery or session storage.

### Step 8 — Generate Selected Property Strategies and Contract Tests

- [x] Create `tests/unit2/strategies.py` with domain-valid Hypothesis strategies for selected pure mapping, validation, placement, planning, and sentiment invariants.
- [x] Create `tests/unit2/test_contracts.py` for immutable/bounded models, status semantics, provenance, citations, partial-plan disclosure, and deterministic/advisory result separation as approved.
- [x] Preserve Hypothesis shrinking and reproducible seeds/failure reporting with deterministic strategies; no CI workflow currently exists, so selected CI integration is deferred to Build and Test.

### Step 9 — Generate Mapping and Validation Tests

- [x] Create `tests/unit2/test_mapping.py` and `tests/unit2/test_validation.py` using in-memory Unit 1 typed records.
- [x] Cover structured matches, ambiguous/prose-based requirements, incomplete catalog evidence, known/unknown prerequisites, forbidden overlaps, supported structured constraints, and evidence citations.
- [x] Add selected properties for deterministic repeatability and invariant preservation; do not use model outputs as a deterministic oracle.

### Step 10 — Generate Planning, Sentiment, and Placement Tests

- [x] Create `tests/unit2/test_planning.py`, `test_sentiment.py`, and `test_placement.py` for assembly/refinement, horizon bounds/partial results, preference tie-breaking under equal requirements, all-usable-review sample counts, no-review outcomes, rubric scoring, cited rationale, and incomplete/insufficient placement outcomes.
- [x] Include deterministic placement and planning examples in the generated tests; performance measurement and execution remain Build and Test work.
- [x] Ensure tests use fixtures and injected dependencies only; do not call Cornell, CU Reviews, or a live Ollama process.

### Step 11 — Document Unit 2 Code and Boundaries

- [x] Create `aidlc-docs/construction/deterministic-planning-and-review-analysis/code/code-generation-summary.md` describing modules, contracts, deterministic rules, story traceability, privacy/performance constraints, and known limitations.
- [x] Document direct Unit 1 interface reuse and Unit 3/Unit 4 boundaries. State explicitly that Unit 2 does not implement hosted Ollama orchestration or UI rendering.
- [x] Describe how partial horizons, unknown evidence, sentiment sample size, placement uncertainty, and any approved advisory result status are exposed.

### Step 12 — Review Generated Deliverables Against the Approved Plan

- [x] Check each planned file exists at its exact path and no duplicate/renamed copy of a Unit 1 file was created.
- [x] Review interfaces against approved Functional/NFR Design, story traceability, evidence provenance, deterministic/advisory separation, bounds, privacy, and extension constraints.
- [x] Confirm no new package, public endpoint, persistent student-data store, content logging, networked reviewer, or Unit 2 UI was added.
- [x] Do not execute tests during Code Generation; test execution/build verification belongs to Build and Test.
- [x] Update plan checkboxes immediately as each generation step is completed and update `aidlc-docs/aidlc-state.md`.

## Explicit Exclusions

- Unit 1 public-source adapters and curated catalog repository (already generated).
- Unit 3 conversation/tools and hosted Ollama reviewer call/prompt; Unit 4 UI and session ownership (the original Streamlit decision is superseded by the current FastAPI revision).
- Public source access, hosted services, database/persistence layer, REST API, production deployment, live-source tests, and running tests during Code Generation.
- Unit 2 implements the approved typed advisory-result boundary only; all Ollama reviewer orchestration, prompts, and UI presentation remain in Unit 3/Unit 4.

## Approval Gate

This 12-step plan was explicitly approved on 2026-12-11. It covers Unit 2 contracts, deterministic mapping/validation/planning, sentiment, placement assessment, selected tests, and documentation. The requirements/story and Unit 2 Functional Design scope revisions have been approved. Execute the plan in sequence. Tests will be generated but not executed until Build and Test.
