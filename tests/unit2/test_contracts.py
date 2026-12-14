"""Contract bounds, immutability, and deterministic validation."""

import pytest
from pydantic import ValidationError

from aidvisor.planning.contracts import (
    PlanValidationFinding,
    PlanValidationResult,
    PlannedCourse,
    normalize_course_code,
)
from .strategies import citation, course


def test_course_code_normalization_is_stable():
    assert normalize_course_code("  cs   1110 ") == "CS 1110"
    assert normalize_course_code(normalize_course_code("cs 1110")) == "CS 1110"


def test_roster_confirmed_plan_course_requires_matching_record_and_term():
    record = course("CS 1110", term="FA26")
    planned = PlannedCourse(
        course_code="cs 1110",
        semester_index=1,
        term="FA26",
        record=record,
        provenance="roster_confirmed",
    )
    assert planned.course_code == record.course_code
    with pytest.raises(ValidationError):
        PlannedCourse(course_code="CS 1110", semester_index=1, provenance="roster_confirmed")
    with pytest.raises(ValidationError):
        PlannedCourse(course_code="CS 1110", semester_index=1, term="SP27", record=record, provenance="roster_confirmed")


def test_deterministic_failed_status_cannot_hide_known_violation():
    finding = PlanValidationFinding(
        code="forbidden_overlap",
        severity="violation",
        message="Two courses overlap.",
        citations=(citation(),),
    )
    with pytest.raises(ValidationError):
        PlanValidationResult(status="passed", findings=(finding,), checked_course_count=2)
    result = PlanValidationResult(status="failed", findings=(finding,), checked_course_count=2)
    assert result.status == "failed"
