import asyncio
import json
from datetime import datetime, timezone

import pytest

from aidvisor.agent.ollama_client import OllamaError
from aidvisor.agent.quiz_generation import PlacementQuizGenerator, _generation_schema, _parse_json_object
from shared_contracts_and_public_data_foundations.contracts import SourceCitation
from shared_contracts_and_public_data_foundations.course_models import CourseRecord


def evidence():
    return SourceCitation(source_name="cornell_roster", url="https://classes.cornell.edu/browse/roster/FA26",
                          retrieved_at=datetime(2026, 12, 12, tzinfo=timezone.utc), excerpt="Functions and limits")


def sequence(*, prerequisites="MATH 1110", description="Functions, limits, and derivatives."):
    citation = evidence()
    return (
        CourseRecord(subject="MATH", number="1110", title="Calculus I", description=description,
                     term="FA26", citation=citation),
        CourseRecord(subject="MATH", number="2210", title="Calculus II", prerequisites=prerequisites,
                     term="FA26", citation=citation),
    )


def valid_packet(label="Calculus readiness", citation=None, target="MATH 2210"):
    citation = citation or evidence()
    questions = [{
        "question_id": f"q{i}", "prompt": f"Question {i}?",
        "choices": [{"choice_id": "a", "text": "A"}, {"choice_id": "b", "text": "B"}],
        "learning_objective": "Apply a prerequisite concept.", "evidence": [citation.model_dump(mode="json")],
    } for i in range(10)]
    return {"quiz_id": "quiz-1", "sequence_label": label, "questions": questions,
            "rubric": {"rubric_id": "rubric-1",
                       "items": [{"question_id": f"q{i}", "correct_choice_id": "a"} for i in range(10)],
                       "score_bands": [
                           {"minimum_score": 0, "suggested_start_course": "MATH 1110", "rationale": "Review foundations."},
                           {"minimum_score": 0.6, "suggested_start_course": target, "rationale": "Ready for the target."},
                       ]}}


class Model:
    def __init__(self, response=None, error=None):
        self.response, self.error = response, error
        self.calls = 0

    async def generate(self, prompt, *, timeout, schema=None):
        self.calls += 1
        if self.error:
            raise self.error
        return self.response


def run(model, courses=None):
    return asyncio.run(PlacementQuizGenerator(model).generate("Calculus readiness", sequence() if courses is None else courses))


def test_successful_grounded_packet_is_delivered_even_with_fence_and_prose():
    raw = "Here is the requested object:\n```json\n" + json.dumps(valid_packet()) + "\n```"
    model = Model(raw)
    result = run(model)
    assert result.status == "completed"
    assert len(result.quiz.questions) == 10
    assert model.calls == 1


@pytest.mark.parametrize(("courses", "message_piece"), [
    ((), "at least one prerequisite"),
    (sequence(prerequisites=None), "no prerequisite information"),
    (sequence(prerequisites="MATH 2220"), "None of the listed prerequisite"),
    (sequence(description="  "), "descriptions are unavailable"),
])
def test_insufficient_course_evidence_does_not_call_model(courses, message_piece):
    model = Model(json.dumps(valid_packet()))
    result = run(model, courses)
    assert result.status == "insufficient_evidence"
    assert message_piece in result.message
    assert model.calls == 0


@pytest.mark.parametrize(("response", "expected"), [
    ("not json", "invalid"),
    (json.dumps(valid_packet(label="wrong label")), "invalid"),
    (json.dumps(valid_packet(target="MATH 3330")), "invalid"),
])
def test_invalid_or_untrusted_model_packets_are_not_delivered(response, expected):
    result = run(Model(response))
    assert result.status == expected
    assert result.quiz is None


@pytest.mark.parametrize(("error", "expected"), [
    (asyncio.TimeoutError(), "unavailable"),
    (OllamaError("timeout"), "unavailable"),
    (OllamaError("malformed"), "invalid"),
    (OllamaError("unauthorized"), "unavailable"),
])
def test_model_failures_return_bounded_status_without_partial_quiz(error, expected):
    result = run(Model(error=error))
    assert result.status == expected
    assert result.quiz is None


def test_schema_requires_generation_rubric_and_json_parser_skips_invalid_braces():
    schema = _generation_schema()
    assert "rubric" in schema["required"]
    assert schema["properties"]["rubric"].get("type") != "null"
    assert _parse_json_object("prefix {broken} then {\"valid\": true} suffix") == {"valid": True}
    with pytest.raises(ValueError):
        _parse_json_object("no object")
