import asyncio
import json

from aidvisor.agent.plan_review import PlanEvidenceReviewer
from aidvisor.planning.contracts import PlanValidationResult


class Model:
    async def generate(self, prompt, *, timeout, schema=None):
        return '{"status":"invalid","findings":[]}'


def test_invalid_advisory_output_cannot_change_deterministic_result():
    deterministic = PlanValidationResult(status="passed", findings=(), checked_course_count=0, citations=())
    result = asyncio.run(PlanEvidenceReviewer(Model()).review({}, deterministic, (), 10))
    assert result.deterministic is deterministic
    assert result.review.status == "inconclusive"


def test_valid_review_is_returned_within_remaining_budget():
    class ValidModel:
        async def generate(self, prompt, *, timeout, schema=None):
            return json.dumps({"status": "completed", "findings": []})

    deterministic = PlanValidationResult(status="passed", findings=(), checked_course_count=0, citations=())
    result = asyncio.run(PlanEvidenceReviewer(ValidModel()).review({}, deterministic, (), 5))
    assert result.review.status == "completed"
    assert result.deterministic is deterministic


def test_expired_budget_returns_unavailable_without_calling_model():
    deterministic = PlanValidationResult(status="passed", findings=(), checked_course_count=0, citations=())
    result = asyncio.run(PlanEvidenceReviewer(Model()).review({}, deterministic, (), 0))
    assert result.review.status == "unavailable"
