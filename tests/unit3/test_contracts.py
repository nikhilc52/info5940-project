import pytest
from pydantic import ValidationError

from aidvisor.agent.contracts import ConversationTurnRequest, ToolCallRequest


def test_turn_and_tool_requests_are_bounded_and_extra_fields_rejected():
    with pytest.raises(ValidationError):
        ConversationTurnRequest(message="x" * 8001)
    with pytest.raises(ValidationError):
        ToolCallRequest(name="get_courses", arguments={}, execute="print(1)")
