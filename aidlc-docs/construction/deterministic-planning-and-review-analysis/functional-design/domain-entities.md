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

A Unit 3-generated in-memory assessment instance with 10–15 multiple-choice questions, bounded answer options, a matching answer key/score-band rubric, relevant course-sequence evidence references, completion state, and a session-local identifier. Unit 3 generates it from supplied sequence evidence; Unit 4 holds it in active session state and displays questions/choices without revealing the key/rubric; Unit 2 consumes it for deterministic answer scoring. The entity is not persisted or logged.

## Result Concepts

### `RequirementMappingResult`

Contains per-program coverage status; deterministic satisfied, remaining, uncertain, unrepresented, and agent-proposed unverified requirement mappings; matched and unmatched courses; findings; and citations for each source-derived assertion. It is explicitly informational rather than an official audit. Agent-proposed prose matches do not count as satisfied absent an explicit supported confirmation.

### `PlanValidationResult`

Contains deterministic status (`passed`, `failed`, or `indeterminate`) for machine-checkable prerequisite, overlap, and explicit structured requirement rules; affected course/requirement locators; and evidence citations. It does not claim to verify semantic fit to prose-based requirements. A known violation cannot coexist with a passing status.

### `AdvisoryPlanReviewResult`

Contains reviewer status (`completed`, `inconclusive`, or `unavailable`), possible semantic requirement-fit concerns, unsupported plan claims, evidence gaps, references to the supplied roster/catalog evidence, and a clear advisory designation. It is returned separately from `PlanValidationResult`; it cannot override deterministic status or establish validation.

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
- Deterministic validation findings refer to the exact course pair, prerequisite fact, structured requirement rule, or missing source evidence that caused them.
- Advisory reviewer findings refer only to supplied plan context and evidence, carry citations/evidence references or an uncertainty label, and remain distinct from deterministic findings.
- A sentiment result derives from a bounded set of review records and preserves all contributing review citations.
- A placement result derives from the submitted quiz answers and the associated assessment key/rubric and sequence evidence; it retains citations for factual course-sequence claims.
- Unknown/uncertain catalog evidence is never counted as definitively satisfied.
- Plans with known unresolved prerequisite or overlap violations are never marked validated.
- Advisory review cannot erase deterministic failures or independently mark a plan validated.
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
