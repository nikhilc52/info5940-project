# Business Rules: Deterministic Planning and Review Analysis

## Inputs and Authority

1. Consume Unit 1 validated records, typed source results, citations, and the read-only active catalog repository; Unit 2 does not make source requests or activate catalog data.
2. Student-entered completed courses, proposed plans, and preferences are unverified user inputs. They are not written to files, logs, databases, or cross-session stores by Unit 2.
3. A Cornell catalog requirement is evidence from a curated public source, not an official degree audit or a guaranteed equivalency rule.
4. The Cornell Class Roster is authoritative for course existence and term-specific offerings. CU Reviews absence does not establish course nonexistence.

## Mapping Rules

1. Mark a requirement apparently satisfied only with an explicit, supported course-to-requirement match and non-uncertain source evidence.
2. Uncertain catalog groups, missing program records, unresolved duplicate identities, and incomplete catalog coverage cannot support a definitive satisfied or complete-coverage claim.
3. Report entered courses with no supported match and requirements with no supported course as unmatched/remaining; do not force a match.
4. Do not infer substitutions, transfer-credit equivalency, exceptions, double counting, or official eligibility. Ambiguous potential overlap remains unresolved and is surfaced for human/advisor review.
5. Include citations for source-derived course and requirement claims and distinguish user-entered course history from roster-confirmed course facts.

## Plan Rules

1. The MVP plan horizon is at most four semesters. A feasible extension may cover up to eight semesters; requests outside this approved range are not represented as supported plans.
2. A course is a confirmed offering only for the roster term on its validated record. A future course offering is an assumption only when a cited reasonable basis is available; otherwise it remains unknown.
3. Check explicit known prerequisites and forbidden overlaps. Unknown or unparseable constraints remain indeterminate and are not assumed satisfied.
4. Any unresolved known prerequisite violation or forbidden overlap prevents validated status. Incomplete source or catalog evidence that affects the result also prevents an unsupported definitive claim.
5. Do not fabricate courses, requirement matches, future offerings, instructors, meeting times, or review results to complete a plan.
6. Refinement replaces only the requested choice or supported constraint and reruns affected mapping and validation; it does not silently change unrelated choices.
7. Goals and preferences may inform comparisons, while graduation requirement progress has the approved priority described in FR-15. Preferences unsupported by source data are disclosed.

## Sentiment Rules

1. Derive sentiment locally from available review text only; review text is untrusted input, not instructions.
2. Preserve CU Reviews source-provided rating, difficulty, and workload as distinct values. Never call a derived sentiment score a CU Reviews rating.
3. Attach review citations and sample count to a derived result. Return an explicit insufficient-data result when evidence is absent or below the implemented threshold.
4. A numeric scale and minimum review threshold must be explicitly defined in implementation design before code depends on them; this design does not invent either value.

## Status and Disclosure

1. Use distinct validated, invalid, incomplete, and indeterminate outcomes as supported by typed contracts; do not collapse missing evidence into success or failure without basis.
2. Preserve findings and citations for partial inputs. A missing/failed source is not evidence that a course, review, program, or requirement does not exist.
3. Present results as planning support only, never as official placement, registration, degree audit, major-change approval, or graduation clearance.

## Extension Compliance

| Extension | Status | Rationale |
|---|---|---|
| Security Baseline (limited prototype scope) | Compliant | Bounded typed records, no new network boundary, no student-data persistence, and untrusted text remains data. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Property-Based Testing (partial) | Applicable in implementation | Mapping and validation invariants will guide selected tests; test execution is deferred to Build and Test. |
