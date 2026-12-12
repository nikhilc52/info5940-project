"""Fixed in-process tool allowlist with typed validation before dispatch."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from pydantic import BaseModel, ValidationError
from shared_contracts_and_public_data_foundations.contracts import SourceCitation, SourceIssue

from .contracts import ToolCallRequest, ToolCallResult


def _source_metadata(value: Any) -> tuple[tuple[SourceCitation, ...], tuple[SourceIssue, ...]]:
    """Collect unique provenance nested inside typed tool result envelopes."""
    citations: dict[tuple[str, str, str | None], SourceCitation] = {}
    issues: dict[tuple[str, str, str | None, str], SourceIssue] = {}
    visited: set[int] = set()

    def visit(item: Any) -> None:
        if item is None or isinstance(item, (str, bytes, int, float, bool)):
            return
        if isinstance(item, SourceCitation):
            citations.setdefault((item.source_name, item.url, item.source_locator), item)
            return
        if isinstance(item, SourceIssue):
            issues.setdefault((item.source_name, item.code.value, item.record_locator, item.message), item)
            return
        identity = id(item)
        if identity in visited:
            return
        visited.add(identity)
        if isinstance(item, BaseModel):
            for field_name in type(item).model_fields:
                visit(getattr(item, field_name))
        elif isinstance(item, dict):
            for nested in item.values():
                visit(nested)
        elif isinstance(item, (tuple, list, set)):
            for nested in item:
                visit(nested)

    visit(value)
    return tuple(citations.values()), tuple(issues.values())


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    request_model: type[BaseModel]
    dispatch: Callable[[BaseModel], Any]


class FixedToolRegistry:
    def __init__(self, definitions: tuple[ToolDefinition, ...] = ()):
        mapping = {item.name: item for item in definitions}
        if len(mapping) != len(definitions):
            raise ValueError("tool names must be unique")
        if any(not item.name.isidentifier() or item.name.startswith("_") for item in definitions):
            raise ValueError("tool names must be stable public identifiers")
        self._definitions = mapping

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(sorted(self._definitions))

    @property
    def schemas(self) -> tuple[dict[str, Any], ...]:
        """Argument schemas supplied to the model for valid fixed-tool calls."""
        return tuple(
            {
                "name": name,
                "arguments_schema": self._definitions[name].request_model.model_json_schema(),
            }
            for name in sorted(self._definitions)
        )

    def dispatch(self, request: ToolCallRequest) -> ToolCallResult:
        definition = self._definitions.get(request.name)
        if definition is None:
            return ToolCallResult(name=request.name, status="rejected", message="Unknown tool.")
        try:
            typed = definition.request_model.model_validate(request.arguments)
        except ValidationError as exc:
            errors = exc.errors(include_input=False, include_context=False)
            details = "; ".join(
                f"{'.'.join(str(part) for part in error['loc']) or 'arguments'}: {error['msg']}"
                for error in errors[:6]
            )
            if request.name == "build_or_refine_plan" and "assumed offerings require a cited basis" in details:
                details += "; for a generated plan, use roster_confirmed courses with matching CourseRecord and term, or ask the student for the starting term"
            return ToolCallResult(
                name=request.name,
                status="rejected",
                message=f"Tool arguments are invalid: {details}"[:500],
            )
        try:
            result = definition.dispatch(typed)
        except Exception as exc:
            # Keep diagnostics content-free: expose only the exception class, never its message.
            return ToolCallResult(
                name=request.name,
                status="unavailable",
                message=f"Tool could not be completed ({type(exc).__name__}).",
            )
        citations, issues = _source_metadata(result)
        return ToolCallResult(name=request.name, status="completed", data=result, citations=citations, issues=issues)
