"""Cross-component HTTP workflows with synthetic course data and no network calls."""

import asyncio
import base64
from datetime import datetime, timezone

import httpx
import pytest

from aidvisor.agent.contracts import ConversationTurnResult, QuizGenerationResult
from aidvisor.agent.contracts import ToolCallRequest
from aidvisor.agent.application import build_unit_tool_definitions
from aidvisor.agent.tool_registry import FixedToolRegistry
from aidvisor.planning.contracts import (
    AnswerChoice, PlacementAnswer, PlacementAssessmentRequest, PlacementQuestion,
    PlacementQuiz, PlacementRubric, PlacementRubricItem, PlacementScoreBand,
)
from aidvisor.planning.placement import assess_placement
from aidvisor.ui.web.app import create_app
from shared_contracts_and_public_data_foundations.contracts import Completeness, SourceCitation, SourceResult
from shared_contracts_and_public_data_foundations.course_models import CourseRecord


TOKEN = base64.urlsafe_b64encode(b"i" * 32).rstrip(b"=").decode("ascii")


def _course(code):
    subject, number = code.split()
    return CourseRecord(
        subject=subject, number=number, title=f"Synthetic {code}", term="FA26",
        citation=SourceCitation(
            source_name="cornell_roster",
            url="https://classes.cornell.edu/browse/roster/FA26",
            retrieved_at=datetime.now(timezone.utc),
        ),
    )


def _quiz(citation):
    questions = tuple(PlacementQuestion(
        question_id=f"q{index}", prompt=f"Synthetic question {index}",
        choices=(AnswerChoice(choice_id="A", text="First"), AnswerChoice(choice_id="B", text="Second")),
        learning_objective="Synthetic objective", evidence=(citation,),
    ) for index in range(10))
    rubric = PlacementRubric(
        rubric_id="synthetic-rubric",
        items=tuple(PlacementRubricItem(question_id=f"q{index}", correct_choice_id="A") for index in range(10)),
        score_bands=(
            PlacementScoreBand(minimum_score=0, suggested_start_course="MATH 1110", rationale="Review basics."),
            PlacementScoreBand(minimum_score=0.8, suggested_start_course="MATH 2210", rationale="Ready for next course."),
        ),
    )
    return PlacementQuiz(quiz_id="synthetic-quiz", sequence_label="Synthetic sequence", questions=questions, rubric=rubric)


class FakeAgent:
    def __init__(self):
        self.snapshots = []
        self.fail = False

    async def respond(self, snapshot, message, *, on_progress=None):
        self.snapshots.append(snapshot)
        if self.fail:
            raise RuntimeError("private-model-output")
        return ConversationTurnResult(status="completed", response=f"Answer: {message}")

    def retrieve_course_sequence(self, term, codes):
        return tuple(_course(code) for code in codes)

    async def generate_placement_quiz(self, label, sequence):
        return QuizGenerationResult(status="completed", message="Quiz ready.", quiz=_quiz(sequence[0].citation))

    def assess_placement(self, quiz, answers, sequence):
        return assess_placement(PlacementAssessmentRequest(quiz=quiz, answers=answers, course_sequence=sequence))


@pytest.mark.parametrize("shell", ["class-roster", "programs-of-study"])
def test_session_multiturn_reset_and_error_boundary(monkeypatch, shell):
    agent = FakeAgent()
    monkeypatch.setattr("aidvisor.ui.web.app.create_agent_application", lambda: agent)
    app = create_app(shell)

    async def check():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1:8765") as client:
            page = await client.get("/")
            assert page.status_code == 200
            assert "text/html" in page.headers["content-type"]
            assert (await client.get("/static/app.js")).status_code == 200
            assert (await client.post("/api/session/start", json={"session_token": TOKEN})).status_code == 200
            headers = {"X-Aidvisor-Session": TOKEN}
            first = await client.post("/api/chat", json={"message": "Find INFO courses"}, headers=headers)
            second = await client.post("/api/chat", json={"message": "What about prerequisites?"}, headers=headers)
            assert first.status_code == second.status_code == 200
            assert [entry["role"] for entry in second.json()["transcript"]] == ["user", "assistant", "user", "assistant"]
            assert first.json()["result"]["work_duration_seconds"] >= 0
            assert first.json()["transcript"][-1]["result"]["work_duration_seconds"] == first.json()["result"]["work_duration_seconds"]
            assert agent.snapshots[1].context["conversation_history"][0]["content"] == "Find INFO courses"
            assert agent.snapshots[1].operation == "quick_lookup"
            agent.fail = True
            failure = await client.post("/api/chat", json={"message": "Third turn"}, headers=headers)
            assert failure.status_code == 502
            assert "private-model-output" not in failure.text
            assert app.state.sessions.get(TOKEN).transcript[-1].content == "Third turn"
            assert (await client.get("/api/chat/progress", headers=headers)).json() == {"status": None}
            assert (await client.post("/api/session/end", headers=headers)).status_code == 200
            assert (await client.post("/api/chat", json={"message": "After reset"}, headers=headers)).status_code == 401
            assert (await client.post("/api/session/start", json={"session_token": TOKEN})).status_code == 200
            assert app.state.sessions.get(TOKEN).transcript == []

    asyncio.run(check())


def test_progress_is_live_and_scoped_to_request_session(monkeypatch):
    class ProgressAgent(FakeAgent):
        def __init__(self):
            super().__init__()
            self.started = asyncio.Event()
            self.finish = asyncio.Event()

        async def respond(self, snapshot, message, *, on_progress=None):
            on_progress("status", "Searching courses in Fall 2025…")
            self.started.set()
            await self.finish.wait()
            return ConversationTurnResult(status="completed", response="Courses found.")

    agent = ProgressAgent()
    monkeypatch.setattr("aidvisor.ui.web.app.create_agent_application", lambda: agent)
    app = create_app("class-roster")
    other_token = base64.urlsafe_b64encode(b"j" * 32).rstrip(b"=").decode("ascii")

    async def check():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1:8765") as client:
            for token in (TOKEN, other_token):
                assert (await client.post("/api/session/start", json={"session_token": token})).status_code == 200
            chat = asyncio.create_task(client.post("/api/chat", json={"message": "Find CS courses"}, headers={"X-Aidvisor-Session": TOKEN}))
            await asyncio.wait_for(agent.started.wait(), timeout=2)
            own = await client.get("/api/chat/progress", headers={"X-Aidvisor-Session": TOKEN})
            other = await client.get("/api/chat/progress", headers={"X-Aidvisor-Session": other_token})
            assert own.json() == {"status": "Searching courses in Fall 2025…"}
            assert own.headers["cache-control"] == "no-store"
            assert other.json() == {"status": None}
            assert (await client.get("/api/chat/progress")).status_code == 401
            agent.finish.set()
            assert (await chat).status_code == 200
            assert (await client.get("/api/chat/progress", headers={"X-Aidvisor-Session": TOKEN})).json() == {"status": None}

    asyncio.run(check())


def test_source_contract_flows_through_fixed_tool_to_plan_validation(monkeypatch, tmp_path):
    from aidvisor.agent import application

    course = _course("CS 2110")
    queries = []

    def fake_search(query, *, deadline):
        queries.append((query.term, query.subject, query.number))
        return SourceResult(data=(course,), citations=(course.citation,), completeness=Completeness.COMPLETE)

    monkeypatch.setattr(application, "search_courses", fake_search)
    registry = FixedToolRegistry(build_unit_tool_definitions(tmp_path / "missing-catalog.json"))
    searched = registry.dispatch(ToolCallRequest(name="search_courses", arguments={
        "term": "FA26", "subject": "cs", "number": "2110", "max_results": 1,
    }))
    assert searched.status == "completed"
    assert queries == [("FA26", "CS", "2110")]
    assert searched.citations == (course.citation,)

    validation = registry.dispatch(ToolCallRequest(name="validate_plan", arguments={
        "courses": [{
            "course_code": course.course_code, "semester_index": 1, "term": "FA26",
            "record": searched.data.data[0].model_dump(mode="json"), "provenance": "roster_confirmed",
        }],
        "prerequisite_rules": [{
            "course_code": "CS 2110", "required_course_codes": ["CS 1110"],
            "citation": course.citation.model_dump(mode="json"),
        }],
    }))
    assert validation.status == "completed"
    assert any(finding.code == "prerequisite_violation" for finding in validation.data.findings)
    assert course.citation in validation.citations


def test_quiz_round_trip_hides_answer_key_and_scores(monkeypatch):
    monkeypatch.setattr("aidvisor.ui.web.app.create_agent_application", FakeAgent)
    app = create_app("class-roster")

    async def check():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1:8765") as client:
            await client.post("/api/session/start", json={"session_token": TOKEN})
            headers = {"X-Aidvisor-Session": TOKEN}
            start = await client.post("/api/quiz/start", json={
                "sequence_label": "Synthetic sequence", "term": "FA26",
                "course_codes": ["MATH 1110", "MATH 2210"],
            }, headers=headers)
            assert start.status_code == 200, start.text
            view = start.json()["quiz"]
            assert len(view["questions"]) == 10
            assert "rubric" not in start.text
            assert "correct_choice_id" not in start.text
            assert len(view["questions"][0]["citations"]) == 1
            bad = await client.post("/api/quiz/assessment", json={"answers": [{"question_id": "q0", "selected_choice_id": "A"}]}, headers=headers)
            assert bad.status_code == 422
            answers = [{"question_id": f"q{index}", "selected_choice_id": "A"} for index in range(10)]
            scored = await client.post("/api/quiz/assessment", json={"answers": answers}, headers=headers)
            assert scored.status_code == 200, scored.text
            assert scored.json()["assessment"]["score"] == 1.0
            assert scored.json()["assessment"]["suggested_start_course"] == "MATH 2210"
            assert "correct_choice_id" not in scored.text

    asyncio.run(check())
