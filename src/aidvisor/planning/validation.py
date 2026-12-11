"""Machine-checkable plan rules; prose semantics remain advisory."""

from __future__ import annotations

from itertools import combinations

from shared_contracts_and_public_data_foundations.contracts import SourceCitation

from .contracts import (
    PlanValidationFinding,
    PlanValidationRequest,
    PlanValidationResult,
)


def _citations(values: list[SourceCitation]) -> tuple[SourceCitation, ...]:
    unique: dict[tuple[str, str, str | None], SourceCitation] = {}
    for citation in values:
        unique.setdefault((citation.source_name, citation.url, citation.source_locator), citation)
    return tuple(unique.values())


def validate_plan(request: PlanValidationRequest) -> PlanValidationResult:
    """Evaluate explicit prerequisite, overlap, and structured requirement rules."""
    findings: list[PlanValidationFinding] = []
    citations: list[SourceCitation] = []
    by_code: dict[str, list[int]] = {}
    for planned in request.courses:
        by_code.setdefault(planned.course_code, []).append(planned.semester_index)
        if planned.record:
            citations.append(planned.record.citation)
        if planned.assumption_citation:
            citations.append(planned.assumption_citation)

        if planned.record is None:
            findings.append(PlanValidationFinding(
                code="course_unverified",
                severity="indeterminate",
                message=f"No roster record was supplied for {planned.course_code}.",
                course_codes=(planned.course_code,),
                semester_indices=(planned.semester_index,),
            ))
        elif planned.provenance == "assumed":
            findings.append(PlanValidationFinding(
                code="unknown_offering",
                severity="indeterminate",
                message=f"{planned.course_code} is an assumed offering, not a roster-confirmed offering for the requested term.",
                course_codes=(planned.course_code,),
                semester_indices=(planned.semester_index,),
                citations=(planned.record.citation, planned.assumption_citation),
            ))
        elif planned.provenance == "user_proposed":
            findings.append(PlanValidationFinding(
                code="unknown_offering",
                severity="indeterminate",
                message=f"{planned.course_code} is user-proposed and is not a roster-confirmed offering for the requested term.",
                course_codes=(planned.course_code,),
                semester_indices=(planned.semester_index,),
                citations=(planned.record.citation,),
            ))

    for course_code, semesters in by_code.items():
        if len(semesters) > 1 and len(set(semesters)) < len(semesters):
            findings.append(PlanValidationFinding(
                code="duplicate_course",
                severity="violation",
                message=f"{course_code} appears more than once in the same semester.",
                course_codes=(course_code,),
                semester_indices=tuple(sorted(set(semesters))),
            ))

    rules_by_course: dict[str, list] = {}
    for rule in request.prerequisite_rules:
        rules_by_course.setdefault(rule.course_code, []).append(rule)
        citations.append(rule.citation)

    for planned in request.courses:
        rules = rules_by_course.get(planned.course_code, [])
        if rules:
            earlier_or_completed = set(request.completed_course_codes)
            earlier_or_completed.update(
                other.course_code
                for other in request.courses
                if other.semester_index < planned.semester_index
            )
            for rule in rules:
                missing = tuple(code for code in rule.required_course_codes if code not in earlier_or_completed)
                missing_any = bool(rule.required_any_course_codes) and not any(
                    code in earlier_or_completed for code in rule.required_any_course_codes
                )
                if missing or missing_any:
                    missing_codes = missing + (rule.required_any_course_codes if missing_any else ())
                    details = []
                    if missing:
                        details.append("all of: " + ", ".join(missing))
                    if missing_any:
                        details.append("at least one of: " + ", ".join(rule.required_any_course_codes))
                    findings.append(PlanValidationFinding(
                        code="prerequisite_violation",
                        severity="violation",
                        message=f"{planned.course_code} is missing required earlier/completed prerequisite(s) ({'; '.join(details)}).",
                        course_codes=(planned.course_code, *missing_codes),
                        semester_indices=(planned.semester_index,),
                        citations=(rule.citation,),
                    ))
        elif planned.record is not None and planned.record.prerequisites is None:
            findings.append(PlanValidationFinding(
                code="prerequisite_unknown",
                severity="indeterminate",
                message=f"Prerequisite information for {planned.course_code} is unavailable in the supplied record and no structured rule was supplied.",
                course_codes=(planned.course_code,),
                semester_indices=(planned.semester_index,),
                citations=(planned.record.citation,),
            ))
        elif planned.record is not None and planned.record.prerequisites:
            findings.append(PlanValidationFinding(
                code="prerequisite_unknown",
                severity="indeterminate",
                message=f"Prerequisites for {planned.course_code} are prose-only and were not converted to an explicit structured rule.",
                course_codes=(planned.course_code,),
                semester_indices=(planned.semester_index,),
                citations=(planned.record.citation,),
            ))

    for rule in request.overlap_rules:
        citations.append(rule.citation)
        occurrences = [course for course in request.courses if course.course_code in rule.course_codes]
        for first, second in combinations(occurrences, 2):
            if rule.scope == "same_plan" or first.semester_index == second.semester_index:
                findings.append(PlanValidationFinding(
                    code="forbidden_overlap",
                    severity="violation",
                    message=f"{first.course_code} and {second.course_code} violate overlap rule {rule.rule_id}.",
                    course_codes=(first.course_code, second.course_code),
                    semester_indices=tuple(sorted({first.semester_index, second.semester_index})),
                    citations=(rule.citation,),
                ))

    rules_by_program: dict[str, list] = {}
    for rule in request.requirement_rules:
        if rule.program_id in request.selected_program_ids:
            rules_by_program.setdefault(rule.program_id, []).append(rule)
            citations.append(rule.citation)
    completed_and_planned = set(request.completed_course_codes) | set(by_code)
    for program_id in request.selected_program_ids:
        program_rules = rules_by_program.get(program_id, [])
        if not program_rules:
            findings.append(PlanValidationFinding(
                code="requirement_rules_missing",
                severity="indeterminate",
                message=f"No explicit structured requirement rules were supplied for selected program {program_id}.",
                program_id=program_id,
            ))
        for rule in program_rules:
            matched = [code for code in rule.course_codes if code in completed_and_planned]
            if len(matched) < rule.minimum_count:
                findings.append(PlanValidationFinding(
                    code="requirement_unmet",
                    severity="indeterminate" if request.partial_horizon else "violation",
                    message=f"Requirement group {rule.group_id} for {program_id} needs {rule.minimum_count} of the specified courses; {len(matched)} are represented.",
                    course_codes=tuple(matched),
                    program_id=program_id,
                    group_id=rule.group_id,
                    citations=(rule.citation,),
                ))

    if request.selected_program_ids and (request.coverage_report is None or not request.coverage_report.complete):
        findings.append(PlanValidationFinding(
            code="catalog_incomplete",
            severity="indeterminate",
            message="Selected-program catalog coverage is missing or incomplete; full requirement coverage cannot be established.",
        ))

    status = (
        "failed" if any(item.severity == "violation" for item in findings)
        else "indeterminate" if any(item.severity == "indeterminate" for item in findings)
        else "passed"
    )
    return PlanValidationResult(
        status=status,
        findings=tuple(findings),
        checked_course_count=len(request.courses),
        citations=_citations(citations),
    )
