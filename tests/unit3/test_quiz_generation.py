import asyncio
import json

from aidvisor.agent.quiz_generation import PlacementQuizGenerator


class Model:
    async def generate(self, prompt, *, timeout, schema=None):
        return json.dumps({"quiz_id": "q1", "sequence_label": "CS sequence", "questions": []})


def test_malformed_or_unbounded_packet_is_never_delivered():
    result = asyncio.run(PlacementQuizGenerator(Model()).generate("CS sequence", ()))
    assert result.status == "insufficient_evidence"
    assert result.quiz is None
