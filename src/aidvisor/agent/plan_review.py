"""Constrained advisory plan review; deterministic Unit 2 result is immutable."""

from __future__ import annotations

import asyncio
import json

from pydantic import ValidationError

from aidvisor.planning.contracts import AdvisoryPlanReviewResult, PlanValidationResult
from shared_contracts_and_public_data_foundations.contracts import SourceCitation

from .contracts import PlanReviewOutcome
from .ollama_client import OllamaClient, OllamaError


class PlanEvidenceReviewer:
    def __init__(self, model: OllamaClient):
        self._model = model

    async def review(self, plan: object, deterministic: PlanValidationResult,
                     evidence: tuple[SourceCitation, ...], remaining_seconds: float) -> PlanReviewOutcome:
        allowed = {c.model_dump_json() for c in evidence}
        prompt = json.dumps({"role": "advisory evidence review; no tools and no network",
                             "plan": plan, "deterministic_findings": deterministic.model_dump(mode="json"),
                             "relevant_evidence": [c.model_dump(mode="json") for c in evidence]}, default=str, ensure_ascii=False)
        timeout = min(30.0, remaining_seconds)
        try:
            if timeout <= 0:
                raise asyncio.TimeoutError
            raw = await asyncio.wait_for(self._model.generate(prompt, timeout=timeout, schema=AdvisoryPlanReviewResult.model_json_schema()), timeout=timeout)
            result = AdvisoryPlanReviewResult.model_validate_json(raw)
            if any(c.model_dump_json() not in allowed for f in result.findings for c in f.citations):
                raise ValueError("review used unsupplied evidence")
            return PlanReviewOutcome(deterministic=deterministic, review=result)
        except asyncio.TimeoutError:
            result = AdvisoryPlanReviewResult(status="unavailable", findings=())
        except (OllamaError, ValidationError, ValueError, TypeError):
            result = AdvisoryPlanReviewResult(status="inconclusive", findings=())
        return PlanReviewOutcome(deterministic=deterministic, review=result)
