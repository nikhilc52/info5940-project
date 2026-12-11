"""Machine-checkable plan rules and indeterminate evidence tests."""

from aidvisor.planning.contracts import (
    ForbiddenOverlapRule,
    PlanValidationRequest,
    PlannedCourse,
    PrerequisiteRule,
    StructuredRequirementRule,
)
from aidvisor.planning.validation import validate_plan
from .strategies import citation, course


def _planned(code, semester, record):
    return PlannedCourse(
        course_code=code, semester_index=semester, term=record.term,
        record=record, provenance="roster_confirmed",
    )


def test_known_prerequisite_must_be_completed_or_in_an_earlier_semester():
    rule = PrerequisiteRule(course_code="CS 2110", required_course_codes=("CS 1110",), citation=citation("prereq"))
    request = PlanValidationRequest(
        courses=(_planned("CS 1110", 1, course("CS 1110")), _planned("CS 2110", 1, course("CS 2110", prerequisites="CS 1110"))),
        prerequisite_rules=(rule,),
    )
    result = validate_plan(request)
    assert result.status == "failed"
    assert "prerequisite_violation" in {finding.code for finding in result.findings}


def test_any_of_prerequisites_accept_one_course_from_the_group():
    rule = PrerequisiteRule(
        course_code="CS 2110",
        required_any_course_codes=("CS 1110", "ENGRD 2110"),
        citation=citation("prereq-any-of"),
    )
    request = PlanValidationRequest(
        courses=(_planned("CS 1110", 1, course("CS 1110")), _planned("CS 2110", 2, course("CS 2110", prerequisites="CS 1110 or ENGRD 2110"))),
        prerequisite_rules=(rule,),
    )
    assert validate_plan(request).status == "passed"


def test_unknown_or_prose_only_prerequisites_are_indeterminate():
    no_data = validate_plan(PlanValidationRequest(courses=(_planned("CS 1110", 1, course("CS 1110", prerequisites=None)),)))
    prose = validate_plan(PlanValidationRequest(courses=(_planned("CS 2110", 1, course("CS 2110", prerequisites="CS 1110 or equivalent")),)))
    assert no_data.status == "indeterminate"
    assert prose.status == "indeterminate"


def test_forbidden_overlap_in_same_term_fails():
    rule = ForbiddenOverlapRule(
        rule_id="same-term-lab", course_codes=("CS 1110", "CS 2110"), scope="same_semester", citation=citation("overlap"),
    )
    request = PlanValidationRequest(
        courses=(_planned("CS 1110", 1, course("CS 1110")), _planned("CS 2110", 1, course("CS 2110"))),
        overlap_rules=(rule,),
    )
    result = validate_plan(request)
    assert result.status == "failed"
    assert "forbidden_overlap" in {finding.code for finding in result.findings}


def test_structured_requirement_rule_requires_minimum_count():
    rule = StructuredRequirementRule(
        program_id="CS-MAJOR", group_id="core", course_codes=("CS 1110", "CS 2110"), minimum_count=2, citation=citation("req"),
    )
    request = PlanValidationRequest(
        courses=(_planned("CS 1110", 1, course("CS 1110")),),
        selected_program_ids=("CS-MAJOR",), requirement_rules=(rule,),
    )
    result = validate_plan(request)
    assert result.status == "failed"
    assert "requirement_unmet" in {finding.code for finding in result.findings}


def test_partial_horizon_does_not_claim_unprocessed_requirements_failed():
    rule = StructuredRequirementRule(
        program_id="CS-MAJOR", group_id="advanced", course_codes=("CS 2110",), minimum_count=1, citation=citation("req"),
    )
    request = PlanValidationRequest(
        courses=(), selected_program_ids=("CS-MAJOR",), requirement_rules=(rule,), partial_horizon=True,
    )
    result = validate_plan(request)
    assert result.status == "indeterminate"
    finding = next(item for item in result.findings if item.code == "requirement_unmet")
    assert finding.severity == "indeterminate"


def test_unmodeled_selected_program_rules_are_indeterminate():
    result = validate_plan(PlanValidationRequest(courses=(), selected_program_ids=("CS-MAJOR",)))
    assert result.status == "indeterminate"
    assert "requirement_rules_missing" in {finding.code for finding in result.findings}
