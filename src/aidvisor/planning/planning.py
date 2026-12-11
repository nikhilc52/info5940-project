"""Bounded plan assembly, refinement, and preference tie-breaking."""

from __future__ import annotations

from .contracts import (
    CourseOption,
    PlanAssemblyRequest,
    PlanningResult,
)
from .mapping import map_progress
from .validation import validate_plan


def _apply_refinement(request: PlanAssemblyRequest):
    courses = [course for course in request.validation.courses if course.course_code not in request.refinement_remove]
    courses.extend(request.refinement_add)
    return tuple(courses)


def build_or_refine_plan(request: PlanAssemblyRequest) -> PlanningResult:
    """Return a bounded proposal, mapping, and deterministic validation.

    Unit 2 does not invent course offerings. The caller supplies plan candidates;
    this service applies only explicit requested refinements and checks them.
    """
    limit = min(request.requested_semesters, request.feasible_semesters)
    requested_courses = _apply_refinement(request)
    if any(course.semester_index > request.requested_semesters for course in requested_courses):
        raise ValueError("a planned course falls outside the requested horizon")

    returned_courses = tuple(
        course for course in requested_courses if course.semester_index <= limit
    )
    unprocessed = tuple(range(limit + 1, request.requested_semesters + 1))
    validation_request = request.validation.model_copy(update={
        "courses": returned_courses,
        "partial_horizon": bool(unprocessed),
    })
    validation = validate_plan(validation_request)

    mapping_result = None
    if request.mapping:
        mapping_request = request.mapping.model_copy(update={
            "proposed_course_codes": tuple(course.course_code for course in returned_courses),
        })
        mapping_result = map_progress(mapping_request)

    rationale = ["Course choices are caller supplied; Unit 2 does not invent course offerings."]
    if request.refinement_remove or request.refinement_add:
        rationale.append("Only the requested course removals/additions were applied; unrelated choices were retained.")
    if unprocessed:
        rationale.append(
            "The requested horizon exceeds the feasible work bound; unprocessed semester(s) "
            + ", ".join(str(item) for item in unprocessed)
            + " are omitted from this partial plan and were not validated."
        )

    status = "partial" if unprocessed else "indeterminate" if validation.status == "indeterminate" else "complete"
    return PlanningResult(
        status=status,
        courses=returned_courses,
        validation=validation,
        mapping=mapping_result,
        requested_semesters=request.requested_semesters,
        covered_semesters=limit,
        unprocessed_semesters=unprocessed,
        rationale=tuple(rationale),
    )


def rank_equivalent_options(
    options: tuple[CourseOption, ...],
    stated_preferences: tuple[str, ...],
) -> tuple[CourseOption, ...]:
    """Rank only passed options with identical requirement/constraint coverage."""
    eligible = tuple(option for option in options if option.validation.status == "passed")
    if len(eligible) < 2:
        return eligible
    first = eligible[0]
    if any(
        set(option.satisfied_requirement_keys) != set(first.satisfied_requirement_keys)
        or set(option.met_hard_constraint_keys) != set(first.met_hard_constraint_keys)
        for option in eligible[1:]
    ):
        return eligible
    preference_set = {item.strip().casefold() for item in stated_preferences}
    return tuple(sorted(
        eligible,
        key=lambda option: (
            -sum(1 for item in option.preferences if item.casefold() in preference_set),
            tuple(sorted(course.course_code for course in option.courses)),
            option.option_id,
        ),
    ))
