"""Deterministic requirement mapping over explicit structured rules."""

from __future__ import annotations

from shared_contracts_and_public_data_foundations.contracts import SourceCitation

from .contracts import (
    RequirementGroupMapping,
    RequirementMappingFinding,
    RequirementMappingRequest,
    RequirementMappingResult,
)


def _unique_citations(items: tuple[SourceCitation, ...] | list[SourceCitation]) -> tuple[SourceCitation, ...]:
    result: list[SourceCitation] = []
    seen: set[tuple[str, str, str | None]] = set()
    for item in items:
        key = (item.source_name, item.url, item.source_locator)
        if key not in seen:
            seen.add(key)
            result.append(item)
    return tuple(result)


def map_progress(request: RequirementMappingRequest) -> RequirementMappingResult:
    """Map only explicit structured rules or caller-confirmed matches.

    Prose-only groups and model-proposed matches remain uncertain/unverified.
    """
    records = {record.entry.program_id: record for record in request.program_records}
    rules = {(rule.program_id, rule.group_id): rule for rule in request.structured_rules}
    confirmations = {(item.program_id, item.group_id): item for item in request.confirmed_mappings}
    course_citations = {record.course_code: record.citation for record in request.course_records}
    available = set(request.completed_course_codes) | set(request.proposed_course_codes)
    groups: list[RequirementGroupMapping] = []
    findings: list[RequirementMappingFinding] = []
    used_codes: set[str] = set()
    citations: list[SourceCitation] = []
    coverage_complete = request.coverage_report.complete if request.coverage_report else False

    if request.coverage_report:
        if not request.coverage_report.complete:
            findings.append(RequirementMappingFinding(
                code="catalog_incomplete",
                message="The curated catalog coverage report is incomplete; requirement coverage may be partial.",
            ))
    else:
        findings.append(RequirementMappingFinding(
            code="catalog_incomplete",
            message="No catalog coverage report was supplied; completeness cannot be established.",
        ))

    for program_id in request.selected_program_ids:
        record = records.get(program_id)
        if record is None:
            findings.append(RequirementMappingFinding(
                code="program_missing",
                message=f"No curated program record was supplied for {program_id}.",
                program_id=program_id,
            ))
            coverage_complete = False
            continue
        if record.issues:
            coverage_complete = False
        for group in record.groups:
            key = (program_id, group.group_id)
            rule = rules.get(key)
            confirmation = confirmations.get(key)
            group_citations = [group.citation]
            status: str
            basis: str
            required: tuple[str, ...] = ()
            matched: tuple[str, ...] = ()
            note = ""

            if confirmation:
                required = confirmation.course_codes
                matched = tuple(code for code in required if code in available)
                status = "satisfied" if len(matched) >= len(required) else "remaining"
                basis = "user_confirmed"
                note = f"Mapping confirmation supplied by {confirmation.confirmed_by}: {confirmation.reason}"
            elif rule:
                required = rule.course_codes
                matched = tuple(code for code in required if code in available)
                status = "satisfied" if len(matched) >= rule.minimum_count else "remaining"
                basis = "structured"
                group_citations.append(rule.citation)
            else:
                status = "uncertain" if group.uncertain else "unrepresented"
                basis = "none"
                note = (
                    "The curated source marks this requirement group uncertain."
                    if group.uncertain
                    else "No supported structured rule or explicit confirmation represents this requirement group."
                )
                findings.append(RequirementMappingFinding(
                    code="rule_missing",
                    message=note,
                    program_id=program_id,
                    group_id=group.group_id,
                    citations=(group.citation,),
                ))

            for code in matched:
                used_codes.add(code)
                if code in course_citations:
                    group_citations.append(course_citations[code])
            if group.uncertain:
                status = "uncertain"
                note = "The curated source marks this requirement group uncertain and it cannot be counted as satisfied."
                coverage_complete = False
            citations.extend(group_citations)
            groups.append(RequirementGroupMapping(
                program_id=program_id,
                group_id=group.group_id,
                status=status,
                matched_course_codes=matched,
                required_course_codes=required,
                matching_basis=basis,
                citations=_unique_citations(group_citations),
                note=note,
            ))

        if not record.groups:
            coverage_complete = False
            findings.append(RequirementMappingFinding(
                code="program_missing",
                message="The curated program record contains no requirement groups.",
                program_id=program_id,
                citations=(record.entry.citation,),
            ))
        citations.append(record.entry.citation)

    for key in sorted(set(rules) | set(confirmations)):
        if key[0] in request.selected_program_ids and key[0] in records and key[1] not in {
            group.group_id for group in records[key[0]].groups
        }:
            findings.append(RequirementMappingFinding(
                code="rule_missing",
                message="A structured mapping references a group absent from the supplied curated program record.",
                program_id=key[0],
                group_id=key[1],
            ))

    for proposal in request.advisory_proposals:
        findings.append(RequirementMappingFinding(
            code="mapping_unverified",
            message="An advisory prose-based mapping proposal is unverified and is excluded from deterministic satisfied totals.",
            program_id=proposal.program_id,
            group_id=proposal.group_id,
            citations=proposal.evidence,
        ))
        citations.extend(proposal.evidence)

    for code in sorted(available - used_codes):
        findings.append(RequirementMappingFinding(
            code="course_unmatched",
            message="The supplied course has no supported structured match to a selected requirement.",
            course_code=code,
            citations=(course_citations[code],) if code in course_citations else (),
        ))
        if code in course_citations:
            citations.append(course_citations[code])

    return RequirementMappingResult(
        groups=tuple(groups),
        advisory_proposals=request.advisory_proposals,
        findings=tuple(findings),
        citations=_unique_citations(citations),
        coverage_complete=coverage_complete,
    )
