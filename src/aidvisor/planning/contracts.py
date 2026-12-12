"""Bounded contracts for deterministic planning and review analysis."""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from shared_contracts_and_public_data_foundations.catalog_models import (
    CatalogCoverageReport,
    ProgramRequirementRecord,
)
from shared_contracts_and_public_data_foundations.contracts import (
    SourceCitation,
    SourceIssue,
)
from shared_contracts_and_public_data_foundations.course_models import CourseRecord
from shared_contracts_and_public_data_foundations.review_models import ReviewRecord


def normalize_course_code(value: str) -> str:
    """Normalize a bounded course identifier without inferring equivalence."""
    normalized = " ".join(value.upper().split())
    if not re.fullmatch(r"[A-Z]{2,6} [A-Z0-9]{1,8}", normalized):
        raise ValueError("course code must be a subject and catalog number")
    return normalized


def _course_code(value: str) -> str:
    return normalize_course_code(value)


class PlanningModel(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", str_strip_whitespace=True)


class StructuredRequirementRule(PlanningModel):
    """An explicit structured rule; prose is never parsed into this type."""

    program_id: str = Field(min_length=1, max_length=120)
    group_id: str = Field(min_length=1, max_length=160)
    course_codes: tuple[str, ...] = Field(min_length=1, max_length=100)
    minimum_count: int = Field(default=1, ge=1, le=100)
    citation: SourceCitation

    @field_validator("course_codes")
    @classmethod
    def normalize_codes(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        normalized = tuple(_course_code(value) for value in values)
        if len(set(normalized)) != len(normalized):
            raise ValueError("course_codes must be unique")
        return normalized

    @model_validator(mode="after")
    def minimum_within_options(self) -> StructuredRequirementRule:
        if self.minimum_count > len(self.course_codes):
            raise ValueError("minimum_count cannot exceed the available course codes")
        return self


class RequirementMappingProposal(PlanningModel):
    """Unverified semantic proposal supplied by the orchestration layer."""

    program_id: str = Field(min_length=1, max_length=120)
    group_id: str = Field(min_length=1, max_length=160)
    course_codes: tuple[str, ...] = Field(min_length=1, max_length=100)
    explanation: str = Field(min_length=1, max_length=1000)
    evidence: tuple[SourceCitation, ...] = Field(default=(), max_length=20)

    @field_validator("course_codes")
    @classmethod
    def normalize_codes(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        return tuple(dict.fromkeys(_course_code(value) for value in values))


class ConfirmedRequirementMapping(PlanningModel):
    program_id: str = Field(min_length=1, max_length=120)
    group_id: str = Field(min_length=1, max_length=160)
    course_codes: tuple[str, ...] = Field(min_length=1, max_length=100)
    confirmed_by: Literal["user", "advisor"]
    reason: str = Field(min_length=1, max_length=500)

    @field_validator("course_codes")
    @classmethod
    def normalize_codes(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        return tuple(dict.fromkeys(_course_code(value) for value in values))


class RequirementMappingRequest(PlanningModel):
    selected_program_ids: tuple[str, ...] = Field(min_length=1, max_length=20)
    program_records: tuple[ProgramRequirementRecord, ...] = Field(default=(), max_length=20)
    completed_course_codes: tuple[str, ...] = Field(default=(), max_length=200)
    proposed_course_codes: tuple[str, ...] = Field(default=(), max_length=200)
    course_records: tuple[CourseRecord, ...] = Field(default=(), max_length=500)
    structured_rules: tuple[StructuredRequirementRule, ...] = Field(default=(), max_length=500)
    confirmed_mappings: tuple[ConfirmedRequirementMapping, ...] = Field(default=(), max_length=500)
    advisory_proposals: tuple[RequirementMappingProposal, ...] = Field(default=(), max_length=500)
    coverage_report: CatalogCoverageReport | None = None

    @field_validator("completed_course_codes", "proposed_course_codes")
    @classmethod
    def normalize_course_lists(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        return tuple(dict.fromkeys(_course_code(value) for value in values))

    @field_validator("selected_program_ids")
    @classmethod
    def unique_programs(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        if len(set(values)) != len(values):
            raise ValueError("selected_program_ids must be unique")
        return values

    @model_validator(mode="after")
    def unique_mapping_rules(self) -> RequirementMappingRequest:
        rule_keys = [(item.program_id, item.group_id) for item in self.structured_rules]
        confirmation_keys = [(item.program_id, item.group_id) for item in self.confirmed_mappings]
        if len(set(rule_keys)) != len(rule_keys):
            raise ValueError("structured requirement rules must be unique per program/group")
        if len(set(confirmation_keys)) != len(confirmation_keys):
            raise ValueError("confirmed mappings must be unique per program/group")
        if set(rule_keys) & set(confirmation_keys):
            raise ValueError("a program/group cannot have both a structured rule and a separate confirmation")
        return self


class RequirementGroupMapping(PlanningModel):
    program_id: str
    group_id: str
    status: Literal["satisfied", "remaining", "uncertain", "unrepresented"]
    matched_course_codes: tuple[str, ...] = Field(default=(), max_length=100)
    required_course_codes: tuple[str, ...] = Field(default=(), max_length=100)
    matching_basis: Literal["structured", "user_confirmed", "none"]
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=100)
    note: str = Field(default="", max_length=500)


class RequirementMappingFinding(PlanningModel):
    code: Literal[
        "program_missing",
        "catalog_incomplete",
        "rule_missing",
        "mapping_unverified",
        "course_unmatched",
    ]
    message: str = Field(min_length=1, max_length=500)
    program_id: str | None = Field(default=None, max_length=120)
    group_id: str | None = Field(default=None, max_length=160)
    course_code: str | None = Field(default=None, max_length=20)
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=20)


class RequirementMappingResult(PlanningModel):
    groups: tuple[RequirementGroupMapping, ...] = Field(default=(), max_length=2000)
    advisory_proposals: tuple[RequirementMappingProposal, ...] = Field(default=(), max_length=500)
    findings: tuple[RequirementMappingFinding, ...] = Field(default=(), max_length=2000)
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=1000)
    coverage_complete: bool


class PlannedCourse(PlanningModel):
    course_code: str = Field(min_length=1, max_length=20)
    semester_index: int = Field(ge=1, le=8)
    term: str | None = Field(default=None, pattern=r"^(FA|WI|SP|SU)\d{2}$", description="The term of the attached roster record for roster-confirmed offerings.")
    record: CourseRecord | None = Field(default=None, description="For roster_confirmed offerings, include the exact CourseRecord returned by search_courses for this term.")
    provenance: Literal["roster_confirmed", "user_proposed", "assumed"] = Field(
        description="Use roster_confirmed for automatically generated plan offerings and include a matching record. Use assumed/user_proposed only when explicitly requested and supported by the corresponding basis."
    )
    assumption_citation: SourceCitation | None = Field(default=None, description="Required basis citation for assumed offerings; do not invent or omit it.")

    @field_validator("course_code")
    @classmethod
    def normalize_code(cls, value: str) -> str:
        return _course_code(value)

    @model_validator(mode="after")
    def record_matches_code(self) -> PlannedCourse:
        if self.record and self.record.course_code != self.course_code:
            raise ValueError("course record does not match course_code")
        if self.provenance == "roster_confirmed" and self.record is None:
            raise ValueError("roster_confirmed courses require a CourseRecord")
        if self.provenance == "roster_confirmed" and self.record and self.term != self.record.term:
            raise ValueError("roster-confirmed course term must match its roster record")
        if self.provenance == "assumed" and self.assumption_citation is None:
            raise ValueError("assumed offerings require a cited basis")
        return self


class PrerequisiteRule(PlanningModel):
    course_code: str = Field(min_length=1, max_length=20)
    required_course_codes: tuple[str, ...] = Field(default=(), max_length=50)
    required_any_course_codes: tuple[str, ...] = Field(default=(), max_length=50)
    citation: SourceCitation

    @field_validator("course_code")
    @classmethod
    def normalize_course(cls, value: str) -> str:
        return _course_code(value)

    @field_validator("required_course_codes", "required_any_course_codes")
    @classmethod
    def normalize_requirements(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        return tuple(dict.fromkeys(_course_code(value) for value in values))

    @model_validator(mode="after")
    def has_explicit_prerequisite(self) -> PrerequisiteRule:
        if not self.required_course_codes and not self.required_any_course_codes:
            raise ValueError("a prerequisite rule must require at least one course")
        return self


class ForbiddenOverlapRule(PlanningModel):
    rule_id: str = Field(min_length=1, max_length=160)
    course_codes: tuple[str, ...] = Field(min_length=2, max_length=50)
    scope: Literal["same_semester", "same_plan"]
    citation: SourceCitation

    @field_validator("course_codes")
    @classmethod
    def normalize_courses(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        normalized = tuple(dict.fromkeys(_course_code(value) for value in values))
        if len(normalized) < 2:
            raise ValueError("an overlap rule must contain at least two unique courses")
        return normalized


class PlanValidationRequest(PlanningModel):
    courses: tuple[PlannedCourse, ...] = Field(
        max_length=200,
        description="Proposed semester courses. For generated plans, every offering must be roster_confirmed with its exact course record and matching term; do not substitute assumed courses when roster evidence is missing.",
    )
    completed_course_codes: tuple[str, ...] = Field(default=(), max_length=200)
    selected_program_ids: tuple[str, ...] = Field(default=(), max_length=20)
    prerequisite_rules: tuple[PrerequisiteRule, ...] = Field(default=(), max_length=500)
    overlap_rules: tuple[ForbiddenOverlapRule, ...] = Field(default=(), max_length=500)
    requirement_rules: tuple[StructuredRequirementRule, ...] = Field(default=(), max_length=500)
    coverage_report: CatalogCoverageReport | None = None
    partial_horizon: bool = False

    @field_validator("completed_course_codes")
    @classmethod
    def normalize_completed(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        return tuple(dict.fromkeys(_course_code(value) for value in values))


class PlanValidationFinding(PlanningModel):
    code: Literal[
        "prerequisite_violation",
        "prerequisite_unknown",
        "forbidden_overlap",
        "requirement_unmet",
        "course_unverified",
        "unknown_offering",
        "duplicate_course",
        "catalog_incomplete",
        "requirement_rules_missing",
    ]
    severity: Literal["violation", "indeterminate", "information"]
    message: str = Field(min_length=1, max_length=500)
    course_codes: tuple[str, ...] = Field(default=(), max_length=50)
    semester_indices: tuple[int, ...] = Field(default=(), max_length=8)
    program_id: str | None = Field(default=None, max_length=120)
    group_id: str | None = Field(default=None, max_length=160)
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=50)


class PlanValidationResult(PlanningModel):
    status: Literal["passed", "failed", "indeterminate"]
    findings: tuple[PlanValidationFinding, ...] = Field(default=(), max_length=2000)
    checked_course_count: int = Field(ge=0, le=200)
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=1000)

    @model_validator(mode="after")
    def status_matches_findings(self) -> PlanValidationResult:
        has_violation = any(item.severity == "violation" for item in self.findings)
        has_unknown = any(item.severity == "indeterminate" for item in self.findings)
        expected = "failed" if has_violation else "indeterminate" if has_unknown else "passed"
        if self.status != expected:
            raise ValueError(f"validation status must be {expected} for the supplied findings")
        return self


class AdvisoryPlanReviewFinding(PlanningModel):
    code: Literal["possible_semantic_mismatch", "unsupported_claim", "evidence_gap"]
    message: str = Field(min_length=1, max_length=1000)
    course_codes: tuple[str, ...] = Field(default=(), max_length=50)
    program_id: str | None = Field(default=None, max_length=120)
    group_id: str | None = Field(default=None, max_length=160)
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=20)
    uncertainty: bool = False

    @model_validator(mode="after")
    def grounded_or_uncertain(self) -> AdvisoryPlanReviewFinding:
        if not self.citations and not self.uncertainty:
            raise ValueError("advisory findings need supplied evidence or explicit uncertainty")
        return self


class AdvisoryPlanReviewResult(PlanningModel):
    status: Literal["completed", "inconclusive", "unavailable"]
    findings: tuple[AdvisoryPlanReviewFinding, ...] = Field(default=(), max_length=100)
    advisory: Literal[True] = True


class CourseOption(PlanningModel):
    """A plan alternative with deterministic comparison evidence."""

    option_id: str = Field(min_length=1, max_length=160)
    courses: tuple[PlannedCourse, ...] = Field(min_length=1, max_length=200)
    satisfied_requirement_keys: tuple[str, ...] = Field(default=(), max_length=500)
    met_hard_constraint_keys: tuple[str, ...] = Field(default=(), max_length=500)
    preferences: tuple[str, ...] = Field(default=(), max_length=100)
    validation: PlanValidationResult


class PlanAssemblyRequest(PlanningModel):
    validation: PlanValidationRequest
    mapping: RequirementMappingRequest | None = None
    requested_semesters: int = Field(ge=1, le=8)
    feasible_semesters: int = Field(default=8, ge=1, le=8)
    refinement_remove: tuple[str, ...] = Field(default=(), max_length=50)
    refinement_add: tuple[PlannedCourse, ...] = Field(default=(), max_length=50)

    @field_validator("refinement_remove")
    @classmethod
    def normalize_removed(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        return tuple(dict.fromkeys(_course_code(value) for value in values))


class PlanningResult(PlanningModel):
    status: Literal["complete", "partial", "indeterminate"]
    courses: tuple[PlannedCourse, ...] = Field(default=(), max_length=200)
    validation: PlanValidationResult
    mapping: RequirementMappingResult | None = None
    requested_semesters: int = Field(ge=1, le=8)
    covered_semesters: int = Field(ge=0, le=8)
    unprocessed_semesters: tuple[int, ...] = Field(default=(), max_length=8)
    rationale: tuple[str, ...] = Field(default=(), max_length=100)
    issues: tuple[SourceIssue, ...] = Field(default=(), max_length=500)


class ReviewSentimentRequest(PlanningModel):
    reviews: tuple[ReviewRecord, ...] = Field(max_length=2000)


class ReviewSentimentResult(PlanningModel):
    sentiment: Literal["negative", "mixed/neutral", "positive"] | None
    usable_review_count: int = Field(ge=0, le=2000)
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=2000)
    insufficient_data: bool

    @model_validator(mode="after")
    def data_flag_matches_count(self) -> ReviewSentimentResult:
        if self.insufficient_data != (self.usable_review_count == 0):
            raise ValueError("insufficient_data must match the usable review count")
        if self.insufficient_data != (self.sentiment is None):
            raise ValueError("sentiment must be absent only when data is insufficient")
        return self


class AnswerChoice(PlanningModel):
    choice_id: str = Field(min_length=1, max_length=20)
    text: str = Field(min_length=1, max_length=500)


class PlacementQuestion(PlanningModel):
    question_id: str = Field(min_length=1, max_length=40)
    prompt: str = Field(min_length=1, max_length=1500)
    choices: tuple[AnswerChoice, ...] = Field(min_length=2, max_length=6)
    learning_objective: str = Field(min_length=1, max_length=300)
    evidence: tuple[SourceCitation, ...] = Field(min_length=1, max_length=10)

    @model_validator(mode="after")
    def choice_ids_unique(self) -> PlacementQuestion:
        ids = [choice.choice_id for choice in self.choices]
        if len(set(ids)) != len(ids):
            raise ValueError("choice ids must be unique within a question")
        return self


class PlacementRubricItem(PlanningModel):
    question_id: str = Field(min_length=1, max_length=40)
    correct_choice_id: str = Field(min_length=1, max_length=20)
    weight: float = Field(default=1.0, gt=0, le=10)


class PlacementScoreBand(PlanningModel):
    minimum_score: float = Field(ge=0, le=1)
    suggested_start_course: str = Field(min_length=1, max_length=20)
    rationale: str = Field(min_length=1, max_length=1000)

    @field_validator("suggested_start_course")
    @classmethod
    def normalize_course(cls, value: str) -> str:
        return _course_code(value)


class PlacementRubric(PlanningModel):
    rubric_id: str = Field(min_length=1, max_length=100)
    items: tuple[PlacementRubricItem, ...] = Field(min_length=10, max_length=15)
    score_bands: tuple[PlacementScoreBand, ...] = Field(min_length=1, max_length=8)

    @model_validator(mode="after")
    def validate_thresholds(self) -> PlacementRubric:
        thresholds = [band.minimum_score for band in self.score_bands]
        if thresholds[0] != 0 or thresholds != sorted(set(thresholds)):
            raise ValueError("score bands must have unique ascending thresholds beginning at zero")
        if len({item.question_id for item in self.items}) != len(self.items):
            raise ValueError("rubric must define exactly one item per question")
        return self


class PlacementQuiz(PlanningModel):
    quiz_id: str = Field(min_length=1, max_length=100)
    sequence_label: str = Field(min_length=1, max_length=200)
    questions: tuple[PlacementQuestion, ...] = Field(min_length=10, max_length=15)
    rubric: PlacementRubric | None = None

    @model_validator(mode="after")
    def rubric_matches_questions(self) -> PlacementQuiz:
        question_ids = {question.question_id for question in self.questions}
        if len(question_ids) != len(self.questions):
            raise ValueError("question ids must be unique within a quiz")
        if self.rubric:
            rubric_ids = {item.question_id for item in self.rubric.items}
            if rubric_ids != question_ids:
                raise ValueError("rubric items must match the quiz questions")
            choices = {question.question_id: {choice.choice_id for choice in question.choices} for question in self.questions}
            if any(item.correct_choice_id not in choices[item.question_id] for item in self.rubric.items):
                raise ValueError("rubric answer key must refer to an offered choice")
        return self


class PlacementAnswer(PlanningModel):
    question_id: str = Field(min_length=1, max_length=40)
    selected_choice_id: str = Field(min_length=1, max_length=20)


class PlacementAssessmentRequest(PlanningModel):
    """Unit 3 supplies its generated quiz and matching rubric with answers."""

    quiz: PlacementQuiz
    answers: tuple[PlacementAnswer, ...] = Field(default=(), max_length=15)
    course_sequence: tuple[CourseRecord, ...] = Field(default=(), max_length=30)


class PlacementAssessmentResult(PlanningModel):
    status: Literal["suggested", "unresolved"]
    suggested_start_course: str | None = Field(default=None, max_length=20)
    score: float | None = Field(default=None, ge=0, le=1)
    rationale: str = Field(min_length=1, max_length=1500)
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=100)
    issues: tuple[str, ...] = Field(default=(), max_length=50)
    informational_only: Literal[True] = True

    @field_validator("suggested_start_course")
    @classmethod
    def normalize_suggested_course(cls, value: str | None) -> str | None:
        return _course_code(value) if value else value

    @model_validator(mode="after")
    def suggested_status_has_course(self) -> PlacementAssessmentResult:
        if self.status == "suggested" and (self.suggested_start_course is None or self.score is None):
            raise ValueError("suggested results require a course and score")
        if self.status == "unresolved" and self.suggested_start_course is not None:
            raise ValueError("unresolved results cannot suggest a starting course")
        return self
