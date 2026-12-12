# Design-to-Upstream Reconciliation Plan

## Objective

Review the approved final design artifacts for each of the four units, then propagate substantiated upstream changes to the approved requirements and user stories while preserving approved scope and traceability.

## Unit Set

1. Shared Contracts and Public Data Foundations
2. Deterministic Planning and Review Analysis
3. Agent Orchestration and Fixed Tools
4. Streamlit Experience and Session Integration — use the approved FastAPI revisions as canonical; treat the earlier Streamlit implementation/design as superseded where state or revision notes say so.

## Steps

- [ ] **Confirm canonical artifacts.** Reconcile unit folders, final design files, revision notes, approval records, and current state. Identify superseded files and any missing expected final artifact.
- [ ] **Review each unit’s final designs.** Read functional design, NFR requirements, and NFR design for Units 1–4, plus any applicable infrastructure design. Extract only product-level behavior, constraints, or quality commitments that affect upstream intent.
- [ ] **Build a traceability comparison.** Map design findings to FR/NFR entries, user stories, acceptance criteria, and the unit/story map. Classify each finding as already covered, upstream gap, conflict, or design-only detail.
- [ ] **Resolve propagation scope.** Carry forward only decisions already approved in the final designs. Keep implementation choices in unit designs unless they change product behavior, quality commitments, supported scope, or user-visible acceptance criteria.
- [ ] **Update upstream artifacts.** Edit requirements and stories where the comparison shows a real gap or contradiction; update requirement references, acceptance criteria, and the unit/story map as needed. Preserve existing IDs where possible and document any justified new or changed IDs.
- [ ] **Reconcile workflow records.** Update relevant plan checkboxes, state/status notes, and the append-only audit trail so the completed review and each propagated change are traceable.
- [ ] **Validate the result.** Check requirement/story/design consistency, references, Markdown structure, and that superseded Unit 4 content was not reintroduced. Report changes and any unresolved conflicts. This documentation-only task does not include code changes or test execution.

## Execution Order

Review Units 1–4 in dependency order: Shared Contracts and Public Data Foundations; Deterministic Planning and Review Analysis; Agent Orchestration and Fixed Tools; Unit 4 interface and session integration. Consolidate findings before editing upstream documents to avoid inconsistent partial propagation.

## Completion Criteria

- All four units’ canonical final design artifacts are accounted for.
- Every design-level change with upstream impact is reflected in requirements and/or stories, or explicitly recorded as already covered or design-only.
- Requirements, stories, acceptance criteria, and the unit/story map remain mutually consistent.
- State and audit records accurately reflect the completed reconciliation.

