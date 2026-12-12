from string import ascii_lowercase, digits
from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field
from hypothesis import given, settings, strategies as st
import pytest
from pydantic import ValidationError

from aidvisor.agent.contracts import ToolCallRequest
from aidvisor.agent.tool_registry import FixedToolRegistry, ToolDefinition
from shared_contracts_and_public_data_foundations.contracts import IssueCode, SourceCitation, SourceIssue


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


def test_registry_rejects_duplicate_and_private_tool_names():
    definition = ToolDefinition("lookup", Args, lambda arg: None)
    with pytest.raises(ValueError, match="unique"):
        FixedToolRegistry((definition, definition))
    with pytest.raises(ValueError, match="public identifiers"):
        FixedToolRegistry((ToolDefinition("_private", Args, lambda arg: None),))


def test_dispatch_exception_is_sanitized_and_validation_lists_bounded_errors():
    registry = FixedToolRegistry((ToolDefinition("lookup", Args, lambda arg: (_ for _ in ()).throw(RuntimeError("secret"))),))
    failed = registry.dispatch(ToolCallRequest(name="lookup", arguments={"term": "FA26"}))
    assert failed.status == "unavailable"
    assert "secret" not in failed.message
    rejected = registry.dispatch(ToolCallRequest(name="lookup", arguments={"term": "invalid", "extra": 1}))
    assert rejected.status == "rejected"
    assert "term" in rejected.message and "extra" in rejected.message


def test_dispatch_collects_unique_nested_citations_and_issues():
    citation = SourceCitation(source_name="cornell_roster", url="https://classes.cornell.edu/browse/roster/FA26",
                              retrieved_at=datetime.now(timezone.utc))
    issue = SourceIssue(code=IssueCode.RECORD_MALFORMED, source_name="cornell_roster", message="Skipped record.")
    value = {"first": [citation, issue], "second": {"duplicate": citation}}
    registry = FixedToolRegistry((ToolDefinition("lookup", Args, lambda arg: value),))
    result = registry.dispatch(ToolCallRequest(name="lookup", arguments={"term": "FA26"}))
    assert result.status == "completed"
    assert result.citations == (citation,)
    assert result.issues == (issue,)


@given(name=st.tuples(
    st.sampled_from("abcdefghijkmnopqrstuvwxyz"),
    st.text(alphabet=ascii_lowercase + digits + "_", max_size=79),
).map(lambda parts: "".join(parts)))
@settings(max_examples=40, derandomize=True)
def test_valid_but_unregistered_names_are_never_dispatched(name):
    seen = []
    registry = FixedToolRegistry((ToolDefinition("lookup", Args, lambda arg: seen.append(arg)),))
    result = registry.dispatch(ToolCallRequest(name=name, arguments={"term": "FA26"}))
    assert result.status == "rejected"
    assert seen == []
