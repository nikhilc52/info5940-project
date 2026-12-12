"""Evidence-grounded placement quiz generation with hosted Ollama Cloud."""

from __future__ import annotations

import asyncio
import json
import re
from typing import Any

from pydantic import ValidationError

from aidvisor.planning.contracts import PlacementQuiz
from shared_contracts_and_public_data_foundations.course_models import CourseRecord

from .contracts import QuizGenerationResult
from .ollama_client import OllamaClient, OllamaError


def _parse_json_object(raw: str) -> dict[str, Any]:
    """Extract a JSON object if the model wraps it in harmless prose or fences."""
    decoder = json.JSONDecoder()
    for index, character in enumerate(raw):
        if character != "{":
            continue
        try:
            value, _ = decoder.raw_decode(raw[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value
    raise ValueError("quiz response did not contain a JSON object")


def _generation_schema() -> dict[str, Any]:
    """Make the generation-only rubric requirement explicit in the JSON schema."""
    schema = PlacementQuiz.model_json_schema()
    rubric = schema["properties"]["rubric"]
    if "anyOf" in rubric:
        schema["properties"]["rubric"] = next(
            (option for option in rubric["anyOf"] if option.get("type") != "null"),
            rubric,
        )
    required = list(schema.get("required", ()))
    if "rubric" not in required:
        required.append("rubric")
    schema["required"] = required
    return schema


def _citation_key(citation) -> tuple:
    return (
        citation.source_name,
        citation.url,
        citation.retrieved_at,
        citation.excerpt,
        citation.source_locator,
    )


class PlacementQuizGenerator:
    def __init__(self, model: OllamaClient):
        self._model = model

    async def generate(self, sequence_label: str, course_sequence: tuple[CourseRecord, ...]) -> QuizGenerationResult:
        if len(course_sequence) < 2:
            return QuizGenerationResult(
                status="insufficient_evidence",
                message="Add at least one prerequisite course followed by the target course; I need prerequisite-course content to ground the quiz.",
            )
        target_course = course_sequence[-1]
        prerequisite_courses = course_sequence[:-1]
        if not target_course.prerequisites:
            return QuizGenerationResult(
                status="insufficient_evidence",
                message="The target course has no prerequisite information in the roster, so I can't ground a prerequisite quiz.",
            )
        named_prerequisites = {
            " ".join(match.group(0).upper().split())
            for match in re.finditer(r"\b[A-Z]{2,6}\s+\d{4}[A-Z]?\b", target_course.prerequisites, re.IGNORECASE)
        }
        if named_prerequisites:
            prerequisite_courses = tuple(
                course for course in prerequisite_courses
                if course.course_code.upper() in named_prerequisites
            )
            if not prerequisite_courses:
                return QuizGenerationResult(
                    status="insufficient_evidence",
                    message="None of the listed prerequisite-course records matches the target course's stated prerequisites, so I didn't create a quiz.",
                )
        prerequisite_courses = tuple(
            course for course in prerequisite_courses
            if course.description and course.description.strip()
        )
        if not prerequisite_courses:
            return QuizGenerationResult(
                status="insufficient_evidence",
                message="The prerequisite course descriptions are unavailable, so I can't ground questions in their topics.",
            )
        citations = {_citation_key(course.citation) for course in prerequisite_courses}
        prerequisite_evidence = [{
            "course_code": course.course_code,
            "title": course.title,
            "description": course.description,
            "citation": course.citation.model_dump(mode="json"),
        } for course in prerequisite_courses]
        target_evidence = {
            "course_code": target_course.course_code,
            "prerequisites": target_course.prerequisites,
        }
        prompt = json.dumps({"task": (
                                 "Generate exactly 10 multiple-choice questions that assess the prerequisite knowledge a student needs before taking the target course. "
                                 "The target course's own description is intentionally excluded: do not quiz on the target course's topics, description, or facts about the target itself. "
                                 "Use the target course's prerequisites field only to identify which prerequisite knowledge is in scope. "
                                 "Use only supplied prerequisite-course records that are named in the target's prerequisite field when that field names course codes. "
                                 "Write questions from prerequisite-course descriptions only, and do not introduce topics absent from those descriptions or outside the target's stated prerequisites. "
                                 "Return one JSON object matching the supplied schema and no markdown or commentary. "
                                 "Copy each question's evidence citation object exactly from the supplied course records. "
                                 "Include the required rubric with exactly one item for every question; put each correct_choice_id "
                                 "inside its rubric item and do not add a separate answer_key field. Every rubric item must refer to "
                                 "an existing question and one of its choices. Use unique question and per-question choice IDs. "
                                 "Set meaningful score-band minimums that communicate preparation levels and explain what each threshold demonstrates. "
                                 "Use at least two score bands. The highest score band must recommend the target course, and its minimum must be above 0 so the target-readiness criterion is explicit. "
                                 "Score-band minimums must be unique, ascending, and start at 0; suggested_start_course must exactly "
                                 "match a supplied course_code. Preserve sequence_label exactly."
                             ),
                             "sequence_label": sequence_label,
                             "target_course": target_evidence,
                             "prerequisite_courses": prerequisite_evidence}, ensure_ascii=False)
        try:
            schema = _generation_schema()
            raw = await asyncio.wait_for(self._model.generate(prompt, timeout=30.0, schema=schema), timeout=30.0)
            quiz = PlacementQuiz.model_validate(_parse_json_object(raw))
            if quiz.sequence_label != sequence_label or quiz.rubric is None or any(
                _citation_key(citation) not in citations
                for question in quiz.questions
                for citation in question.evidence
            ):
                raise ValueError("unsupported evidence")
            codes = {c.course_code for c in course_sequence}
            if any(b.suggested_start_course not in codes for b in quiz.rubric.score_bands):
                raise ValueError("rubric target outside sequence")
            target_band = max(quiz.rubric.score_bands, key=lambda band: band.minimum_score)
            if target_band.suggested_start_course != target_course.course_code or target_band.minimum_score <= 0:
                raise ValueError("rubric does not define a positive target-course readiness threshold")
            return QuizGenerationResult(status="completed", quiz=quiz, message="Placement quiz is ready.")
        except asyncio.TimeoutError:
            return QuizGenerationResult(status="unavailable", message="Quiz generation exceeded its time budget; no partial quiz was created.")
        except OllamaError as exc:
            if exc.category == "malformed":
                return QuizGenerationResult(status="invalid", message="The hosted model returned an invalid quiz response; no partial quiz was created.")
            if exc.category == "timeout":
                return QuizGenerationResult(status="unavailable", message="Quiz generation exceeded its 30-second time budget; no partial quiz was created.")
            return QuizGenerationResult(status="unavailable", message="Hosted quiz generation could not be completed; no partial quiz was created.")
        except ValidationError:
            return QuizGenerationResult(status="invalid", message="The generated quiz did not match the required question and rubric structure; no partial quiz was created.")
        except (ValueError, TypeError):
            return QuizGenerationResult(status="invalid", message="The generated quiz did not match the supplied sequence evidence; no partial quiz was created.")
