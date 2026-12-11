# Business Logic Model: Deterministic Planning and Review Analysis

## Purpose and Boundary

Unit 2 consumes Unit 1's validated public course/review records and reviewed curated requirements. It returns deterministic, typed progress, plan-checking, planning, and locally derived sentiment results. It does not retrieve data, mutate catalog snapshots, choose agent tools, render a UI, persist student data, or make official academic determinations. Student-supplied completed courses and constraints are inputs to in-memory requests only.

## Requirement Progress Mapping

1. Validate selected program identifiers and normalize the student's entered course identifiers according to explicit domain rules; preserve original input for display and uncertainty reporting.
2. Load only the selected programs from the read-only active curated repository. If a program is absent or coverage is incomplete, return an explicit unknown/uncertain outcome with the repository coverage evidence; do not interpret absence as an empty requirement set.
3. Compare entered courses with requirement groups only when a deterministic match is supported by available structured data or an explicitly defined rule. Unit 1's source text alone is evidence, not a machine-readable equivalency rule.
4. Mark a group apparently satisfied only when an explicit match is supported and its evidence is not uncertain. Otherwise report it remaining, unmatched, or uncertain with the reason and catalog citation.
5. Do not infer substitutions, transfer credit, concurrent enrollment, exceptions, or official equivalency. Preserve a one-to-many or ambiguous match as unresolved for human/advisor confirmation rather than double-counting it.
6. Return matched and unmatched entered courses, represented satisfied and remaining groups, coverage limitations, and per-result citations. The output is informational and not a degree audit.

## Plan Validation

1. Validate each planned course against Unit 1 course records and the semester context. Only a roster record retrieved for that semester is a confirmed offering for that semester.
2. Check known prerequisites against completed and earlier planned courses only when the prerequisite information is sufficiently explicit to evaluate. Unparsed or unavailable prerequisite information is reported as unknown; it is not treated as proof of satisfaction.
3. Check forbidden overlaps when source records provide the relevant overlap identifiers and planned term placement makes the conflict testable.
4. Compare the plan with selected represented program requirements using the mapping rules. Expose missing or uncertain catalog coverage and unsupported requirements; do not claim complete degree coverage from incomplete evidence.
5. Report findings with the affected course/requirement and supporting citations. Status may be validated only when all applicable checks pass and no unresolved violation or material uncertainty blocks that claim. Otherwise return invalid or indeterminate with findings; never suppress a known violation.

## Plan Assembly and Refinement

1. Accept a bounded horizon of up to four semesters for the MVP. A request to extend beyond four and up to eight semesters is handled only when the caller marks it feasible to evaluate; otherwise explain the horizon limitation.
2. Assemble or revise candidate semester plans from caller-provided course candidates and supported constraints, then invoke mapping and validation on the resulting proposal.
3. Respect required/preferred constraints when supported by source data. Separate hard invalidating constraints from preferences; unsupported preferences remain disclosed and are not claimed as satisfied.
4. For current/upcoming terms, identify confirmed roster offerings separately from future assumptions. A future offering can be described as an assumption only when the request supplies a reasonable cited basis, such as a consistent recent pattern; never label it confirmed.
5. Return the proposed plan, rationale inputs, coverage, validation findings, assumptions, and unavailable-data issues. If evidence cannot support a feasible plan, return an incomplete/indeterminate result instead of inventing courses or silently relaxing constraints.
6. On refinement, retain unchanged context supplied by the caller, replace the requested course/constraint, and rerun affected checks. The service does not silently alter unrelated courses or constraints.

## Review Sentiment

1. Accept only validated review records and use review text locally; never send it to an external model/service.
2. Keep CU Reviews source ratings, difficulty, and workload separate from derived sentiment. Sentiment is an analysis of available text, not a transformed source rating.
3. Return the derived score with a clearly defined implementation scale, sample count, source citations, and an insufficient-data indicator. Do not claim statistical confidence or comparability beyond the implemented method.
4. With no usable text or too little evidence under the implemented minimum, return insufficient data and no misleading score. Preserve source issues and partial-result status.
5. The numeric scale and minimum evidence threshold require explicit implementation design in the next applicable stage if they are not already defined by an approved project artifact; they must not be invented silently.

## Error and Uncertainty Behavior

- Missing programs, incomplete catalog coverage, ambiguous course matches, unparseable prerequisites, absent review text, and unsupported constraints remain typed findings or indeterminate status.
- Valid independent inputs remain usable when another input has a validation issue; each omitted/uncertain item is identified.
- No recommendation is described as official eligibility, placement, degree audit, or graduation clearance.
- Every source-derived course or requirement assertion carries its Unit 1 citation; derived sentiment carries citations to the reviewed source records.

## Testable Properties

- Adding an unrelated entered course cannot change the status of a requirement that has no supported match to it.
- An uncertain requirement group is never counted as definitively satisfied.
- A plan with a known unresolved prerequisite violation or forbidden overlap is never returned as validated.
- A roster offering is confirmed only for its returned term; a future offering is labeled as an assumption or unknown.
- Replacing one course during refinement leaves unrelated caller-supplied course choices unchanged, apart from deterministic findings recalculated from the revised plan.
- Derived sentiment never overwrites or relabels CU Reviews source ratings; empty usable text produces insufficient data.

## Extension Compliance

| Extension / rule | Status | Rationale |
|---|---|---|
| Security Baseline (limited prototype scope) | Compliant | In-process typed inputs; no network, credentials, student-data persistence, or execution of review text. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Property-Based Testing (partial) — PBT-03 | Applicable | The listed pure invariants are suitable for selected generated-input tests in implementation. |
| Property-Based Testing (partial) — PBT-07 / PBT-08 | Applicable in implementation | Use domain-specific strategies and reproducible shrinking for selected properties; no tests are run at this design stage. |
| Other partial PBT controls | N/A where outside selected scope | No serializer round-trip or stateful external service behavior is introduced by Unit 2. |
