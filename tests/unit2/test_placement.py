"""Placement grading consumes Unit 3's generated quiz and rubric."""

from aidvisor.planning.contracts import (
    AnswerChoice,
    PlacementAnswer,
    PlacementAssessmentRequest,
    PlacementQuestion,
    PlacementQuiz,
    PlacementRubric,
    PlacementRubricItem,
    PlacementScoreBand,
)
from aidvisor.planning.placement import assess_placement
from .strategies import course


def _quiz(include_rubric=True):
    sequence = (course("MATH 1110"), course("MATH 2210"))
    questions = tuple(PlacementQuestion(
        question_id=f"q{index}",
        prompt=f"Question {index}",
        choices=(AnswerChoice(choice_id="A", text="First"), AnswerChoice(choice_id="B", text="Second")),
        learning_objective=f"Objective {index}",
        evidence=(sequence[0].citation, sequence[1].citation),
    ) for index in range(10))
    rubric = PlacementRubric(
        rubric_id="sequence-v1",
        items=tuple(PlacementRubricItem(question_id=f"q{index}", correct_choice_id="A") for index in range(10)),
        score_bands=(
            PlacementScoreBand(minimum_score=0, suggested_start_course="MATH 1110", rationale="Begin with foundational topics."),
            PlacementScoreBand(minimum_score=0.8, suggested_start_course="MATH 2210", rationale="Demonstrated preparation for the next course."),
        ),
    )
    return PlacementQuiz(quiz_id="quiz-1", sequence_label="Mathematics sequence", questions=questions, rubric=rubric if include_rubric else None)


def test_complete_answers_use_generated_rubric_and_return_cited_suggestion():
    quiz = _quiz()
    answers = tuple(PlacementAnswer(question_id=f"q{index}", selected_choice_id="A") for index in range(10))
    result = assess_placement(PlacementAssessmentRequest(
        quiz=quiz,
        answers=answers,
        course_sequence=(course("MATH 1110"), course("MATH 2210")),
    ))
    assert result.status == "suggested"
    assert result.suggested_start_course == "MATH 2210"
    assert result.score == 1
    assert result.citations


def test_missing_rubric_returns_unresolved():
    result = assess_placement(PlacementAssessmentRequest(
        quiz=_quiz(include_rubric=False),
        answers=(),
        course_sequence=(course("MATH 1110"),),
    ))
    assert result.status == "unresolved"
    assert result.suggested_start_course is None


def test_incomplete_answers_and_unmatched_sequence_evidence_are_unresolved():
    quiz = _quiz()
    incomplete = assess_placement(PlacementAssessmentRequest(
        quiz=quiz,
        answers=(PlacementAnswer(question_id="q0", selected_choice_id="A"),),
        course_sequence=(course("MATH 1110"),),
    ))
    mismatch = assess_placement(PlacementAssessmentRequest(
        quiz=quiz,
        answers=tuple(PlacementAnswer(question_id=f"q{index}", selected_choice_id="A") for index in range(10)),
        course_sequence=(course("MATH 1110"),),
    ))
    assert incomplete.status == "unresolved"
    assert mismatch.status == "unresolved"
