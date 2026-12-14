"""Bounded same-origin HTTP contracts for the local FastAPI demo."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from aidvisor.agent.contracts import ConversationQuizRequest
from aidvisor.planning.contracts import PlacementAnswer
from shared_contracts_and_public_data_foundations.contracts import SourceCitation, SourceIssue


class WebModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)


class SessionStartRequest(WebModel):
    session_token: str = Field(pattern=r"^[A-Za-z0-9_-]{43}$")


class SessionStartResponse(WebModel):
    status: Literal["started"] = "started"


class ChatRequest(WebModel):
    message: str = Field(min_length=1, max_length=8000)


class QuizStartRequest(WebModel):
    sequence_label: str = Field(min_length=1, max_length=200)
    term: str = Field(pattern=r"^(FA|WI|SP|SU)\d{2}$")
    course_codes: tuple[str, ...] = Field(min_length=2, max_length=30)

    def as_agent_request(self) -> ConversationQuizRequest:
        return ConversationQuizRequest(
            sequence_label=self.sequence_label,
            term=self.term,
            course_codes=self.course_codes,
        )


class AssessmentSubmitRequest(WebModel):
    answers: tuple[PlacementAnswer, ...] = Field(min_length=1, max_length=15)


class ChoiceView(WebModel):
    choice_id: str = Field(min_length=1, max_length=20)
    text: str = Field(min_length=1, max_length=500)


class QuestionView(WebModel):
    question_id: str = Field(min_length=1, max_length=40)
    prompt: str = Field(min_length=1, max_length=1500)
    choices: tuple[ChoiceView, ...] = Field(min_length=2, max_length=6)
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=10)


class QuizCourseView(WebModel):
    course_code: str = Field(min_length=1, max_length=20)
    title: str = Field(min_length=1, max_length=300)


class ScoreBandView(WebModel):
    minimum_score: float = Field(ge=0, le=1)
    suggested_start_course: str = Field(min_length=1, max_length=20)
    rationale: str = Field(min_length=1, max_length=1000)


class QuizView(WebModel):
    sequence_label: str = Field(min_length=1, max_length=200)
    questions: tuple[QuestionView, ...] = Field(min_length=10, max_length=15)
    course_sequence: tuple[QuizCourseView, ...] = Field(default=(), max_length=30)
    readiness_criterion: str = Field(min_length=1, max_length=500)
    score_bands: tuple[ScoreBandView, ...] = Field(default=(), max_length=8)


class PlanCourseView(WebModel):
    course_code: str
    title: str | None = None
    semester_index: int = Field(ge=1, le=8)
    roster_term: str | None = None
    provenance: str


class PlanFindingView(WebModel):
    severity: Literal["violation", "indeterminate", "information"]
    message: str = Field(min_length=1, max_length=500)
    course_codes: tuple[str, ...] = Field(default=(), max_length=50)


class PlanView(WebModel):
    status: Literal["complete", "partial", "indeterminate"]
    validation_status: Literal["passed", "failed", "indeterminate"]
    requested_semesters: int = Field(ge=1, le=8)
    covered_semesters: int = Field(ge=0, le=8)
    courses: tuple[PlanCourseView, ...] = Field(default=(), max_length=200)
    findings: tuple[PlanFindingView, ...] = Field(default=(), max_length=2000)


class AssessmentView(WebModel):
    status: Literal["suggested", "unresolved"]
    score: float | None = Field(default=None, ge=0, le=1)
    suggested_start_course: str | None = Field(default=None, max_length=20)
    rationale: str = Field(min_length=1, max_length=1500)
    issues: tuple[str, ...] = Field(default=(), max_length=50)
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=100)


class SafeToolResult(WebModel):
    name: str = Field(min_length=1, max_length=80)
    status: Literal["completed", "partial", "rejected", "unavailable"]
    message: str | None = Field(default=None, max_length=500)
    plan: PlanView | None = None
    assessment: AssessmentView | None = None
    summary: str | None = Field(default=None, max_length=500)


class AssistantPayload(WebModel):
    status: Literal["completed", "partial", "follow_up", "unavailable"]
    work_duration_seconds: float | None = Field(default=None, ge=0)
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=1000)
    issues: tuple[SourceIssue, ...] = Field(default=(), max_length=500)
    uncertainty: tuple[str, ...] = Field(default=(), max_length=100)
    tool_results: tuple[SafeToolResult, ...] = Field(default=())


class TranscriptEntry(WebModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=8000)
    result: AssistantPayload | None = None


class ChatResponse(WebModel):
    response: str = Field(min_length=1, max_length=8000)
    transcript: tuple[TranscriptEntry, ...] = Field(default=(), max_length=1000)
    result: AssistantPayload
    quiz: QuizView | None = None


class ChatProgressResponse(WebModel):
    status: str | None = Field(default=None, max_length=120)


class QuizStartResponse(WebModel):
    message: str = Field(min_length=1, max_length=500)
    quiz: QuizView | None = None


class AssessmentResponse(WebModel):
    assessment: AssessmentView


class SessionEndResponse(WebModel):
    status: Literal["ended"] = "ended"


class ErrorResponse(WebModel):
    detail: str = Field(min_length=1, max_length=300)
