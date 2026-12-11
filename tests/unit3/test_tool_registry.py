from pydantic import BaseModel, ConfigDict, Field
from hypothesis import given, settings, strategies as st
import pytest
from pydantic import ValidationError

from aidvisor.agent.contracts import ToolCallRequest
from aidvisor.agent.tool_registry import FixedToolRegistry, ToolDefinition


class Args(BaseModel):
    model_config = ConfigDict(extra="forbid")
    term: str = Field(pattern=r"^FA\d{2}$")


def test_valid_call_dispatches_only_after_validation():
    seen = []
    registry = FixedToolRegistry((ToolDefinition("lookup", Args, lambda arg: seen.append(arg.term) or {"ok": True}),))
    assert registry.dispatch(ToolCallRequest(name="lookup", arguments={"term": "FA26"})).status == "completed"
    assert seen == ["FA26"]
    assert registry.dispatch(ToolCallRequest(name="lookup", arguments={"term": "invalid"})).status == "rejected"
    assert len(seen) == 1


def test_numeric_only_name_fails_contract_validation():
    with pytest.raises(ValidationError):
        ToolCallRequest(name="7", arguments={"term": "FA26"})


@given(name=st.from_regex(r"[a-z][a-z0-9_]{0,79}", fullmatch=True).filter(lambda x: x != "lookup"))
@settings(max_examples=40, derandomize=True)
def test_valid_but_unregistered_names_are_never_dispatched(name):
    seen = []
    registry = FixedToolRegistry((ToolDefinition("lookup", Args, lambda arg: seen.append(arg)),))
    result = registry.dispatch(ToolCallRequest(name=name, arguments={"term": "FA26"}))
    assert result.status == "rejected"
    assert seen == []
