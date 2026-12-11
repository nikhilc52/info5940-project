# Functional Design Plan: Deterministic Planning and Review Analysis

## Plan Status

Functional Design artifacts are drafted and awaiting explicit team review approval. This unit depends on the approved Unit 1 contracts and curated public data. It covers the approved Unit 2 responsibilities only.

## Unit Context

- **Unit:** Unit 2 — Deterministic Planning and Review Analysis.
- **Dependencies:** Unit 1 typed course, review, requirement, citation, source-result, and catalog coverage contracts; read-only active catalog repository.
- **Stories:** J1-S2 through J1-S5; J2-S1 through J2-S6; J3-S1.
- **Boundary:** Deterministic mapping, plan validation and assembly/refinement, and local review sentiment. No UI, agent/tool choice, external network access, official academic decisions, or student-data persistence.
- **Relevant requirements:** FR-04, FR-09, FR-11 through FR-19, NFR-01 through NFR-03, NFR-05, NFR-13 through NFR-16.

## Execution Steps

- [x] Read Unit 2 definition, dependencies, story map, approved requirements, technical environment, and Unit 1 contracts and artifacts.
- [x] Define mapping inputs, outputs, evidence links, uncertainty states, and matching boundaries.
- [x] Define deterministic plan validation rules and the distinction between verified offerings and future offering assumptions.
- [x] Define bounded plan assembly/refinement behavior and failure/insufficient-data outcomes.
- [x] Define local sentiment derivation boundaries, provenance, and insufficient-data handling without inventing a score scale or evaluation threshold.
- [x] Create business logic, business rules, and domain entity artifacts.
- [x] Validate Markdown structure, references to existing typed contracts, extension applicability, and absence of malformed embedded diagrams.
- [ ] Receive explicit team review approval of the Functional Design artifacts.

## Design Decisions Carried Forward

The existing approved requirements establish informational, cited outputs; the four-semester MVP horizon (with conditional extension up to eight semesters); plan checks for represented requirements, known prerequisites, and forbidden overlaps; local sentiment distinct from source ratings; and an explicit insufficient-data signal. No approved requirement defines a universal course-equivalence algorithm, a sentiment numeric scale, or an optimization objective for choosing among equally feasible schedules. The design therefore preserves uncertainty and evidence instead of inventing those policies.

## Extension Compliance

| Extension | Status | Rationale |
|---|---|---|
| Security Baseline (limited prototype scope) | Compliant | Pure in-process services consume typed Unit 1 data, do not access network destinations, and do not persist student plans. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Property-Based Testing (partial) | Applicable in later implementation | Pure matching, aggregation, and validation predicates are candidates for selected properties; specific implementation tests belong to Code Generation and Build and Test. |
