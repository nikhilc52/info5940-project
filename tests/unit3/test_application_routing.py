import asyncio

import pytest
from datetime import datetime, timezone

from aidvisor.agent.application import (
    AgentApplication, ConversationSnapshot, _requests_placement_quiz,
    _retrieve_course_sequence, build_unit_tool_definitions, requests_full_plan,
)
from aidvisor.agent.contracts import ConversationTurnResult
from aidvisor.agent.contracts import ConversationQuizRequest, QuizGenerationResult
from aidvisor.agent.tool_registry import FixedToolRegistry
from shared_contracts_and_public_data_foundations.contracts import SourceCitation, SourceResult, Completeness
from shared_contracts_and_public_data_foundations.course_models import CourseRecord


@pytest.mark.parametrize(("message", "expected"), [
    ("Can you make a quiz?", True), ("What is a quiz?", False),
    ("Please take the quiz", True), ("Generate a placement assessment", False),
])
def test_quiz_intent_requires_both_quiz_and_action(message, expected):
    assert _requests_placement_quiz(message) is expected


@pytest.mark.parametrize(("message", "context", "expected"), [
    ("Cancel the plan", {}, False), ("Let's continue", {"active_workflow": "course_plan"}, True),
    ("Create a course plan", {}, True), ("Plan the degree requirements", {}, True),
    ("Tell me about plans", {}, False),
])
def test_plan_intent_recognizes_active_work_and_cancellation(message, context, expected):
    assert requests_full_plan(message, context) is expected


@pytest.mark.parametrize(("term", "codes"), [
    ("FA26", ()), ("FA26", tuple("CS 1000" for _ in range(31))),
    ("FA2026", ("CS 1110",)), ("FA26", ("CS",)),
])
def test_course_sequence_rejects_invalid_request_shape(term, codes):
    with pytest.raises(ValueError):
        _retrieve_course_sequence(term, codes)


def test_snapshot_defaults_to_quick_lookup():
    assert ConversationSnapshot().operation == "quick_lookup"


def test_course_sequence_retrieval_normalizes_queries_and_preserves_roster_data(monkeypatch):
    from aidvisor.agent import application

    citation = SourceCitation(source_name="cornell_roster", url="https://classes.cornell.edu/browse/roster/FA26",
                              retrieved_at=datetime.now(timezone.utc))
    course = CourseRecord(subject="CS", number="1110", title="Intro", term="FA26", citation=citation)
    seen = []

    def fake_search(query, *, deadline):
        seen.append((query.subject, query.number, deadline))
        return SourceResult(data=(course,), completeness=Completeness.COMPLETE)

    monkeypatch.setattr(application, "search_courses", fake_search)
    result = _retrieve_course_sequence("FA26", (" cs 1110 ", "INFO 1200A"))
    assert result == (course, course)
    assert [(subject, number) for subject, number, _ in seen] == [("CS", "1110"), ("INFO", "1200A")]
    assert seen[0][2] == seen[1][2]


def test_fixed_tool_definitions_are_allowlisted_and_optional_quiz_is_gated(tmp_path):
    normal = build_unit_tool_definitions(tmp_path / "catalog.json")
    with_quiz = build_unit_tool_definitions(tmp_path / "catalog.json", quiz_generator=object())
    assert "search_courses" in FixedToolRegistry(normal).names
    assert "generate_placement_quiz" not in FixedToolRegistry(normal).names
    assert "generate_placement_quiz" in FixedToolRegistry(with_quiz).names
    assert len(FixedToolRegistry(normal).names) == 8


def test_application_respond_detects_quiz_and_forwards_progress():
    class Orchestrator:
        async def run(self, request, *, on_progress=None):
            assert request.operation == "placement_quiz"
            assert request.message == "Make a quiz for me"
            return ConversationTurnResult(status="follow_up", response="Which term?", follow_up="Which term?")

    app = AgentApplication(Orchestrator(), object(), object())
    result = asyncio.run(app.respond(ConversationSnapshot(), "Make a quiz for me"))
    assert result.follow_up == "Which term?"


def test_application_respond_detects_full_plan_intent():
    class Orchestrator:
        async def run(self, request, *, on_progress=None):
            assert request.operation == "full_plan"
            return ConversationTurnResult(status="follow_up", response="Which term?", follow_up="Which term?")

    app = AgentApplication(Orchestrator(), object(), object())
    result = asyncio.run(app.respond(ConversationSnapshot(), "Create a course plan"))
    assert result.status == "follow_up"


def test_registered_unit_tools_cover_catalog_and_progress_callbacks(tmp_path):
    from aidvisor.agent import application
    from aidvisor.agent.contracts import ToolCallRequest

    async def no_reviews(query, *, deadline):
        raise AssertionError("the source adapter is synchronous")

    citation = SourceCitation(source_name="cornell_roster", url="https://classes.cornell.edu/browse/roster/FA26",
                              retrieved_at=datetime.now(timezone.utc))
    empty_reviews = SourceResult(data=(), completeness=Completeness.COMPLETE)
    monkeypatch_values = {"get_reviews": lambda query, *, deadline: empty_reviews}
    for name, fn in monkeypatch_values.items():
        setattr(application, name, fn)
    registry = FixedToolRegistry(build_unit_tool_definitions(tmp_path / "missing.json"))
    search = registry.dispatch(ToolCallRequest(name="search_curated_programs", arguments={"query": "computer science"}))
    program = registry.dispatch(ToolCallRequest(name="get_curated_program", arguments={"program_id": "cs"}))
    mapping = registry.dispatch(ToolCallRequest(name="map_requirement_progress", arguments={
        "selected_program_ids": ["cs"], "completed_course_codes": ["CS 1110"],
    }))
    reviews = registry.dispatch(ToolCallRequest(name="get_course_reviews", arguments={"subject": "INFO", "number": "1200"}))
    assert search.status == program.status == mapping.status == reviews.status == "completed"
    assert search.data == () and program.data is None
    assert mapping.data.findings
    assert "sentiment" in reviews.data


def test_quiz_tool_reports_incomplete_retrieval_and_maps_generation_result(monkeypatch, tmp_path):
    from types import SimpleNamespace
    from aidvisor.agent import application
    from aidvisor.agent.contracts import ToolCallRequest

    citation = SourceCitation(source_name="cornell_roster", url="https://classes.cornell.edu/browse/roster/FA26",
                              retrieved_at=datetime.now(timezone.utc))
    course = CourseRecord(subject="CS", number="1110", title="Intro", description="Programming basics",
                          term="FA26", citation=citation)

    class Generator:
        async def generate(self, label, sequence):
            return QuizGenerationResult(status="unavailable", message="Model unavailable.")

    monkeypatch.setattr(application, "_retrieve_course_sequence", lambda term, codes: (course,))
    registry = FixedToolRegistry(build_unit_tool_definitions(tmp_path / "missing.json", Generator()))
    request = {"sequence_label": "CS readiness", "term": "FA26", "course_codes": ["CS 1110", "CS 2110"]}
    incomplete = registry.dispatch(ToolCallRequest(name="generate_placement_quiz", arguments=request))
    assert incomplete.data.status == "insufficient_evidence"
    assert incomplete.data.course_sequence == (course,)

    monkeypatch.setattr(application, "_retrieve_course_sequence", lambda term, codes: (course, course))
    complete = registry.dispatch(ToolCallRequest(name="generate_placement_quiz", arguments=request))
    assert complete.data.status == "unavailable"
    assert complete.data.course_sequence == (course, course)
