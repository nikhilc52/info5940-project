"""Loopback-only FastAPI application for the local Course AIdvisor UI."""

from __future__ import annotations

import asyncio
import re
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Literal
from urllib.parse import urlsplit

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from aidvisor.agent import ConversationSnapshot, create_agent_application
from aidvisor.agent.application import requests_full_plan
from aidvisor.agent.contracts import ConversationQuizResult
from aidvisor.planning.contracts import PlacementAssessmentResult, PlanningResult
from shared_contracts_and_public_data_foundations.course_models import CourseRecord
from shared_contracts_and_public_data_foundations.contracts import SourceIssue

from .schemas import (
    AssessmentResponse, AssessmentSubmitRequest, AssessmentView,
    AssistantPayload, ChatProgressResponse, ChatRequest, ChatResponse, ChoiceView,
    PlanCourseView, PlanFindingView, PlanView, QuestionView, QuizCourseView, ScoreBandView,
    QuizStartRequest, QuizStartResponse, QuizView, SafeToolResult,
    SessionEndResponse, SessionStartRequest, SessionStartResponse, TranscriptEntry,
)
from .sessions import ActiveSession, InMemorySessionStore, SessionNotFound


_ROOT = Path(__file__).parent
_ALLOWED_HOSTS = {"127.0.0.1:8765", "localhost:8765", "[::1]:8765"}
_ALLOWED_ORIGINS = {f"http://{host}" for host in _ALLOWED_HOSTS}
_SAFE_TOOL_LABELS = {
    "search_courses": "Search Courses",
    "get_course_reviews": "Get Course Reviews",
    "search_curated_programs": "Search Curated Programs",
    "get_curated_program": "Get Curated Program",
    "map_requirement_progress": "Map Requirement Progress",
    "validate_plan": "Validate Plan",
    "build_or_refine_plan": "Build or Refine Plan",
    "assess_placement": "Assess Placement",
    "generate_placement_quiz": "Generate Placement Quiz",
}
_CITATION_HOSTS = {
    "cornell_roster": "classes.cornell.edu",
    "cu_reviews": "www.cureviews.org",
    "cornell_programs_catalog": "catalog.cornell.edu",
}
_MAX_BODY = 256 * 1024
_MAX_TURNS = 12


def create_app(shell_id: Literal["class-roster", "programs-of-study"]) -> FastAPI:
    store = InMemorySessionStore()
    application = create_agent_application()
    agent_lock = asyncio.Lock()

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        yield
        # Process exit drops all in-memory state and the server-only quiz keys.
        store.clear()

    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
    app.state.sessions = store
    app.state.agent = application
    app.state.agent_lock = agent_lock
    app.state.shell_id = shell_id
    app.mount("/static", StaticFiles(directory=_ROOT / "static", check_dir=False), name="static")

    @app.middleware("http")
    async def boundary_guard(request: Request, call_next):
        def rejection(status: int, detail: str):
            response = JSONResponse(status_code=status, content={"detail": detail})
            _apply_security_headers(response)
            return response

        host = request.headers.get("host", "").lower()
        if host not in _ALLOWED_HOSTS:
            return rejection(400, "Request host is not allowed.")
        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            origin = request.headers.get("origin")
            if origin and origin not in _ALLOWED_ORIGINS:
                return rejection(403, "Request origin is not allowed.")
            length = request.headers.get("content-length")
            if length:
                try:
                    if int(length) > _MAX_BODY:
                        return rejection(413, "Request body is too large.")
                except ValueError:
                    return rejection(400, "Invalid request length.")
            body = await request.body()
            if len(body) > _MAX_BODY:
                return rejection(413, "Request body is too large.")
            replayed = False
            async def replay_body():
                nonlocal replayed
                if not replayed:
                    replayed = True
                    return {"type": "http.request", "body": body, "more_body": False}
                return {"type": "http.request", "body": b"", "more_body": False}
            request._receive = replay_body
        response = await call_next(request)
        _apply_security_headers(response)
        return response

    @app.exception_handler(Exception)
    async def unexpected_error(_: Request, exc: Exception):
        # No exception payload, prompt, token, or academic content is logged.
        return JSONResponse(status_code=500, content={"detail": "The request could not be completed."})

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_: Request, __: RequestValidationError):
        return JSONResponse(status_code=422, content={"detail": "The request format or fields are invalid."})

    def current_session(x_aidvisor_session: str | None) -> tuple[str, ActiveSession]:
        if not x_aidvisor_session:
            raise HTTPException(401, "Session is unavailable. Start a new conversation.")
        try:
            return x_aidvisor_session, store.get(x_aidvisor_session)
        except SessionNotFound:
            raise HTTPException(401, "Session is unavailable. Start a new conversation.") from None

    def serialize_quiz(quiz, sequence: tuple[CourseRecord, ...]) -> QuizView:
        target_code = sequence[-1].course_code if sequence else None
        target_thresholds = [
            band.minimum_score for band in (quiz.rubric.score_bands if quiz.rubric else ())
            if band.suggested_start_course == target_code
        ]
        criterion = (
            f"Reach at least {min(target_thresholds):.1%} for the {target_code} readiness recommendation. This is informational, not official placement or prerequisite clearance."
            if target_thresholds else
            "Score bands map results to informational starting-course suggestions; there is no separate binary pass cutoff. This is not official placement or prerequisite clearance."
        )
        return QuizView(
            sequence_label=quiz.sequence_label,
            questions=tuple(QuestionView(
                question_id=item.question_id,
                prompt=item.prompt,
                choices=tuple(ChoiceView(choice_id=choice.choice_id, text=choice.text) for choice in item.choices),
                citations=tuple(_trusted_citations(item.evidence)),
            ) for item in quiz.questions),
            course_sequence=tuple(QuizCourseView(course_code=item.course_code, title=item.title) for item in sequence),
            readiness_criterion=criterion,
            score_bands=tuple(ScoreBandView(
                minimum_score=band.minimum_score,
                suggested_start_course=band.suggested_start_course,
                rationale=band.rationale,
            ) for band in (quiz.rubric.score_bands if quiz.rubric else ())),
        )

    def serialize_turn_result(result, work_duration_seconds: float) -> AssistantPayload:
        safe_results: list[SafeToolResult] = []
        result_issues: list[SourceIssue] = []
        for item in result.tool_results:
            result_issues.extend(item.issues)
            data = item.data
            plan_view = None
            assessment = None
            summary = None
            if isinstance(data, PlanningResult):
                plan_view = PlanView(
                    status=data.status,
                    validation_status=data.validation.status,
                    requested_semesters=data.requested_semesters,
                    covered_semesters=data.covered_semesters,
                    courses=tuple(PlanCourseView(
                        course_code=course.course_code,
                        title=course.record.title if course.record else None,
                        semester_index=course.semester_index,
                        roster_term=course.term,
                        provenance=course.provenance,
                    ) for course in data.courses),
                    findings=tuple(PlanFindingView(
                        severity=finding.severity,
                        message=finding.message,
                        course_codes=finding.course_codes,
                    ) for finding in data.validation.findings),
                )
                summary = "Deterministic validation: " + data.validation.status.title()
            elif isinstance(data, PlacementAssessmentResult):
                assessment = AssessmentView(
                    status=data.status, score=data.score,
                    suggested_start_course=data.suggested_start_course,
                    rationale=data.rationale, issues=data.issues,
                    citations=tuple(_trusted_citations(data.citations)),
                )
            elif isinstance(data, ConversationQuizResult):
                summary = data.message
            else:
                summary = item.message
            safe_results.append(SafeToolResult(
                name=_SAFE_TOOL_LABELS.get(item.name, "Supported operation"),
                status=item.status, message=item.message,
                plan=plan_view, assessment=assessment, summary=summary,
            ))
        return AssistantPayload(
            status=result.status,
            work_duration_seconds=work_duration_seconds,
            citations=tuple(_trusted_citations(result.citations)),
            issues=tuple(result_issues[:500]),
            uncertainty=tuple(result.uncertainty),
            tool_results=tuple(safe_results),
        )

    @app.get("/", include_in_schema=False)
    async def home():
        return FileResponse(_ROOT / "templates" / f"{shell_id}.html")

    @app.post("/api/session/start", response_model=SessionStartResponse)
    async def start_session(payload: SessionStartRequest):
        try:
            store.start(payload.session_token)
        except ValueError:
            raise HTTPException(409, "Unable to start this conversation. Reload the page.") from None
        return SessionStartResponse()

    @app.post("/api/session/end", response_model=SessionEndResponse)
    async def end_session(x_aidvisor_session: str | None = Header(default=None, alias="X-Aidvisor-Session")):
        if not x_aidvisor_session:
            raise HTTPException(401, "Session is unavailable.")
        try:
            store.end(x_aidvisor_session)
        except SessionNotFound:
            raise HTTPException(401, "Session is unavailable.") from None
        return SessionEndResponse()

    @app.post("/api/chat", response_model=ChatResponse)
    async def chat(payload: ChatRequest, x_aidvisor_session: str | None = Header(default=None, alias="X-Aidvisor-Session")):
        token, session = current_session(x_aidvisor_session)
        if agent_lock.locked():
            raise HTTPException(409, "A request is already being processed. Please wait for it to finish.")
        if len(session.transcript) >= 1000:
            raise HTTPException(413, "This conversation is full. Start a new conversation to continue.")
        previous = [{"role": item.role, "content": item.content} for item in session.transcript[-_MAX_TURNS:]]
        context = dict(session.context)
        if re.search(r"\b(?:cancel|forget|drop|stop)\b.{0,24}\bplan\b", payload.message, re.I):
            context.pop("active_workflow", None)
            context.pop("course_plan_state", None)
        elif requests_full_plan(payload.message, context):
            context["active_workflow"] = "course_plan"
        if context.get("active_workflow") == "course_plan":
            session.context["active_workflow"] = "course_plan"
        else:
            session.context.pop("active_workflow", None)
        context["conversation_history"] = previous
        session.transcript.append(TranscriptEntry(role="user", content=payload.message))
        session.progress_status = "Finding relevant course and program sources…"
        work_started = time.monotonic()

        def update_progress(event: str, detail: str) -> None:
            if event == "status":
                session.progress_status = detail[:120]

        try:
            async with agent_lock:
                turn = await application.respond(
                    ConversationSnapshot(context=context, operation="full_plan" if context.get("active_workflow") == "course_plan" else "quick_lookup"),
                    payload.message,
                    on_progress=update_progress,
                )
        except Exception:
            raise HTTPException(502, "The assistant could not complete this request. The conversation is still available.") from None
        finally:
            session.progress_status = None

        work_duration_seconds = time.monotonic() - work_started

        try:
            session = store.get(token)
        except SessionNotFound:
            raise HTTPException(401, "Session ended before the request completed.") from None

        if turn.workflow_state is not None:
            state = turn.workflow_state.model_dump(mode="json")
            has_plan = any(isinstance(item.data, PlanningResult) for item in turn.tool_results)
            if state["status"] == "generated" and not has_plan:
                state["status"] = "ready"
            session.context["course_plan_state"] = state
        for item in turn.tool_results:
            if isinstance(item.data, PlanningResult) and item.data.status == "complete":
                session.context.pop("course_plan_state", None)
                session.context.pop("active_workflow", None)
            if isinstance(item.data, ConversationQuizResult) and item.data.status == "completed" and item.data.quiz:
                session.quiz = item.data.quiz
                session.course_sequence = item.data.course_sequence
                session.answers = ()
        assistant_result = serialize_turn_result(turn, work_duration_seconds)
        session.transcript.append(TranscriptEntry(
            role="assistant", content=turn.response,
            result=assistant_result,
        ))
        # Return only an unsubmitted quiz. Once answers are recorded, later chat
        # turns must not re-render or reopen the completed placement panel.
        quiz_view = serialize_quiz(session.quiz, session.course_sequence) if session.quiz and not session.answers else None
        return ChatResponse(response=turn.response, transcript=tuple(session.transcript[-1000:]), result=assistant_result, quiz=quiz_view)

    @app.get("/api/chat/progress", response_model=ChatProgressResponse)
    async def chat_progress(x_aidvisor_session: str | None = Header(default=None, alias="X-Aidvisor-Session")):
        _, session = current_session(x_aidvisor_session)
        return ChatProgressResponse(status=session.progress_status)

    @app.post("/api/quiz/start", response_model=QuizStartResponse)
    async def quiz_start(payload: QuizStartRequest, x_aidvisor_session: str | None = Header(default=None, alias="X-Aidvisor-Session")):
        token, session = current_session(x_aidvisor_session)
        if agent_lock.locked():
            raise HTTPException(409, "A request is already being processed. Please wait for it to finish.")
        try:
            async with agent_lock:
                sequence = await asyncio.to_thread(application.retrieve_course_sequence, payload.term, payload.course_codes)
                if len(sequence) != len(payload.course_codes):
                    raise HTTPException(422, "The full course sequence could not be confirmed for that term.")
                generated = await application.generate_placement_quiz(payload.sequence_label, sequence)
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(502, "A quiz could not be prepared from those course details.") from None
        if generated.status != "completed" or generated.quiz is None:
            return QuizStartResponse(message=generated.message)
        try:
            session = store.get(token)
        except SessionNotFound:
            raise HTTPException(401, "Session ended before the quiz was ready.") from None
        session.quiz = generated.quiz
        session.course_sequence = sequence
        session.answers = ()
        return QuizStartResponse(message=generated.message, quiz=serialize_quiz(generated.quiz, sequence))

    @app.post("/api/quiz/assessment", response_model=AssessmentResponse)
    async def assess(payload: AssessmentSubmitRequest, x_aidvisor_session: str | None = Header(default=None, alias="X-Aidvisor-Session")):
        token, session = current_session(x_aidvisor_session)
        quiz = session.quiz
        if quiz is None or quiz.rubric is None:
            raise HTTPException(409, "There is no active quiz to assess.")
        expected = {question.question_id: {choice.choice_id for choice in question.choices} for question in quiz.questions}
        submitted = {answer.question_id: answer.selected_choice_id for answer in payload.answers}
        if len(submitted) != len(payload.answers) or set(submitted) != set(expected) or any(submitted[key] not in expected[key] for key in expected):
            raise HTTPException(422, "Submit exactly one valid answer for every question.")
        session.answers = payload.answers
        try:
            result = await asyncio.to_thread(application.assess_placement, quiz, payload.answers, session.course_sequence)
        except Exception:
            raise HTTPException(502, "The quiz could not be scored. Your answers remain in this session.") from None
        try:
            session = store.get(token)
        except SessionNotFound:
            raise HTTPException(401, "Session ended before scoring completed.") from None
        return AssessmentResponse(assessment=AssessmentView(
            status=result.status, score=result.score, suggested_start_course=result.suggested_start_course,
            rationale=result.rationale, issues=result.issues, citations=tuple(_trusted_citations(result.citations)),
        ))

    return app


def _trusted_citations(citations):
    safe = []
    for citation in citations:
        try:
            if citation.source_name in _CITATION_HOSTS and urlsplit(citation.url).hostname == _CITATION_HOSTS[citation.source_name]:
                safe.append(citation)
        except Exception:
            continue
    return safe


def _apply_security_headers(response) -> None:
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Cache-Control"] = "no-store"
