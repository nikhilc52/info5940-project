# Functional Design Plan: Deterministic Planning and Review Analysis

## Plan Status

Functional Design artifacts were explicitly approved by the team on 2026-12-11, including the later revision separating deterministic checks from the advisory plan reviewer. This unit depends on the approved Unit 1 contracts and curated public data and covers the approved Unit 2 responsibilities only.

## Unit Context

- **Unit:** Unit 2 — Deterministic Planning and Review Analysis.
- **Dependencies:** Unit 1 typed course, review, requirement, citation, source-result, and catalog coverage contracts; read-only active catalog repository.
- **Stories:** J1-S2 through J1-S5; J2-S1 through J2-S6; J3-S1.
- **Boundary:** Placement answer assessment plus deterministic mapping, plan validation and assembly/refinement, and local review sentiment. Unit 3 owns agent conversation/tool orchestration; Unit 4 owns the student-facing UI and session state. No external source access, official academic decisions, or student-data persistence.
- **Relevant requirements:** FR-04, FR-09, FR-11 through FR-19, NFR-01 through NFR-03, NFR-05, NFR-13 through NFR-16.

## Execution Steps

- [x] Read Unit 2 definition, dependencies, story map, approved requirements, technical environment, and Unit 1 contracts and artifacts.
- [x] Define mapping inputs, outputs, evidence links, uncertainty states, and matching boundaries.
- [x] Define deterministic plan validation rules and the distinction between verified offerings and future offering assumptions.
- [x] Define bounded plan assembly/refinement behavior and failure/insufficient-data outcomes.
- [x] Define local sentiment derivation boundaries, provenance, and insufficient-data handling without inventing a score scale or evaluation threshold.
- [x] Define Unit 2 placement answer assessment, evidence, outcome, uncertainty, and boundary with Unit 3 orchestration and Unit 4 UI/session handling.
- [x] Create business logic, business rules, and domain entity artifacts.
- [x] Validate Markdown structure, references to existing typed contracts, extension applicability, and absence of malformed embedded diagrams.
- [x] Create a dedicated review question file for the unresolved course-matching, sentiment, and plan-selection decisions.
- [x] Record and assess the team's four answers; reconcile prose interpretation with deterministic validation and FR-15's graduation priority.
- [x] Record the sample-size clarification and update sentiment behavior to use all available reviews while always showing each sample size.
- [x] Update Functional Design artifacts with the selected matching boundary, sentiment categories/minimum, visible sample size, and preference-based tie-breaking.
- [x] Receive explicit team review approval of the updated Functional Design artifacts; approval is recorded in the audit trail and project state.

## Design Decisions Carried Forward

The approved requirements establish a 10–15 question placement assessment designed for about 10 minutes, with a suggested starting course and explainable rationale; informational cited outputs; the four-semester MVP horizon (with conditional extension up to eight semesters); plan checks for represented requirements, known prerequisites, and forbidden overlaps; local categorical sentiment distinct from source ratings; and an explicit insufficient-data signal. Unit 2 evaluates answers; Unit 3 coordinates agent interaction and quiz delivery; Unit 4 owns the UI and active session state. The team-approved mapping, sentiment, sample-size, and plan tie-break decisions are recorded in the review question file. The assessment key/rubric and course-sequence evidence must be explicit and reviewable; insufficient evidence yields uncertainty, never official placement.

## Extension Compliance

| Extension | Status | Rationale |
|---|---|---|
| Security Baseline (limited prototype scope) | Compliant | Pure in-process services consume typed Unit 1 data, do not access network destinations, and do not persist student plans. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Property-Based Testing (partial) | Applicable in later implementation | Pure matching, aggregation, and validation predicates are candidates for selected properties; specific implementation tests belong to Code Generation and Build and Test. |
