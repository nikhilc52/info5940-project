# Domain Entities: Deterministic Planning and Review Analysis

## Modeling Conventions

- Unit 2 request/result entities are immutable, bounded, typed records consistent with the Unit 1 Pydantic contracts.
- Every source-derived fact retains its Unit 1 `SourceCitation`; user-entered facts are identified as user supplied and are not presented as source verified.
- Student plan and course history values are transient request data and are never persisted by Unit 2.
- Domain services return findings and uncertainty as data rather than relying on uncaught exceptions for expected missing or conflicting information.

## Input Concepts

### `RequirementMappingRequest`

Contains selected program identifiers, user-entered completed courses and any proposed courses, the active catalog repository/coverage context, and bounded optional matching context. It contains no name, NetID, credential, or conversation. The exact shared-contract field shape remains the approved interface for later implementation design.

### `PlanValidationRequest`

Contains a bounded semester plan, completed-course inputs, selected programs, relevant Unit 1 roster/catalog records, and the constraints the caller asks to validate. Each planned item retains its term and source/user-input provenance.

### `PlanningRequest`

Contains goals, selected programs, completed courses, candidate course records, supported constraints, requested horizon, and either a new-plan or refinement operation. Personalization context is passed in memory only.

### `ReviewSentimentRequest`

Contains a bounded sequence of validated `ReviewRecord` inputs, preserving their citations and source-provided rating fields separately from text analysis.

## Result Concepts

### `RequirementMappingResult`

Contains per-program coverage status; apparently satisfied, remaining, uncertain, and unrepresented requirement groups; matched and unmatched courses; findings; and citations for each source-derived assertion. It is explicitly informational rather than an official audit.

### `PlanValidationResult`

Contains `validated`, `invalid`, or `indeterminate` status; prerequisite, overlap, requirement-coverage, offering, and data-completeness findings; affected course/requirement locators; and evidence citations. A known unresolved violation cannot coexist with `validated` status.

### `PlanningResult`

Contains a proposed bounded semester plan, per-course rationale factors, assumptions (including future offering assumptions), mapping and validation results, constraints met/unsupported, source issues, and a complete/partial/indeterminate result status. It does not claim official approval or feasibility beyond the evidence checked.

### `ReviewSentimentResult`

Contains a locally derived score when evidence meets the explicitly configured minimum, the declared numeric scale, usable review count, citations, and an insufficient-data flag/reason. CU Reviews rating/difficulty/workload values remain separate fields and are never overwritten by the derived result.

### `PlanningFinding`

Identifies a bounded finding category (such as unmatched course, remaining requirement, uncertain mapping, prerequisite issue, forbidden overlap, unknown offering, unsupported constraint, incomplete catalog coverage, or insufficient reviews), affected item, explanation, and zero or more citations.

## Relationships and Invariants

- A mapping request selects zero or more catalog programs; each mapping finding refers to one program/group or user-entered course where applicable.
- A plan contains courses grouped by semester; each planned course refers to a roster record for confirmed course identity and term, or is marked user-proposed/assumed/unverified.
- Validation findings refer to the exact course pair, prerequisite fact, requirement group, or missing source evidence that caused them.
- A sentiment result derives from a bounded set of review records and preserves all contributing review citations.
- Unknown/uncertain catalog evidence is never counted as definitively satisfied.
- Plans with known unresolved prerequisite or overlap violations are never marked validated.
- Derived sentiment is never represented as a source-provided CU Reviews rating.

## Open Implementation Details

Approved project artifacts do not currently define a machine-readable equivalency grammar for catalog prose, a numeric sentiment scale, a minimum evidence threshold, or an objective for optimizing among equally valid plans. Code generation must define these only through an explicit reviewed design or clarification and preserve conservative behavior where no rule exists.

## Extension Compliance

| Extension | Status | Rationale |
|---|---|---|
| Security Baseline (limited prototype scope) | Compliant | No new endpoint or persistent student-data store; typed bounded in-process inputs and explicit provenance are retained. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Property-Based Testing (partial) | Applicable in later stages | Invariants are captured for selected pure-function properties; no property tests are run in Functional Design. |
