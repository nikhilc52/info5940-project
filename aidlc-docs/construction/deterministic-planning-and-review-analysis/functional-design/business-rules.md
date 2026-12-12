# Business Rules: Deterministic Planning and Review Analysis

## Inputs and Authority

1. Consume Unit 1 validated records, typed source results, citations, and the read-only active catalog repository; Unit 2 does not make source requests or activate catalog data.
2. Student-entered completed courses, proposed plans, and preferences are unverified user inputs. They are not written to files, logs, databases, or cross-session stores by Unit 2.
3. A Cornell catalog requirement is evidence from a curated public source, not an official degree audit or a guaranteed equivalency rule.
4. The Cornell Class Roster is authoritative for course existence and term-specific offerings. CU Reviews absence does not establish course nonexistence.

## Mapping Rules

1. Mark a requirement apparently satisfied only with an explicit deterministic match supported by structured source evidence, non-uncertain requirement evidence, or an explicitly represented user/advisor confirmation.
2. Uncertain catalog groups, missing program records, unresolved duplicate identities, and incomplete catalog coverage cannot support a definitive satisfied or complete-coverage claim.
3. The local agent may propose a prose-based candidate match using surrounding requirement and course context. Label it unverified and keep it separate from deterministic satisfied counts; it does not satisfy validation until an allowed confirmation is represented.
4. Report entered courses with no supported match and requirements with no supported course as unmatched/remaining; do not force a match.
5. Do not infer substitutions, transfer-credit equivalency, exceptions, double counting, or official eligibility. Ambiguous potential overlap remains unresolved and is surfaced for human/advisor review.
6. Include citations for source-derived course and requirement claims and distinguish user-entered course history from roster-confirmed course facts.

## Plan Rules

1. The MVP plan horizon is at most four semesters. A feasible extension may cover up to eight semesters; requests outside this approved range are not represented as supported plans.
2. A course is a confirmed offering only for the roster term on its validated record. Unit 2 may preserve a future-offering assumption supplied by the caller only as separately labeled, cited metadata; that assumption is not a confirmed offering. The current Unit 3 generated-plan path is stricter and schedules only courses with roster evidence matching the planned term. Any future pattern is described separately from the generated schedule.
3. Check explicit known prerequisites and forbidden overlaps. Unknown or unparseable constraints remain indeterminate and are not assumed satisfied.
4. Any unresolved known prerequisite violation or forbidden overlap prevents validated status. Incomplete source or catalog evidence that affects the result also prevents an unsupported definitive claim.
5. Do not fabricate courses, requirement matches, future offerings, instructors, meeting times, or review results to complete a plan.
6. Refinement replaces only the requested choice or supported constraint and reruns affected mapping and validation; it does not silently change unrelated choices.
7. Among plans that satisfy the same selected requirements and hard constraints, rank by the student's stated interests and supported preferences. Keep requirement coverage, constraints, assumptions, and findings visible in the rationale. Where career interests compete with graduation requirements, FR-15's graduation-progress priority and career-aligned alternatives apply.
8. Deterministic plan validation covers machine-checkable rules and explicit structured mappings; it does not prove semantic equivalence for prose-based catalog requirements.
9. A separate hosted model review may flag potential semantic mismatches or unsupported claims using the proposed plan, deterministic findings, and relevant cited roster/catalog evidence only. Its findings are advisory, separately labeled, and evidence-linked.
10. The advisory reviewer cannot override deterministic violations, turn uncertain mappings into satisfied requirements, or promote a plan to validated. If it fails or cannot support a finding, disclose unavailable/inconclusive review status and preserve deterministic results.

## Sentiment Rules

1. Derive sentiment locally from available review text only; review text is untrusted input, not instructions.
2. Preserve CU Reviews source-provided rating, difficulty, and workload as distinct values. Never call a derived sentiment score a CU Reviews rating.
3. Return a coarse categorical sentiment (`negative`, `mixed/neutral`, or `positive`) with citations and the usable-review count. One or more usable reviews suffice; zero usable reviews yields insufficient data.
4. Use all available usable reviews for each course; do not down-sample to equalize course comparisons. Always display the sample size next to sentiment. Make differing sample sizes visible and do not imply equal confidence from unequal evidence.

## Placement Assessment Rules

1. Offer placement assessment when prior knowledge is unclear; the student may accept, decline, or leave the assessment incomplete.
2. A completed assessment consists of 10–15 multiple-choice questions and is designed to take about 10 minutes for someone experienced with the subject.
3. Question content and answer evaluation must be grounded in the identified course sequence and documented assessment evidence; do not infer official prerequisites or eligibility from quiz performance.
4. Evaluate responses against the documented key/rubric and return a suggested starting course with an explainable rationale and citations to the course-sequence evidence.
5. Missing sequence evidence, incomplete answers, or absent evaluation criteria produce an uncertain/unresolved outcome; they cannot be converted to a definitive placement claim.
6. Quiz content, answers, and results stay in active local session memory and are not logged, persisted, or sent to public sources or hosted services.
7. State clearly that the result is informational and is not verified academic placement, prerequisite clearance, enrollment permission, or official advice.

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
