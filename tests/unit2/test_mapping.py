"""Structured requirement mapping and unverified prose proposal tests."""

from datetime import datetime, timezone

from shared_contracts_and_public_data_foundations.catalog_models import (
    CatalogCoverageReport,
    ProgramIndexEntry,
    ProgramRequirementRecord,
    RequirementGroup,
)

from aidvisor.planning.contracts import (
    RequirementMappingProposal,
    RequirementMappingRequest,
    StructuredRequirementRule,
)
from aidvisor.planning.mapping import map_progress
from .strategies import catalog_citation, citation, course


def _program(groups):
    cite = catalog_citation("program-index")
    entry = ProgramIndexEntry(program_id="CS-MAJOR", name="Computer Science", url="https://catalog.cornell.edu/programs/cs/", citation=cite)
    return ProgramRequirementRecord(entry=entry, groups=tuple(groups), retrieved_at=datetime(2026, 1, 1, tzinfo=timezone.utc))


def _coverage(complete=True):
    return CatalogCoverageReport(
        expected_ids=("CS-MAJOR",), present_ids=("CS-MAJOR",), missing_ids=(), duplicate_ids=(),
        invalid_ids=(), findings=(), complete=complete,
    )


def test_structured_rule_counts_matching_course_as_satisfied():
    group = RequirementGroup(group_id="core", heading="Core", source_text="Complete a core course.", citation=catalog_citation("core"))
    rule = StructuredRequirementRule(
        program_id="CS-MAJOR", group_id="core", course_codes=("CS 1110", "CS 2110"), minimum_count=1, citation=catalog_citation("rule"),
    )
    result = map_progress(RequirementMappingRequest(
        selected_program_ids=("CS-MAJOR",), program_records=(_program((group,)),),
        completed_course_codes=("CS 1110",), course_records=(course("CS 1110"),),
        structured_rules=(rule,), coverage_report=_coverage(),
    ))
    assert result.groups[0].status == "satisfied"
    assert result.groups[0].matching_basis == "structured"
    assert result.groups[0].matched_course_codes == ("CS 1110",)
    assert result.coverage_complete


def test_prose_proposal_remains_unrepresented_and_not_satisfied():
    group = RequirementGroup(group_id="electives", heading="Electives", source_text="Choose an appropriate elective.", citation=catalog_citation("electives"))
    proposal = RequirementMappingProposal(
        program_id="CS-MAJOR", group_id="electives", course_codes=("CS 1110",),
        explanation="Possible contextual match.", evidence=(citation("elective-evidence"),),
    )
    result = map_progress(RequirementMappingRequest(
        selected_program_ids=("CS-MAJOR",), program_records=(_program((group,)),),
        proposed_course_codes=("CS 1110",), advisory_proposals=(proposal,), coverage_report=_coverage(),
    ))
    assert result.groups[0].status == "unrepresented"
    assert result.groups[0].matching_basis == "none"
    assert "mapping_unverified" in {finding.code for finding in result.findings}


def test_uncertain_source_group_and_incomplete_coverage_remain_uncertain():
    group = RequirementGroup(group_id="unknown", heading="Unknown", source_text="See advisor.", uncertain=True, citation=catalog_citation("unknown"))
    result = map_progress(RequirementMappingRequest(
        selected_program_ids=("CS-MAJOR",), program_records=(_program((group,)),), coverage_report=_coverage(False),
    ))
    assert result.groups[0].status == "uncertain"
    assert not result.coverage_complete
    assert "catalog_incomplete" in {finding.code for finding in result.findings}


def test_missing_program_is_not_treated_as_empty_requirements():
    result = map_progress(RequirementMappingRequest(
        selected_program_ids=("CS-MAJOR",), coverage_report=None,
    ))
    assert not result.coverage_complete
    assert "program_missing" in {finding.code for finding in result.findings}
