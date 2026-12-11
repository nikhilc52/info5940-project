"""Evidence-grounded placement quiz generation over local Ollama."""

from __future__ import annotations

import asyncio
import json

from pydantic import ValidationError

from aidvisor.planning.contracts import PlacementQuiz
from shared_contracts_and_public_data_foundations.course_models import CourseRecord

from .contracts import QuizGenerationResult
from .ollama_client import OllamaClient, OllamaError


class PlacementQuizGenerator:
    def __init__(self, model: OllamaClient):
        self._model = model

    async def generate(self, sequence_label: str, course_sequence: tuple[CourseRecord, ...]) -> QuizGenerationResult:
        if not course_sequence:
            return QuizGenerationResult(status="insufficient_evidence", message="Course-sequence evidence is needed before a quiz can be generated.")
        citations = {c.model_dump_json() for course in course_sequence for c in (course.citation,)}
        evidence = [{"course_code": c.course_code, "title": c.title, "description": c.description,
                     "prerequisites": c.prerequisites, "citation": c.citation.model_dump(mode="json")} for c in course_sequence]
        prompt = json.dumps({"task": "Generate 10 to 15 multiple-choice questions grounded only in supplied course evidence, plus matching rubric and answer key.",
                             "sequence_label": sequence_label, "course_sequence": evidence}, ensure_ascii=False)
        try:
            raw = await asyncio.wait_for(self._model.generate(prompt, timeout=30.0, schema=PlacementQuiz.model_json_schema()), timeout=30.0)
            quiz = PlacementQuiz.model_validate_json(raw)
            if quiz.sequence_label != sequence_label or quiz.rubric is None or any(c.model_dump_json() not in citations for q in quiz.questions for c in q.evidence):
                raise ValueError("unsupported evidence")
            codes = {c.course_code for c in course_sequence}
            if any(b.suggested_start_course not in codes for b in quiz.rubric.score_bands):
                raise ValueError("rubric target outside sequence")
            return QuizGenerationResult(status="completed", quiz=quiz, message="Placement quiz is ready.")
        except asyncio.TimeoutError:
            return QuizGenerationResult(status="unavailable", message="Quiz generation exceeded its time budget; no partial quiz was created.")
        except (OllamaError, ValidationError, ValueError, TypeError):
            return QuizGenerationResult(status="invalid", message="A fully validated evidence-grounded quiz was unavailable; no partial quiz was created.")
