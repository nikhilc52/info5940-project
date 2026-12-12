"""Bounded transient contracts for Unit 3 orchestration."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from aidvisor.planning.contracts import (
    AdvisoryPlanReviewResult, PlacementQuiz, PlanValidationResult,
)
from shared_contracts_and_public_data_foundations.course_models import CourseRecord
from shared_contracts_and_public_data_foundations.contracts import SourceCitation, SourceIssue


class AgentModel(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", str_strip_whitespace=True)


class ToolCallRequest(AgentModel):
    name: str = Field(min_length=1, max_length=80, pattern=r"^[a-z][a-z0-9_]{0,79}$")
    arguments: dict[str, Any] = Field(default_factory=dict, max_length=40)


class ToolCallResult(AgentModel):
    name: str
    status: Literal["completed", "partial", "rejected", "unavailable"]
    data: Any = None
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=1000)
    issues: tuple[SourceIssue, ...] = Field(default=(), max_length=500)
    message: str | None = Field(default=None, max_length=500)


class CoursePlanWorkflowState(AgentModel):
    """Small session-only plan state carried across conversational turns."""

    status: Literal["collecting", "ready", "generated"] = "collecting"
    program_query: str | None = Field(default=None, max_length=200)
    program_id: str | None = Field(default=None, max_length=120)
    college: str | None = Field(default=None, max_length=200)
    requested_semesters: int | None = Field(default=None, ge=1, le=8)
    completed_course_codes: tuple[str, ...] = Field(default=(), max_length=200)
    reported_transfer_credit_course_codes: tuple[str, ...] = Field(default=(), max_length=200)
    term: str | None = Field(default=None, pattern=r"^(FA|WI|SP|SU)\d{2}$")
    preferences: tuple[str, ...] = Field(default=(), max_length=30)
    missing_inputs: tuple[str, ...] = Field(default=(), max_length=20)


class ConversationTurnRequest(AgentModel):
    message: str = Field(min_length=1, max_length=8000)
    context: dict[str, Any] = Field(default_factory=dict, max_length=30)
    operation: Literal["quick_lookup", "full_plan", "placement_quiz"] = "quick_lookup"


class ConversationTurnResult(AgentModel):
    status: Literal["completed", "partial", "follow_up", "unavailable"]
    response: str = Field(min_length=1, max_length=8000)
    tool_results: tuple[ToolCallResult, ...] = Field(default=(), max_length=100)
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=1000)
    follow_up: str | None = Field(default=None, max_length=1000)
    uncertainty: tuple[str, ...] = Field(default=(), max_length=100)
    workflow_state: CoursePlanWorkflowState | None = None


class QuizGenerationResult(AgentModel):
    status: Literal["completed", "insufficient_evidence", "unavailable", "invalid"]
    quiz: PlacementQuiz | None = None
    message: str = Field(min_length=1, max_length=500)


class ConversationQuizRequest(AgentModel):
    """Minimum student-provided details needed to ground a conversational quiz."""

    sequence_label: str = Field(min_length=1, max_length=200, description="Student-provided placement goal, such as Readiness for MATH 2210.")
    term: str = Field(pattern=r"^(FA|WI|SP|SU)\d{2}$", description="Cornell roster term such as FA26.")
    course_codes: tuple[str, ...] = Field(min_length=2, max_length=30, description="Explicit ordered course codes: list prerequisite course(s) first and the target course last, such as MATH 1110, MATH 2210.")


class ConversationQuizResult(AgentModel):
    """Session-ready quiz packet; UI must not render its rubric or answer key."""

    status: Literal["completed", "insufficient_evidence", "unavailable", "invalid"]
    sequence_label: str = Field(min_length=1, max_length=200)
    course_sequence: tuple[CourseRecord, ...] = Field(default=(), max_length=30)
    quiz: PlacementQuiz | None = None
    message: str = Field(min_length=1, max_length=500)


class PlanReviewOutcome(AgentModel):
    deterministic: PlanValidationResult
    review: AdvisoryPlanReviewResult
    advisory: Literal[True] = True


FailureCategory = Literal["timeout", "unavailable", "malformed", "invalid_call", "insufficient_evidence"]
