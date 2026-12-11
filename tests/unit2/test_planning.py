"""Bounded plan assembly, refinement, partial horizons, and preference ranking."""

from aidvisor.planning.contracts import (
    CourseOption,
    PlanAssemblyRequest,
    PlanValidationRequest,
    PlanValidationResult,
    PlannedCourse,
)
from aidvisor.planning.planning import build_or_refine_plan, rank_equivalent_options
from .strategies import course


def _planned(code, semester):
    record = course(code)
    return PlannedCourse(course_code=code, semester_index=semester, term=record.term, record=record, provenance="roster_confirmed")


def test_requested_horizon_over_bound_returns_explained_partial_plan():
    request = PlanAssemblyRequest(
        validation=PlanValidationRequest(courses=(_planned("CS 1110", 1), _planned("CS 2110", 5))),
        requested_semesters=8,
        feasible_semesters=4,
    )
    result = build_or_refine_plan(request)
    assert result.status == "partial"
    assert result.unprocessed_semesters == (5, 6, 7, 8)
    assert tuple(item.course_code for item in result.courses) == ("CS 1110",)
    assert result.rationale[-1] == (
        "The requested horizon exceeds the feasible work bound; unprocessed semester(s) "
        "5, 6, 7, 8 are omitted from this partial plan and were not validated."
    )


def test_refinement_removes_and_adds_only_requested_courses():
    request = PlanAssemblyRequest(
        validation=PlanValidationRequest(courses=(_planned("CS 1110", 1), _planned("CS 2110", 2))),
        requested_semesters=2,
        refinement_remove=("CS 1110",),
        refinement_add=(_planned("MATH 1110", 1),),
    )
    result = build_or_refine_plan(request)
    assert {item.course_code for item in result.courses} == {"CS 2110", "MATH 1110"}


def test_preference_ranking_only_applies_to_equivalent_passed_options():
    passed = PlanValidationResult(status="passed", checked_course_count=1)
    options = (
        CourseOption(option_id="b", courses=(_planned("CS 2110", 1),), satisfied_requirement_keys=("core",), met_hard_constraint_keys=("time",), preferences=("AI",), validation=passed),
        CourseOption(option_id="a", courses=(_planned("CS 1110", 1),), satisfied_requirement_keys=("core",), met_hard_constraint_keys=("time",), preferences=("theory",), validation=passed),
    )
    ranked = rank_equivalent_options(options, ("theory",))
    assert [item.option_id for item in ranked] == ["a", "b"]


def test_heterogeneous_options_are_not_preference_ranked_or_dropped():
    passed = PlanValidationResult(status="passed", checked_course_count=1)
    options = (
        CourseOption(option_id="one", courses=(_planned("CS 1110", 1),), satisfied_requirement_keys=("core",), validation=passed),
        CourseOption(option_id="two", courses=(_planned("CS 2110", 1),), satisfied_requirement_keys=("elective",), validation=passed),
    )
    assert rank_equivalent_options(options, ("elective",)) == options
