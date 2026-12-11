import asyncio
import json

from aidvisor.agent.contracts import ConversationTurnRequest
from aidvisor.agent.orchestrator import ConversationOrchestrator
from aidvisor.agent.tool_registry import FixedToolRegistry


class Model:
    async def generate(self, prompt, *, timeout, schema=None):
        return json.dumps({"response": "The lookup is incomplete.", "tool_calls": [
            {"name": "missing", "arguments": {}}
        ], "follow_up": None})


def test_unknown_tool_is_reported_and_turn_remains_partial():
    result = asyncio.run(ConversationOrchestrator(Model(), FixedToolRegistry()).run(
        ConversationTurnRequest(message="Find current course information.")))
    assert result.status == "partial"
    assert result.tool_results[0].status == "rejected"
    assert "incomplete" in result.response
