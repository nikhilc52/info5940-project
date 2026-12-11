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

### `PlacementAssessmentRequest`

Contains the relevant course-sequence context, available sequence evidence, and the minimum student-submitted answers needed to evaluate the assessment. It is transient session data and contains no name, NetID, credentials, or unrelated conversation history.

### `PlacementQuiz`

An in-memory assessment instance with a bounded sequence of 10–15 multiple-choice questions, bounded answer options, an assessment key/rubric, the relevant course-sequence evidence references, completion state, and a session-local identifier. Question and rubric content must be grounded in the identified sequence; the entity is not persisted or logged.

## Result Concepts

### `RequirementMappingResult`

Contains per-program coverage status; deterministic satisfied, remaining, uncertain, unrepresented, and agent-proposed unverified requirement mappings; matched and unmatched courses; findings; and citations for each source-derived assertion. It is explicitly informational rather than an official audit. Agent-proposed prose matches do not count as satisfied absent an explicit supported confirmation.

### `PlanValidationResult`

Contains `validated`, `invalid`, or `indeterminate` status; prerequisite, overlap, requirement-coverage, offering, and data-completeness findings; affected course/requirement locators; and evidence citations. A known unresolved violation cannot coexist with `validated` status.

### `PlanningResult`

Contains a proposed bounded semester plan, per-course rationale factors, assumptions (including future offering assumptions), mapping and validation results, constraints met/unsupported, source issues, and a complete/partial/indeterminate result status. It does not claim official approval or feasibility beyond the evidence checked.

### `ReviewSentimentResult`

Contains a coarse locally derived categorical sentiment (`negative`, `mixed/neutral`, or `positive`) when at least one usable review exists, the usable-review count, citations, and an insufficient-data flag/reason when no usable text exists. Each course uses all available usable reviews; sample size is always displayed, and different sample sizes are not presented as equal evidence. CU Reviews rating/difficulty/workload values remain separate fields and are never overwritten.

### `PlacementAssessmentResult`

Contains a suggested starting course when supported, rationale linked to the student's responses and cited course-sequence evidence, response/completion status, uncertainty or insufficiency findings, and an explicit informational/not-official designation. An incomplete or declined quiz returns an unresolved outcome rather than a suggested verified placement.

### `PlanningFinding`

Identifies a bounded finding category (such as unmatched course, remaining requirement, uncertain mapping, prerequisite issue, forbidden overlap, unknown offering, unsupported constraint, incomplete catalog coverage, or insufficient reviews), affected item, explanation, and zero or more citations.

## Relationships and Invariants

- A mapping request selects zero or more catalog programs; each mapping finding refers to one program/group or user-entered course where applicable.
- A plan contains courses grouped by semester; each planned course refers to a roster record for confirmed course identity and term, or is marked user-proposed/assumed/unverified.
- Validation findings refer to the exact course pair, prerequisite fact, requirement group, or missing source evidence that caused them.
- A sentiment result derives from a bounded set of review records and preserves all contributing review citations.
- A placement result derives from the submitted quiz answers and the associated assessment key/rubric and sequence evidence; it retains citations for factual course-sequence claims.
- Unknown/uncertain catalog evidence is never counted as definitively satisfied.
- Plans with known unresolved prerequisite or overlap violations are never marked validated.
- Derived sentiment is never represented as a source-provided CU Reviews rating.
- Quiz answers and results remain transient and never enter source adapters, logs, or persistent stores.
- Placement results are suggestions only and cannot grant prerequisite clearance or official academic placement.

## Open Implementation Details

For prose-based catalog mapping, the agent may propose candidate matches using context, but these remain unverified and outside deterministic satisfied totals until explicitly confirmed. Explicit structured matches remain deterministic. Sentiment uses the approved coarse categories, one-review minimum, all usable reviews, and visible sample counts. When plans satisfy the same requirements and hard constraints, stated interests/preferences guide ranking; FR-15 still gives graduation progress priority when it competes with career goals.

## Extension Compliance

| Extension | Status | Rationale |
|---|---|---|
| Security Baseline (limited prototype scope) | Compliant | No new endpoint or persistent student-data store; typed bounded in-process inputs and explicit provenance are retained. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Property-Based Testing (partial) | Applicable in later stages | Invariants are captured for selected pure-function properties; no property tests are run in Functional Design. |
