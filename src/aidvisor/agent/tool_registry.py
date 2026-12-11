"""Fixed in-process tool allowlist with typed validation before dispatch."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from pydantic import BaseModel, ValidationError

from .contracts import ToolCallRequest, ToolCallResult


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

    def dispatch(self, request: ToolCallRequest) -> ToolCallResult:
        definition = self._definitions.get(request.name)
        if definition is None:
            return ToolCallResult(name=request.name, status="rejected", message="Unknown tool.")
        try:
            typed = definition.request_model.model_validate(request.arguments)
        except ValidationError:
            return ToolCallResult(name=request.name, status="rejected", message="Tool arguments are invalid.")
        try:
            result = definition.dispatch(typed)
        except Exception:
            return ToolCallResult(name=request.name, status="unavailable", message="Tool could not be completed.")
        citations = tuple(getattr(result, "citations", ()))
        issues = tuple(getattr(result, "issues", ()))
        return ToolCallResult(name=request.name, status="completed", data=result, citations=citations, issues=issues)
