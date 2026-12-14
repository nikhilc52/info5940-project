import asyncio
import json
from datetime import datetime, timezone

import pytest
from pydantic import BaseModel

from aidvisor.agent.contracts import ConversationTurnRequest, ToolCallRequest, ToolCallResult
from aidvisor.agent.ollama_client import OllamaError
from aidvisor.agent.orchestrator import ConversationOrchestrator, _tool_progress
from aidvisor.agent.tool_registry import FixedToolRegistry, ToolDefinition
from aidvisor.planning.contracts import (
    PlanValidationFinding, PlanValidationResult, PlanningResult,
)
from aidvisor.agent.contracts import CoursePlanWorkflowState
from shared_contracts_and_public_data_foundations.contracts import Completeness, SourceCitation, SourceResult
from shared_contracts_and_public_data_foundations.course_models import CourseRecord


class Model:
    async def generate(self, prompt, *, timeout, schema=None):
        return json.dumps({"response": "The lookup is incomplete.", "tool_calls": [
            {"name": "missing", "arguments": {}}
        ], "follow_up": None})


def test_unknown_tool_is_reported_and_turn_remains_partial():
    result = asyncio.run(ConversationOrchestrator(Model(), FixedToolRegistry()).run(
        ConversationTurnRequest(message="Find current course information.")))
    assert result.status == "partial"
    assert result.tool_results[0].status == "rejected"
    assert "incomplete" in result.response


class ScriptedModel:
    def __init__(self, *responses):
        self.responses = iter(responses)

    async def generate(self, prompt, *, timeout, schema=None):
        response = next(self.responses)
        if isinstance(response, Exception):
            raise response
        return json.dumps(response) if isinstance(response, dict) else response


@pytest.mark.parametrize("message", [
    "Am I officially eligible to graduate?",
    "Can you approve an exception to my major requirement?",
    "Show me the syllabus for CS 1110.",
    "Enroll me in CS 1110.",
    "Are there open seats in CS 1110?",
])
def test_unsupported_request_receives_fixed_cornell_advising_link(message):
    result = asyncio.run(ConversationOrchestrator(ScriptedModel(), FixedToolRegistry()).run(
        ConversationTurnRequest(message=message)))
    assert result.status == "completed"
    assert "can't verify or perform" in result.response
    assert "https://undergrad.cornell.edu/students/advising/college-academic-advising" in result.response
    assert not result.tool_results


def test_supported_requirement_question_still_uses_model():
    result = asyncio.run(ConversationOrchestrator(
        ScriptedModel({"response": "I can look that up.", "tool_calls": [], "follow_up": None}),
        FixedToolRegistry(),
    ).run(ConversationTurnRequest(message="What are the Economics major requirements?")))
    assert result.response == "I can look that up."


def test_no_tool_call_returns_model_answer_and_reports_progress():
    events = []
    result = asyncio.run(ConversationOrchestrator(
        ScriptedModel({"response": "Hello.", "tool_calls": [], "follow_up": None}),
        FixedToolRegistry(),
    ).run(ConversationTurnRequest(message="Hello"), on_progress=lambda *event: events.append(event)))
    assert result.status == "completed" and result.response == "Hello."
    assert events == [("status", "Finding relevant course and program sources…")]


@pytest.mark.parametrize(("name", "arguments", "expected"), [
    ("search_curated_programs", {"query": "CS minor"}, "Checking the Cornell program catalog…"),
    ("search_courses", {"term": "FA25", "subject": "CS"}, "Searching courses in Fall 2025…"),
    ("search_courses", {"term": "FA25", "subject": "CS", "number": "2110"}, "Searching for CS 2110 in Fall 2025…"),
    ("get_course_reviews", {"subject": "CS", "number": "2110"}, "Getting reviews for CS 2110…"),
    ("get_course_reviews", {"subject": "<script>", "number": "2110"}, "Getting course reviews…"),
])
def test_tool_progress_describes_only_validated_identifiers(name, arguments, expected):
    assert _tool_progress(ToolCallRequest(name=name, arguments=arguments)) == expected


def test_model_follow_up_short_circuits_tool_dispatch():
    result = asyncio.run(ConversationOrchestrator(
        ScriptedModel({"response": "", "tool_calls": [], "follow_up": "Which term?"}),
        FixedToolRegistry(),
    ).run(ConversationTurnRequest(message="Find a course")))
    assert result.status == "follow_up"
    assert result.follow_up == "Which term?"


def test_malformed_model_reply_returns_unavailable():
    result = asyncio.run(ConversationOrchestrator(
        ScriptedModel("not JSON"), FixedToolRegistry(),
    ).run(ConversationTurnRequest(message="Find a course")))
    assert result.status == "unavailable"
    assert "invalid response" in result.response


def test_tool_result_is_synthesized_in_second_model_call():
    class Arguments(BaseModel):
        query: str

    model = ScriptedModel(
        {"response": "working", "tool_calls": [{"name": "lookup", "arguments": {"query": "math"}}], "follow_up": None},
        {"response": "Found math information.", "tool_calls": [], "follow_up": None},
    )
    registry = FixedToolRegistry((ToolDefinition("lookup", Arguments, lambda args: {"found": args.query}),))
    events = []
    result = asyncio.run(ConversationOrchestrator(model, registry).run(
        ConversationTurnRequest(message="Find math"), on_progress=lambda *event: events.append(event)))
    assert result.status == "completed"
    assert result.response == "Found math information."
    assert result.tool_results[0].data == {"found": "math"}
    assert ("tool_completed", "lookup") in events


def test_hosted_model_errors_are_safely_classified():
    result = asyncio.run(ConversationOrchestrator(
        ScriptedModel(OllamaError("rate_limited")), FixedToolRegistry(),
    ).run(ConversationTurnRequest(message="Find a course")))
    assert result.status == "unavailable"
    assert "rate limiting" in result.response


def full_plan_response(**updates):
    response = {"response": "I need the starting term.", "tool_calls": [],
                "follow_up": "Which term should the plan start in?", "workflow_state": {"status": "collecting"}}
    response.update(updates)
    return response


def test_full_plan_follow_up_returns_typed_workflow_state():
    result = asyncio.run(ConversationOrchestrator(
        ScriptedModel(full_plan_response()), FixedToolRegistry(),
    ).run(ConversationTurnRequest(message="Make me a semester plan", operation="full_plan")))
    assert result.status == "follow_up"
    assert result.workflow_state.status == "collecting"
    assert result.follow_up.startswith("Which term")


def test_full_plan_without_follow_up_returns_answer_and_state():
    result = asyncio.run(ConversationOrchestrator(
        ScriptedModel(full_plan_response(follow_up=None, response="I can help with that.")), FixedToolRegistry(),
    ).run(ConversationTurnRequest(message="Continue", operation="full_plan")))
    assert result.status == "completed"
    assert result.response == "I can help with that."
    assert result.workflow_state.status == "collecting"


def test_full_plan_invalid_workflow_state_is_rejected_without_echoing_values():
    result = asyncio.run(ConversationOrchestrator(
        ScriptedModel(full_plan_response(workflow_state={"status": "secret"})), FixedToolRegistry(),
    ).run(ConversationTurnRequest(message="Continue", operation="full_plan")))
    assert result.status == "unavailable"
    assert "invalid `workflow_state`" in result.response
    assert "secret" not in result.response


def test_full_plan_invalid_tool_call_and_non_text_follow_up_are_rejected():
    bad_call = asyncio.run(ConversationOrchestrator(
        ScriptedModel(full_plan_response(tool_calls=[{"name": "bad name", "arguments": {}}])), FixedToolRegistry(),
    ).run(ConversationTurnRequest(message="Continue", operation="full_plan")))
    assert bad_call.status == "unavailable" and "invalid `tool_calls`" in bad_call.response
    bad_follow_up = asyncio.run(ConversationOrchestrator(
        ScriptedModel(full_plan_response(follow_up=42)), FixedToolRegistry(),
    ).run(ConversationTurnRequest(message="Continue", operation="full_plan")))
    assert bad_follow_up.status == "unavailable" and "non-text `follow_up`" in bad_follow_up.response


@pytest.mark.parametrize("tool_calls", [None, {}])
def test_full_plan_still_rejects_missing_or_non_list_tool_calls(tool_calls):
    reply = full_plan_response(follow_up=None)
    if tool_calls is None:
        del reply["tool_calls"]
    else:
        reply["tool_calls"] = tool_calls
    result = asyncio.run(ConversationOrchestrator(
        ScriptedModel(reply), FixedToolRegistry(),
    ).run(ConversationTurnRequest(message="Create plan", operation="full_plan")))
    assert result.status == "unavailable"
    assert "missing or non-list `tool_calls`" in result.response


@pytest.mark.parametrize("operation", ["quick_lookup", "full_plan"])
def test_more_than_100_valid_tool_calls_remain_within_deadline(operation):
    class Arguments(BaseModel):
        query: str

    calls = [{"name": "lookup", "arguments": {"query": str(index)}} for index in range(101)]
    if operation == "full_plan":
        first = full_plan_response(follow_up=None, response="Working", tool_calls=calls)
        second = full_plan_response(follow_up=None, response="Evidence gathered.")
    else:
        first = {"response": "Working", "tool_calls": calls, "follow_up": None}
        second = {"response": "Evidence gathered.", "tool_calls": [], "follow_up": None}
    registry = FixedToolRegistry((ToolDefinition("lookup", Arguments, lambda args: {"query": args.query}),))
    result = asyncio.run(ConversationOrchestrator(ScriptedModel(first, second), registry).run(
        ConversationTurnRequest(message="Gather evidence", operation=operation)))
    assert result.status == "completed"
    assert result.response == "Evidence gathered."
    assert len(result.tool_results) == 101


def test_full_plan_rejects_repeated_call_then_returns_partial_result():
    class Arguments(BaseModel):
        query: str

    first = full_plan_response(follow_up=None, response="Working", tool_calls=[
        {"name": "lookup", "arguments": {"query": "math"}},
    ])
    repeat = full_plan_response(follow_up=None, response="Some results were incomplete.", tool_calls=[
        {"name": "lookup", "arguments": {"query": "math"}},
    ])
    registry = FixedToolRegistry((ToolDefinition("lookup", Arguments, lambda arg: {"query": arg.query}),))
    result = asyncio.run(ConversationOrchestrator(
        ScriptedModel(first, repeat, full_plan_response(follow_up=None, response="Done")), registry,
    ).run(ConversationTurnRequest(message="Create plan", operation="full_plan")))
    assert result.status == "partial"
    assert len(result.tool_results) == 1
    assert result.response == "Done"
    assert result.uncertainty


def roster_tool_result(courses):
    source = SourceResult(data=tuple(courses), completeness=Completeness.COMPLETE)
    return ToolCallResult(name="search_courses", status="completed", data=source)


def sample_course(code="CS 1110", title="Intro to CS", **updates):
    subject, number = code.split()
    fields = {"subject": subject, "number": number, "title": title, "term": "FA26",
              "citation": SourceCitation(source_name="cornell_roster",
                  url="https://classes.cornell.edu/browse/roster/FA26",
                  retrieved_at=datetime.now(timezone.utc))}
    fields.update(updates)
    return CourseRecord(**fields)


def test_course_fallback_formats_requested_number_and_optional_details():
    results = [roster_tool_result([
        sample_course(description="  Learn   programming. ", prerequisites="MATH 1110", credits=4),
        sample_course("CS 2110", "Data Structures"),
    ])]
    answer = ConversationOrchestrator._course_lookup_fallback("show 1 course", results)
    assert "CS 1110 — Intro to CS (4 credits)" in answer
    assert "Description: Learn programming." in answer
    assert "Prerequisites: MATH 1110" in answer
    assert "CS 2110" not in answer


def test_prerequisite_fallback_handles_explicit_and_missing_prerequisites():
    answer = ConversationOrchestrator._course_lookup_fallback(
        "What are the prerequisites before taking this?",
        [roster_tool_result([sample_course(prerequisites=None)])],
    )
    assert "The roster does not list explicit prerequisites." in answer
    assert "Here are the course roster results" not in answer


def test_course_fallback_handles_empty_results_and_non_roster_tools():
    assert ConversationOrchestrator._course_lookup_fallback("show courses", []) is None
    assert ConversationOrchestrator._course_lookup_fallback(
        "show courses", [ToolCallResult(name="other", status="completed", data={})]
    ) is None
    assert ConversationOrchestrator._course_lookup_fallback(
        "show courses", [roster_tool_result([])]
    ) is None


def test_plan_fallback_formats_empty_plan_and_caps_validation_notes():
    findings = tuple(PlanValidationFinding(code="requirement_unmet", severity="violation",
                                           message=f"Requirement {index} is unverified.") for index in range(13))
    validation = PlanValidationResult(status="failed", findings=findings, checked_course_count=0, citations=())
    plan = PlanningResult(status="partial", validation=validation, requested_semesters=2, covered_semesters=0)
    state = CoursePlanWorkflowState(program_query="Information Science", term="FA26")
    answer = ConversationOrchestrator._planning_result_fallback(plan, state)
    assert "draft for Information Science" in answer
    assert "Requested start term: FA26" in answer
    assert "no course placements" in answer
    assert "Validation notes:" in answer
    assert "1 additional findings" in answer


def test_plan_fallback_omits_indeterminate_details_and_uses_program_id():
    finding = PlanValidationFinding(code="course_unverified", severity="indeterminate",
                                    message="Course evidence is missing.")
    validation = PlanValidationResult(status="indeterminate", findings=(finding,), checked_course_count=0, citations=())
    plan = PlanningResult(status="indeterminate", validation=validation, requested_semesters=1, covered_semesters=0)
    answer = ConversationOrchestrator._planning_result_fallback(
        plan, CoursePlanWorkflowState(program_id="info-science")
    )
    assert "draft for info-science" in answer
    assert "Validation notes" not in answer
    assert "Indeterminate validation means" in answer
