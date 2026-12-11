"""Deterministic grading of a Unit 3-generated placement quiz and rubric."""

from __future__ import annotations

from shared_contracts_and_public_data_foundations.contracts import SourceCitation

from .contracts import PlacementAssessmentRequest, PlacementAssessmentResult


def _citations(items: list[SourceCitation]) -> tuple[SourceCitation, ...]:
    unique: dict[tuple[str, str, str | None], SourceCitation] = {}
    for citation in items:
        unique.setdefault((citation.source_name, citation.url, citation.source_locator), citation)
    return tuple(unique.values())


def _unresolved(reason: str, citations: list[SourceCitation] | None = None) -> PlacementAssessmentResult:
    return PlacementAssessmentResult(
        status="unresolved",
        rationale=reason,
        citations=_citations(citations or []),
        issues=(reason,),
    )


def assess_placement(request: PlacementAssessmentRequest) -> PlacementAssessmentResult:
    """Grade completed answers using the rubric supplied with the generated quiz.

    This validates structural grounding and applies Unit 3's score bands. It
    cannot independently certify that generated questions or answers are
    academically correct.
    """
    quiz = request.quiz
    evidence = [question.evidence for question in quiz.questions]
    evidence_citations = [citation for group in evidence for citation in group]
    sequence_citations = [course.citation for course in request.course_sequence]
    all_citations = evidence_citations + sequence_citations

    if quiz.rubric is None:
        return _unresolved("The generated quiz did not include its answer key and placement rubric.", all_citations)
    if not request.course_sequence:
        return _unresolved("Course-sequence evidence is unavailable for this placement assessment.", all_citations)

    sequence_sources = {
        (item.source_name, item.url, item.source_locator) for item in sequence_citations
    }
    if not evidence_citations or any(
        (item.source_name, item.url, item.source_locator) not in sequence_sources
        for item in evidence_citations
    ):
        return _unresolved("Quiz evidence does not match the supplied course-sequence evidence.", all_citations)

    expected_ids = {question.question_id for question in quiz.questions}
    answer_ids = [answer.question_id for answer in request.answers]
    if len(answer_ids) != len(set(answer_ids)):
        return _unresolved("The answer set contains duplicate question responses.", all_citations)
    if set(answer_ids) != expected_ids:
        return _unresolved("The answer set is incomplete or contains a response for an unknown question.", all_citations)

    questions = {question.question_id: question for question in quiz.questions}
    for answer in request.answers:
        if answer.selected_choice_id not in {choice.choice_id for choice in questions[answer.question_id].choices}:
            return _unresolved("An answer refers to a choice that was not offered for its question.", all_citations)

    rubric_items = {item.question_id: item for item in quiz.rubric.items}
    answers = {answer.question_id: answer.selected_choice_id for answer in request.answers}
    total_weight = sum(item.weight for item in quiz.rubric.items)
    earned_weight = sum(
        item.weight for question_id, item in rubric_items.items()
        if answers.get(question_id) == item.correct_choice_id
    )
    score = earned_weight / total_weight
    band = max(
        (item for item in quiz.rubric.score_bands if item.minimum_score <= score),
        key=lambda item: item.minimum_score,
    )
    sequence_codes = {course.course_code for course in request.course_sequence}
    if band.suggested_start_course not in sequence_codes:
        return _unresolved(
            "The rubric's suggested starting course is not present in the supplied course sequence.",
            all_citations,
        )

    return PlacementAssessmentResult(
        status="suggested",
        suggested_start_course=band.suggested_start_course,
        score=score,
        rationale=band.rationale,
        citations=_citations(all_citations),
        issues=(),
    )
