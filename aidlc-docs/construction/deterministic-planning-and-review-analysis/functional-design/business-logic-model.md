# Business Logic Model: Deterministic Planning and Review Analysis

## Purpose and Boundary

Unit 2 consumes Unit 1's validated public course/review records and reviewed curated requirements. It returns deterministic, typed progress, plan-checking, planning, and locally derived sentiment results. It does not retrieve data, mutate catalog snapshots, choose agent tools, render a UI, persist student data, or make official academic determinations. Student-supplied completed courses and constraints are inputs to in-memory requests only.

## Placement Assessment

1. Accept a `PlacementAssessmentRequest` only when the student has opted into placement support because prior knowledge is unclear. Unit 3 generates and delivers the quiz from relevant course-sequence evidence; Unit 2 receives the generated quiz/key/rubric, answers, and sequence evidence with only the minimum context needed for assessment.
2. Unit 3 generates the quiz and matching key/rubric from supplied course-sequence evidence and orchestrates multi-turn delivery; Unit 4 renders questions and holds the quiz packet and answers during the active session; Unit 2 evaluates completed answers deterministically. The delivered assessment has 10–15 multiple-choice questions and is designed to take about 10 minutes for someone experienced with the subject. Questions, answer options, and evaluation criteria must be tied to relevant course-sequence learning evidence; do not invent course facts or present unsupported material as course requirements.
3. Unit 4 holds the generated quiz packet and submitted answers in active local session memory. Unit 2 receives the packet, answers, and needed sequence evidence for evaluation but does not persist or log them or send them to external data services.
4. Evaluate submitted answers against the assessment's documented answer key/rubric and relevant sequence evidence. The rubric and progression from demonstrated topic coverage to candidate starting courses must be reviewable and consistent across equivalent inputs. Return a suggested starting course with an explainable rationale tied to demonstrated topic coverage and sequence evidence.
5. Return uncertainty when the evidence, sequence data, answer key, or response completeness is insufficient. A student may decline or leave the quiz incomplete; in that case return an unresolved outcome and allow the caller to ask for background or explain that placement remains uncertain.
6. Treat the result as an informational starting-point suggestion only. It does not verify prerequisite completion, eligibility, enrollment permission, or official academic placement.

## Requirement Progress Mapping

1. Validate selected program identifiers and normalize the student's entered course identifiers according to explicit domain rules; preserve original input for display and uncertainty reporting.
2. Load only the selected programs from the read-only active curated repository. If a program is absent or coverage is incomplete, return an explicit unknown/uncertain outcome with the repository coverage evidence; do not interpret absence as an empty requirement set.
3. Deterministic rules may establish a match where the catalog data provides an explicit course identifier/list or clear structured constraint. For prose-based requirements, the local agent may assess surrounding context and propose candidate matches; the agent's interpretation is not authoritative evidence.
4. Keep agent-proposed prose matches as `unverified`/candidate mappings with the requirement excerpt and course evidence. They do not count as satisfied in deterministic totals or plan validation until confirmed by a supported deterministic rule or a user/advisor confirmation represented explicitly in the request.
5. Do not infer substitutions, transfer credit, concurrent enrollment, exceptions, or official equivalency. Preserve one-to-many or ambiguous matches for review rather than double-counting them.
6. Return deterministic matches, agent-proposed candidates, unmatched entered courses, represented satisfied and remaining groups, coverage limitations, and citations as distinct categories. The output is informational and not a degree audit.

## Plan Validation

1. Validate each planned course against Unit 1 course records and the semester context. Only a roster record retrieved for that semester is a confirmed offering for that semester.
2. Check known prerequisites against completed and earlier planned courses only when the prerequisite information is sufficiently explicit to evaluate. Unparsed or unavailable prerequisite information is reported as unknown; it is not treated as proof of satisfaction.
3. Check forbidden overlaps when source records provide the relevant overlap identifiers and planned term placement makes the conflict testable.
4. Compare the plan with selected represented program requirements using the mapping rules. Expose missing or uncertain catalog coverage and unsupported requirements; do not claim complete degree coverage from incomplete evidence.
5. Report deterministic findings with the affected course/requirement and supporting citations. Deterministic status describes only machine-checkable rules and explicit structured mappings; do not claim it confirms semantic fit to catalog prose. Preserve invalid or indeterminate outcomes and never suppress a known violation.
6. After deterministic validation, Unit 3 makes a separate hosted model-review pass using only the proposed plan, deterministic findings, and relevant Unit 1 roster/catalog evidence. The reviewer may identify possible semantic requirement mismatches, unsupported plan claims, or evidence gaps and must cite supplied evidence or mark the concern uncertain.
7. Store and present Plan Evidence Review Agent findings separately from deterministic validation. The reviewer cannot override a deterministic violation, promote an unverified mapping to satisfied, or establish a validated status. If the reviewer is unavailable, incomplete, or inconclusive, preserve deterministic results and disclose that the advisory review did not complete or resolve the concern.

## Plan Assembly and Refinement

1. Accept a bounded horizon of up to four semesters for the MVP. A request to extend beyond four and up to eight semesters is handled only when the caller marks it feasible to evaluate; otherwise explain the horizon limitation.
2. Assemble or revise candidate semester plans from caller-provided course candidates and supported constraints, then invoke mapping and validation on the resulting proposal.
3. Respect required/preferred constraints when supported by source data. Separate hard invalidating constraints from preferences; unsupported preferences remain disclosed and are not claimed as satisfied.
4. For current/upcoming terms, identify confirmed roster offerings separately from future assumptions. Unit 2 may carry a caller-supplied future-offering assumption only as a cited, explicitly labeled possibility, never as confirmed evidence. The current Unit 3 generated-plan path schedules only courses with roster records matching their planned term; any future pattern is described separately from that schedule.
5. Return the proposed plan, rationale inputs, coverage, validation findings, assumptions, and unavailable-data issues. If evidence cannot support a feasible plan, return an incomplete/indeterminate result instead of inventing courses or silently relaxing constraints.
6. On refinement, retain unchanged context supplied by the caller, replace the requested course/constraint, and rerun affected deterministic checks and the separate advisory review. The service does not silently alter unrelated courses or constraints.

## Review Sentiment

1. Accept only validated review records and use review text locally; never send it to an external model/service.
2. Keep CU Reviews source ratings, difficulty, and workload separate from derived sentiment. Sentiment is an analysis of available text, not a transformed source rating.
3. Return a general categorical sentiment (`negative`, `mixed/neutral`, or `positive`) rather than a numeric score. Include the number of usable reviews and source citations; do not imply precision, statistical confidence, or comparability beyond this coarse summary.
4. Return sentiment whenever at least one usable review exists. With no usable text, return insufficient data. Preserve partial-result status and source issues.
5. Use all available usable reviews for each course independently and display each course's sample size in every summary or comparison. Do not down-sample courses to equalize counts. Explain that scores with different sample sizes have differing amounts of evidence; do not imply equal confidence.

## Error and Uncertainty Behavior

- Missing programs, incomplete catalog coverage, ambiguous course matches, unparseable prerequisites, absent review text, and unsupported constraints remain typed findings or indeterminate status.
- Valid independent inputs remain usable when another input has a validation issue; each omitted/uncertain item is identified.
- No recommendation is described as official eligibility, placement, degree audit, or graduation clearance.
- Every source-derived course or requirement assertion carries its Unit 1 citation; derived sentiment carries citations to the reviewed source records.
- Placement outcomes cite the course-sequence evidence used; quiz answers are student input, not a source citation, and remain transient.

## Testable Properties

- Adding an unrelated entered course cannot change the status of a requirement that has no supported match to it.
- An uncertain requirement group is never counted as definitively satisfied.
- A plan with a known unresolved prerequisite violation or forbidden overlap is never returned as validated.
- Advisory review findings cannot change deterministic plan-validation status or suppress deterministic violations.
- Each asserted advisory concern references supplied roster/catalog evidence or is marked uncertain; no unsupported course/requirement fact is invented.
- A roster offering is confirmed only for its returned term; a future offering is labeled as an assumption or unknown.
- Replacing one course during refinement leaves unrelated caller-supplied course choices unchanged, apart from deterministic findings recalculated from the revised plan.
- Derived sentiment never overwrites or relabels CU Reviews source ratings; empty usable text produces insufficient data; every result displays its usable-review sample size.
- An incomplete or declined placement quiz never produces a verified placement outcome.
- A placement suggestion cites the relevant sequence evidence and is never represented as official eligibility or enrollment approval.

## Extension Compliance

| Extension / rule | Status | Rationale |
|---|---|---|
| Security Baseline (limited prototype scope) | Compliant | In-process typed inputs; no network, credentials, student-data persistence, or execution of review text. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Property-Based Testing (partial) — PBT-03 | Applicable | The listed pure invariants are suitable for selected generated-input tests in implementation. |
| Property-Based Testing (partial) — PBT-07 / PBT-08 | Applicable in implementation | Use domain-specific strategies and reproducible shrinking for selected properties; no tests are run at this design stage. |
| Other partial PBT controls | N/A where outside selected scope | No serializer round-trip or stateful external service behavior is introduced by Unit 2. |
