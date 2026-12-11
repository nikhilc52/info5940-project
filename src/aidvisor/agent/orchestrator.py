"""Deadline-aware turn routing that preserves completed typed tool results."""

from __future__ import annotations

import asyncio
import json
import time

from .contracts import ConversationTurnRequest, ConversationTurnResult, ToolCallRequest
from .ollama_client import OllamaClient, OllamaError
from .tool_registry import FixedToolRegistry


class ConversationOrchestrator:
    def __init__(self, model: OllamaClient, tools: FixedToolRegistry):
        self._model = model
        self._tools = tools

    async def run(self, request: ConversationTurnRequest) -> ConversationTurnResult:
        budget = 30.0 if request.operation == "quick_lookup" else 180.0
        deadline = time.monotonic() + budget
        prompt = json.dumps({
            "task": "Answer the student. Use only registered tools when current supported facts are needed.",
            "registered_tools": self._tools.names,
            "message": request.message,
            "relevant_context": request.context,
            "response_schema": {"response": "string", "tool_calls": [{"name": "registered_name", "arguments": {}}], "follow_up": "string or null"},
        }, ensure_ascii=False)
        try:
            raw = await asyncio.wait_for(self._model.generate(prompt, timeout=budget, schema={"type": "object"}), timeout=budget)
            proposed = json.loads(raw)
            if not isinstance(proposed, dict) or not isinstance(proposed.get("response"), str):
                raise ValueError
            calls = proposed.get("tool_calls", [])
            if not isinstance(calls, list) or len(calls) > 100:
                raise ValueError
            follow_up = proposed.get("follow_up")
            if follow_up:
                return ConversationTurnResult(status="follow_up", response=follow_up, follow_up=follow_up)
        except asyncio.TimeoutError:
            return ConversationTurnResult(status="unavailable", response="The request timed out. You can retry in a new turn.")
        except (OllamaError, ValueError, TypeError, json.JSONDecodeError):
            return ConversationTurnResult(status="unavailable", response="The local assistant is unavailable or returned an invalid response. You can retry in a new turn.")

        results = []
        partial = False
        for call in calls:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                partial = True
                break
            try:
                typed_call = ToolCallRequest.model_validate(call)
            except Exception:
                partial = True
                continue
            try:
                result = await asyncio.wait_for(asyncio.to_thread(self._tools.dispatch, typed_call), timeout=remaining)
            except asyncio.TimeoutError:
                partial = True
                break
            results.append(result)
            partial |= result.status != "completed"
        citations = tuple({(c.source_name, c.url, c.source_locator): c for r in results for c in r.citations}.values())
        response = proposed["response"]
        if results:
            remaining = deadline - time.monotonic()
            if remaining > 0:
                synthesis = json.dumps({
                    "task": "Answer using only the supplied typed tool results. Keep citations and uncertainty visible; do not infer missing facts.",
                    "student_message": request.message,
                    "tool_results": [r.model_dump(mode="json") for r in results],
                }, ensure_ascii=False)
                try:
                    final = json.loads(await asyncio.wait_for(
                        self._model.generate(synthesis, timeout=remaining, schema={"type": "object"}), timeout=remaining))
                    if isinstance(final, dict) and isinstance(final.get("response"), str):
                        response = final["response"]
                    else:
                        partial = True
                except (asyncio.TimeoutError, OllamaError, ValueError, TypeError):
                    partial = True
                    response = "Some supported information was retrieved, but the response could not be completed before the deadline."
            else:
                partial = True
                response = "Some supported information was retrieved, but the response could not be completed before the deadline."
        return ConversationTurnResult(
            status="partial" if partial else "completed", response=response,
            tool_results=tuple(results), citations=citations,
            uncertainty=("Some supported operations could not be completed before the request deadline.",) if partial else (),
        )
