"""Bounded transient contracts for Unit 3 orchestration."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from aidvisor.planning.contracts import (
    AdvisoryPlanReviewResult, PlacementQuiz, PlanValidationResult,
)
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


class ConversationTurnRequest(AgentModel):
    message: str = Field(min_length=1, max_length=8000)
    context: dict[str, Any] = Field(default_factory=dict, max_length=30)
    operation: Literal["quick_lookup", "full_plan"] = "quick_lookup"


class ConversationTurnResult(AgentModel):
    status: Literal["completed", "partial", "follow_up", "unavailable"]
    response: str = Field(min_length=1, max_length=8000)
    tool_results: tuple[ToolCallResult, ...] = Field(default=(), max_length=100)
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=1000)
    follow_up: str | None = Field(default=None, max_length=1000)
    uncertainty: tuple[str, ...] = Field(default=(), max_length=100)


class QuizGenerationResult(AgentModel):
    status: Literal["completed", "insufficient_evidence", "unavailable", "invalid"]
    quiz: PlacementQuiz | None = None
    message: str = Field(min_length=1, max_length=500)


class PlanReviewOutcome(AgentModel):
    deterministic: PlanValidationResult
    review: AdvisoryPlanReviewResult
    advisory: Literal[True] = True


FailureCategory = Literal["timeout", "unavailable", "malformed", "invalid_call", "insufficient_evidence"]
