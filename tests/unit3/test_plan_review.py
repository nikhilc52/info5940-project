import asyncio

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
