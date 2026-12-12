"""Application-level composition and typed interface for Unit 4."""

from __future__ import annotations

import asyncio
import re
import time
from pathlib import Path
from typing import Any, Callable, Literal

from pydantic import Field

from aidvisor.planning.contracts import (
    PlacementAnswer,
    PlacementAssessmentRequest,
    PlacementAssessmentResult,
    PlacementQuiz,
    PlanAssemblyRequest,
    PlanValidationRequest,
    PlanValidationResult,
    RequirementMappingRequest,
    ReviewSentimentRequest,
)
from aidvisor.planning.mapping import map_progress
from aidvisor.planning.placement import assess_placement
from aidvisor.planning.planning import build_or_refine_plan
from aidvisor.planning.sentiment import score_reviews
from aidvisor.planning.validation import validate_plan
from shared_contracts_and_public_data_foundations.catalog.repository import CuratedProgramRepository
from shared_contracts_and_public_data_foundations.contracts import SourceCitation
from shared_contracts_and_public_data_foundations.course_models import CourseRecord
from shared_contracts_and_public_data_foundations.queries import CourseIdentityQuery, CourseQuery
from shared_contracts_and_public_data_foundations.sources.cornell_roster import search_courses
from shared_contracts_and_public_data_foundations.sources.cu_reviews import get_reviews

from .contracts import (
    AgentModel,
    ConversationTurnRequest,
    ConversationTurnResult,
    ConversationQuizRequest,
    ConversationQuizResult,
    PlanReviewOutcome,
    QuizGenerationResult,
)
from .ollama_client import OllamaClient
from .orchestrator import ConversationOrchestrator
from .plan_review import PlanEvidenceReviewer
from .quiz_generation import PlacementQuizGenerator
from .tool_registry import FixedToolRegistry, ToolDefinition


class ConversationSnapshot(AgentModel):
    """Minimal transient context supplied by the active UI session."""

    context: dict[str, Any] = Field(default_factory=dict, max_length=30)
    operation: Literal["quick_lookup", "full_plan", "placement_quiz"] = "quick_lookup"


class ProgramLookupRequest(AgentModel):
    program_id: str = Field(min_length=1, max_length=120)


class RequirementProgressRequest(AgentModel):
    selected_program_ids: tuple[str, ...] = Field(min_length=1, max_length=20)
    completed_course_codes: tuple[str, ...] = Field(default=(), max_length=200)
    proposed_course_codes: tuple[str, ...] = Field(default=(), max_length=200)


class ProgramSearchRequest(AgentModel):
    query: str = Field(min_length=2, max_length=120, description="Concise program title or topic keywords, such as economics or information science; omit major/minor/program and conversational filler words. If no topic is provided, ask a follow-up instead of listing the full catalog.")
    max_results: int = Field(default=5, ge=1, le=5, description="Maximum number of matching full program records to return.")


class AgentApplication:
    """Unit 3 facade; keeps model and fixed-tool composition behind one API."""

    def __init__(
        self,
        orchestrator: ConversationOrchestrator,
        quiz_generator: PlacementQuizGenerator,
        reviewer: PlanEvidenceReviewer,
    ):
        self._orchestrator = orchestrator
        self._quiz_generator = quiz_generator
        self._reviewer = reviewer

    async def respond(
        self,
        snapshot: ConversationSnapshot,
        message: str,
        *,
        on_progress: Callable[[str, str], None] | None = None,
    ) -> ConversationTurnResult:
        """Respond to exactly one new message using the current session snapshot."""
        operation = snapshot.operation
        if operation == "quick_lookup" and _requests_placement_quiz(message):
            operation = "placement_quiz"
        elif operation == "quick_lookup" and requests_full_plan(message, snapshot.context):
            operation = "full_plan"
        request = ConversationTurnRequest(
            message=message,
            context=snapshot.context,
            operation=operation,
        )
        return await self._orchestrator.run(request, on_progress=on_progress)

    async def generate_placement_quiz(
        self, sequence_label: str, course_sequence: tuple[CourseRecord, ...]
    ) -> QuizGenerationResult:
        """Generate a validated quiz from supplied course-sequence evidence."""
        return await self._quiz_generator.generate(sequence_label, course_sequence)

    def retrieve_course_sequence(
        self, term: str, course_codes: tuple[str, ...]
    ) -> tuple[CourseRecord, ...]:
        """Retrieve only roster-confirmed records for a requested sequence."""
        return _retrieve_course_sequence(term, course_codes)

    def assess_placement(
        self,
        quiz: PlacementQuiz,
        answers: tuple[PlacementAnswer, ...],
        course_sequence: tuple[CourseRecord, ...],
    ) -> PlacementAssessmentResult:
        """Delegate completed quiz scoring to the deterministic Unit 2 service."""
        return assess_placement(PlacementAssessmentRequest(
            quiz=quiz, answers=answers, course_sequence=course_sequence
        ))

    async def review_plan(
        self,
        plan: object,
        deterministic: PlanValidationResult,
        evidence: tuple[SourceCitation, ...],
        remaining_seconds: float,
    ) -> PlanReviewOutcome:
        """Run Unit 3's bounded evidence review without changing deterministic status."""
        return await self._reviewer.review(plan, deterministic, evidence, remaining_seconds)


def create_agent_application(
    tool_definitions: tuple[ToolDefinition, ...] | None = None,
    *,
    model: OllamaClient | None = None,
    catalog_path: Path | None = None,
) -> AgentApplication:
    """Compose a local agent with an explicit, fixed set of typed tool bindings.

    Unit 3 binds the approved Unit 1/2 capabilities by default. Callers may
    supply a narrower task-specific allowlist, catalog location, or model.
    """
    local_model = model or OllamaClient()
    quiz_generator = PlacementQuizGenerator(local_model)
    registry = FixedToolRegistry(
        tool_definitions if tool_definitions is not None else build_unit_tool_definitions(catalog_path, quiz_generator)
    )
    return AgentApplication(
        ConversationOrchestrator(local_model, registry),
        quiz_generator,
        PlanEvidenceReviewer(local_model),
    )


def _requests_placement_quiz(message: str) -> bool:
    has_quiz = re.search(r"\bquiz\b", message, re.IGNORECASE)
    asks_to_take_or_generate = re.search(
        r"\b(?:generate|make|create|prepare|build|take|start|give|quiz\s+me)\b",
        message,
        re.IGNORECASE,
    )
    return bool(has_quiz and asks_to_take_or_generate)


def requests_full_plan(message: str, context: dict[str, Any] | None = None) -> bool:
    """Recognize explicit plan requests and turns in an active plan workflow."""
    lowered = message.casefold()
    if re.search(r"\b(?:cancel|forget|drop|stop)\b.{0,24}\bplan\b", lowered):
        return False
    if (context or {}).get("active_workflow") == "course_plan":
        return True
    return bool(
        re.search(r"\b(?:course|academic|semester)\s+plan\b", lowered)
        or re.search(r"\b(?:generate|make|create|build|draft|revise|update)\b.{0,60}\bplan\b", lowered)
        or re.search(r"\bplan\b.{0,60}\b(?:major|degree|semester|coursework|graduate)\b", lowered)
    )


def _retrieve_course_sequence(term: str, course_codes: tuple[str, ...]) -> tuple[CourseRecord, ...]:
    if not 1 <= len(course_codes) <= 30:
        raise ValueError("course sequence must contain between one and thirty course codes")
    if re.fullmatch(r"(?:FA|WI|SP|SU)\d{2}", term) is None:
        raise ValueError("roster term is invalid")
    deadline = time.monotonic() + 30.0
    records: list[CourseRecord] = []
    for raw_code in course_codes:
        match = re.fullmatch(r"\s*([A-Za-z]{2,6})\s+(\d{4}[A-Za-z]?)\s*", raw_code)
        if match is None:
            raise ValueError("course code is invalid")
        if time.monotonic() >= deadline:
            break
        query = CourseQuery(term=term, subject=match.group(1), number=match.group(2), max_results=1)
        result = search_courses(query, deadline=deadline)
        records.extend(result.data)
    return tuple(records)


def build_unit_tool_definitions(
    catalog_path: Path | None = None,
    quiz_generator: PlacementQuizGenerator | None = None,
) -> tuple[ToolDefinition, ...]:
    """Bind task-relevant Unit 1 sources and Unit 2 services to fixed names."""
    active_catalog = catalog_path or Path(__file__).parents[3] / "data" / "catalog" / "active.json"
    programs = CuratedProgramRepository(active_catalog)

    def roster_search(query: CourseQuery):
        return search_courses(query, deadline=time.monotonic() + 30.0)

    def reviews_lookup(query: CourseIdentityQuery):
        source_result = get_reviews(query, deadline=time.monotonic() + 30.0)
        sentiment = score_reviews(ReviewSentimentRequest(reviews=source_result.data))
        return {"source_result": source_result, "sentiment": sentiment}

    def search_programs(request: ProgramSearchRequest):
        return programs.search_programs(request.query, max_results=request.max_results)

    def get_program(request: ProgramLookupRequest):
        return programs.get_program(request.program_id)

    def map_requirement_progress(request: RequirementProgressRequest):
        records = tuple(
            record for program_id in request.selected_program_ids
            if (record := programs.get_program(program_id)) is not None
        )
        return map_progress(RequirementMappingRequest(
            selected_program_ids=request.selected_program_ids,
            program_records=records,
            completed_course_codes=request.completed_course_codes,
            proposed_course_codes=request.proposed_course_codes,
            coverage_report=programs.coverage_report(),
        ))

    def generate_placement_quiz(request: ConversationQuizRequest):
        sequence = _retrieve_course_sequence(request.term, request.course_codes)
        if len(sequence) != len(request.course_codes):
            return ConversationQuizResult(
                status="insufficient_evidence", sequence_label=request.sequence_label,
                course_sequence=sequence, message="I couldn't confirm every course in that sequence for the selected term, so I didn't create a partial quiz.",
            )
        if quiz_generator is None:
            return ConversationQuizResult(
                status="unavailable", sequence_label=request.sequence_label,
                course_sequence=sequence, message="Placement quiz generation isn't available in this agent configuration.",
            )
        generated = asyncio.run(quiz_generator.generate(request.sequence_label, sequence))
        return ConversationQuizResult(
            status=generated.status, sequence_label=request.sequence_label,
            course_sequence=sequence, quiz=generated.quiz, message=generated.message,
        )

    definitions = (
        ToolDefinition("search_courses", CourseQuery, roster_search),
        ToolDefinition("get_course_reviews", CourseIdentityQuery, reviews_lookup),
        ToolDefinition("search_curated_programs", ProgramSearchRequest, search_programs),
        ToolDefinition("get_curated_program", ProgramLookupRequest, get_program),
        ToolDefinition("map_requirement_progress", RequirementProgressRequest, map_requirement_progress),
        ToolDefinition("validate_plan", PlanValidationRequest, validate_plan),
        ToolDefinition("build_or_refine_plan", PlanAssemblyRequest, build_or_refine_plan),
        ToolDefinition("assess_placement", PlacementAssessmentRequest, assess_placement),
    )
    if quiz_generator is not None:
        definitions += (ToolDefinition("generate_placement_quiz", ConversationQuizRequest, generate_placement_quiz),)
    return definitions
