"""Selected generated invariants for deterministic Unit 2 functions."""

from datetime import datetime, timezone

from hypothesis import assume, given, settings

from shared_contracts_and_public_data_foundations.catalog_models import (
    CatalogCoverageReport,
    ProgramIndexEntry,
    ProgramRequirementRecord,
    RequirementGroup,
)

from aidvisor.planning.contracts import RequirementMappingRequest, StructuredRequirementRule, normalize_course_code, PlanValidationRequest, PlannedCourse
from aidvisor.planning.mapping import map_progress
from aidvisor.planning.validation import validate_plan
from .strategies import COURSE_CODES, catalog_citation, course


@given(COURSE_CODES)
@settings(max_examples=50, derandomize=True, deadline=None)
def test_course_code_normalization_is_idempotent(code):
    normalized = normalize_course_code(code)
    assert normalize_course_code(normalized) == normalized


@given(COURSE_CODES)
@settings(max_examples=50, derandomize=True, deadline=None)
def test_adding_unrelated_course_does_not_change_explicit_requirement_status(unrelated):
    assume(unrelated not in {"CS 1110", "CS 2110"})
    cite = catalog_citation("core")
    record = ProgramRequirementRecord(
        entry=ProgramIndexEntry(
            program_id="CS-MAJOR", name="Computer Science",
            url="https://catalog.cornell.edu/programs/cs/", citation=catalog_citation("index"),
        ),
        groups=(RequirementGroup(group_id="core", heading="Core", source_text="Core courses", citation=cite),),
        retrieved_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
    )
    coverage = CatalogCoverageReport(
        expected_ids=("CS-MAJOR",), present_ids=("CS-MAJOR",), missing_ids=(), duplicate_ids=(),
        invalid_ids=(), findings=(), complete=True,
    )
    rule = StructuredRequirementRule(
        program_id="CS-MAJOR", group_id="core", course_codes=("CS 1110", "CS 2110"),
        minimum_count=1, citation=cite,
    )
    base = RequirementMappingRequest(
        selected_program_ids=("CS-MAJOR",), program_records=(record,),
        completed_course_codes=("CS 1110",), structured_rules=(rule,), coverage_report=coverage,
    )
    extended = base.model_copy(update={"proposed_course_codes": (unrelated,)})
    assert map_progress(base).groups[0].status == map_progress(extended).groups[0].status


@given(COURSE_CODES)
@settings(max_examples=50, derandomize=True, deadline=None)
def test_validation_is_repeatable_for_identical_typed_evidence(code):
    record = course(code, prerequisites="")
    request = PlanValidationRequest(courses=(PlannedCourse(
        course_code=code, semester_index=1, term=record.term,
        record=record, provenance="roster_confirmed",
    ),))
    assert validate_plan(request) == validate_plan(request)
