"""Real Chromium workflows against FastAPI with a synthetic in-process agent."""

import threading
import time
from datetime import datetime, timezone

import pytest
import uvicorn
from playwright.sync_api import expect, sync_playwright

from aidvisor.agent.contracts import ConversationTurnResult, QuizGenerationResult
from aidvisor.planning.contracts import (
    AnswerChoice, PlacementAssessmentRequest, PlacementQuestion, PlacementQuiz,
    PlacementRubric, PlacementRubricItem, PlacementScoreBand,
)
from aidvisor.planning.placement import assess_placement
from aidvisor.ui.web.app import create_app
from shared_contracts_and_public_data_foundations.contracts import SourceCitation
from shared_contracts_and_public_data_foundations.course_models import CourseRecord


BASE_URL = "http://127.0.0.1:8765"


def _citation():
    return SourceCitation(
        source_name="cornell_roster",
        url="https://classes.cornell.edu/browse/roster/FA26",
        retrieved_at=datetime.now(timezone.utc),
    )


def _course(code):
    subject, number = code.split()
    return CourseRecord(
        subject=subject, number=number, title=f"Synthetic {code}",
        term="FA26", citation=_citation(),
    )


def _quiz(citation):
    questions = tuple(PlacementQuestion(
        question_id=f"q{index}", prompt=f"Synthetic question {index}",
        choices=(AnswerChoice(choice_id="A", text="First"), AnswerChoice(choice_id="B", text="Second")),
        learning_objective="Synthetic objective", evidence=(citation,),
    ) for index in range(10))
    return PlacementQuiz(
        quiz_id="browser-quiz", sequence_label="Synthetic sequence", questions=questions,
        rubric=PlacementRubric(
            rubric_id="browser-rubric",
            items=tuple(PlacementRubricItem(question_id=f"q{index}", correct_choice_id="A") for index in range(10)),
            score_bands=(
                PlacementScoreBand(minimum_score=0, suggested_start_course="MATH 1110", rationale="Review basics."),
                PlacementScoreBand(minimum_score=0.8, suggested_start_course="MATH 2210", rationale="Ready for next course."),
            ),
        ),
    )


class BrowserAgent:
    def __init__(self):
        self.snapshots = []

    async def respond(self, snapshot, message):
        self.snapshots.append(snapshot)
        if message == "Trigger bounded error":
            raise RuntimeError("private-model-detail")
        if message == "Show advising link":
            return ConversationTurnResult(
                status="completed",
                response="See [Cornell College Academic Advising](https://undergrad.cornell.edu/students/advising/college-academic-advising).",
            )
        return ConversationTurnResult(
            status="completed", response=f"Synthetic answer: {message}", citations=(_citation(),),
        )

    def retrieve_course_sequence(self, term, codes):
        return tuple(_course(code) for code in codes)

    async def generate_placement_quiz(self, label, sequence):
        return QuizGenerationResult(status="completed", message="Quiz ready.", quiz=_quiz(sequence[0].citation))

    def assess_placement(self, quiz, answers, sequence):
        return assess_placement(PlacementAssessmentRequest(quiz=quiz, answers=answers, course_sequence=sequence))


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as playwright:
        instance = playwright.chromium.launch(headless=True)
        yield instance
        instance.close()


@pytest.fixture
def served_app(monkeypatch, request):
    agent = BrowserAgent()
    monkeypatch.setattr("aidvisor.ui.web.app.create_agent_application", lambda: agent)
    app = create_app(request.param)
    server = uvicorn.Server(uvicorn.Config(
        app, host="127.0.0.1", port=8765, log_level="error", access_log=False,
    ))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(100):
        if server.started:
            break
        if not thread.is_alive():
            raise RuntimeError("Browser test server stopped before startup")
        time.sleep(0.05)
    else:
        raise RuntimeError("Browser test server did not start")
    yield agent
    server.should_exit = True
    thread.join(timeout=10)
    assert not thread.is_alive()


def _open_page(browser):
    page = browser.new_page()
    with page.expect_response(lambda response: response.url.endswith("/api/session/start") and response.status == 200):
        page.goto(BASE_URL)
    return page


@pytest.mark.parametrize("served_app", ["class-roster", "programs-of-study"], indirect=True)
def test_chat_citations_reset_and_bounded_error_in_both_shells(browser, served_app):
    page = _open_page(browser)
    try:
        expect(page.locator(".privacy")).to_contain_text("hosted Ollama Cloud")
        expect(page.locator("#transcript")).to_contain_text("Hi! I can help")
        page.locator("#message").fill("Find INFO courses")
        page.get_by_test_id("send-message").click()
        expect(page.locator("#transcript article.assistant")).to_contain_text("Synthetic answer: Find INFO courses")
        source = page.locator("#transcript details.source-disclosure")
        expect(source).to_have_count(1)
        assert source.get_attribute("open") is None
        source.locator("summary").click()
        expect(source.locator("a")).to_have_attribute("href", "https://classes.cornell.edu/browse/roster/FA26")

        page.locator("#message").fill("What about prerequisites?")
        page.get_by_test_id("send-message").click()
        expect(page.locator("#transcript article.assistant")).to_have_count(2)
        assert served_app.snapshots[1].context["conversation_history"][0]["content"] == "Find INFO courses"

        page.locator("#message").fill("Show advising link")
        page.get_by_test_id("send-message").click()
        advising = page.locator("#transcript article.assistant a[href*='college-academic-advising']")
        expect(advising).to_have_attribute(
            "href", "https://undergrad.cornell.edu/students/advising/college-academic-advising",
        )

        page.locator("#message").fill("Trigger bounded error")
        page.get_by_test_id("send-message").click()
        expect(page.locator("#transcript")).to_contain_text("The assistant could not complete this request")
        expect(page.locator("#transcript")).not_to_contain_text("private-model-detail")

        with page.expect_response(lambda response: response.url.endswith("/api/session/start") and response.status == 200):
            page.get_by_test_id("reset-session").click()
        expect(page.locator("#transcript article")).to_have_count(0)
        expect(page.locator("#transcript")).to_contain_text("Hi! I can help")
    finally:
        page.close()


@pytest.mark.parametrize("served_app", ["class-roster"], indirect=True)
def test_quiz_render_submit_and_clear_without_answer_key(browser, served_app):
    page = _open_page(browser)
    try:
        page.locator(".quiz-panel summary").click()
        page.locator('#quiz-start input[name="label"]').fill("Synthetic sequence")
        page.locator('#quiz-start input[name="codes"]').fill("MATH 1110, MATH 2210")
        page.get_by_role("button", name="Prepare quiz").click()
        questions = page.locator("#quiz-answer .quiz-question")
        expect(questions).to_have_count(10)
        expect(page.locator("#quiz-answer")).not_to_contain_text("correct_choice_id")
        for question in questions.all():
            question.locator('input[value="A"]').check()
        page.get_by_test_id("quiz-submit").click()
        expect(page.locator(".quiz-result")).to_contain_text("Weighted score: 100.0%")
        expect(page.locator(".quiz-result")).to_contain_text("MATH 2210")
        expect(page.locator(".quiz-result")).not_to_contain_text("correct_choice_id")
        with page.expect_response(lambda response: response.url.endswith("/api/session/start") and response.status == 200):
            page.get_by_test_id("reset-session").click()
        expect(page.locator("#quiz-host")).to_have_count(0)
    finally:
        page.close()
