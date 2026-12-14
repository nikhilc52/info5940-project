"""Deadline-aware turn routing that preserves completed typed tool results."""

from __future__ import annotations

import asyncio
import json
import re
import time
from collections.abc import Callable

from aidvisor.planning.contracts import PlanningResult
from pydantic import ValidationError

from .contracts import CoursePlanWorkflowState, ConversationTurnRequest, ConversationTurnResult, ToolCallRequest
from .ollama_client import OllamaClient, OllamaError
from .tool_registry import FixedToolRegistry


ACADEMIC_ADVISING_URL = "https://undergrad.cornell.edu/students/advising/college-academic-advising"

_TERM_NAMES = {"FA": "Fall", "WI": "Winter", "SP": "Spring", "SU": "Summer"}


def _tool_progress(call: ToolCallRequest) -> str:
    """Describe a fixed tool without exposing free-form model arguments."""
    arguments = call.arguments
    term = arguments.get("term")
    term_label = f"{_TERM_NAMES[term[:2]]} 20{term[2:]}" if isinstance(term, str) and re.fullmatch(r"(?:FA|WI|SP|SU)\d{2}", term) else None
    subject = arguments.get("subject")
    number = arguments.get("number")
    code = (
        f"{subject.upper()} {number}"
        if isinstance(subject, str) and re.fullmatch(r"[A-Za-z]{2,6}", subject)
        and isinstance(number, str) and re.fullmatch(r"\d{4}[A-Za-z]?", number)
        else None
    )
    if call.name == "search_courses":
        if code and term_label:
            return f"Searching for {code} in {term_label}…"
        if term_label:
            return f"Searching courses in {term_label}…"
        return "Searching the course roster…"
    if call.name == "get_course_reviews":
        return f"Getting reviews for {code}…" if code else "Getting course reviews…"
    return {
        "search_curated_programs": "Checking the Cornell program catalog…",
        "get_curated_program": "Reading program requirements…",
        "map_requirement_progress": "Comparing courses with program requirements…",
        "validate_plan": "Checking plan requirements…",
        "build_or_refine_plan": "Building your course plan…",
        "assess_placement": "Scoring your placement answers…",
        "generate_placement_quiz": "Preparing your placement quiz…",
    }.get(call.name, "Checking available information…")


def _requires_advising_handoff(message: str) -> bool:
    """Recognize requests the fixed public-data tools cannot decide or perform."""
    return any(re.search(pattern, message, re.IGNORECASE) for pattern in (
        r"\bsyllab(?:us|i)\b",
        r"\bdegree audit\b",
        r"\bofficial(?:ly)?\b.{0,80}\b(?:eligib(?:le|ility)|approv(?:e|al|ed)|degree|graduat(?:e|ion)|major|minor|exception|waiv(?:e|er))\b",
        r"\b(?:approve|approval|exception|waiv(?:e|er)|substitut(?:e|ion))\b.{0,80}\b(?:course|credit|requirement|major|minor|graduat(?:e|ion))\b",
        r"\b(?:enroll|register)\s+(?:me|us)\b",
        r"\b(?:open|available)\s+seats?\b|\b(?:live|real[- ]time|current)\s+seat\s+availability\b",
    ))


def _parse_json_object(raw: str) -> dict:
    """Parse a JSON object even when the model adds surrounding prose or fences."""
    decoder = json.JSONDecoder()
    for index, character in enumerate(raw):
        if character != "{":
            continue
        try:
            value, _ = decoder.raw_decode(raw[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value
    raise ValueError("no JSON object in model response")


class ConversationOrchestrator:
    def __init__(self, model: OllamaClient, tools: FixedToolRegistry):
        self._model = model
        self._tools = tools

    @staticmethod
    def _course_lookup_fallback(message: str, results) -> str | None:
        """Render completed roster records if the optional LLM synthesis times out."""
        roster_results = [item for item in results if item.name == "search_courses"]
        if not roster_results:
            return None
        match = re.search(r"\b(\d{1,2})\b", message)
        count = min(max(int(match.group(1)), 1), 10) if match else 3
        courses = []
        for result in roster_results:
            source_result = result.data
            records = getattr(source_result, "data", ())
            if isinstance(records, (tuple, list)):
                courses.extend(records)
        if not courses:
            return None
        prerequisite_question = ConversationOrchestrator._asks_course_prerequisites(message)
        lines = [] if prerequisite_question else ["Here are the course roster results:"]
        for course in courses[:count]:
            if prerequisite_question:
                details = [f"{course.course_code} — {course.title}."]
                if course.description:
                    description = " ".join(course.description.split())
                    details.append(f"The course description says: {description}")
                if course.prerequisites:
                    prerequisites = " ".join(course.prerequisites.split())
                    details.append(f"The roster lists these prerequisites: {prerequisites}")
                else:
                    details.append("The roster does not list explicit prerequisites.")
                lines.append(" ".join(details))
                continue
            line = f"- {course.course_code} — {course.title}"
            if course.credits is not None:
                line += f" ({course.credits:g} credits)"
            lines.append(line)
            if course.description:
                description = " ".join(course.description.split())
                lines.append(f"  Description: {description}")
            if course.prerequisites:
                prerequisites = " ".join(course.prerequisites.split())
                lines.append(f"  Prerequisites: {prerequisites}")
        return "\n".join(lines)

    @staticmethod
    def _asks_course_prerequisites(message: str) -> bool:
        return bool(re.search(
            r"\b(?:pre[- ]?req(?:uisite)?s?|prereq(?:uisite)?s?|before\s+(?:taking|enrolling))\b",
            message,
            re.IGNORECASE,
        ))

    @staticmethod
    def _planning_result_fallback(plan: PlanningResult, workflow_state: CoursePlanWorkflowState) -> str:
        """Render a typed plan when the model's final narration violates its contract."""
        program = workflow_state.program_query or workflow_state.program_id or "the selected program"
        lines = [
            f"I assembled a {plan.requested_semesters}-semester draft for {program}. "
            f"Plan status: {plan.status}; deterministic validation: {plan.validation.status}.",
        ]
        if workflow_state.term:
            lines.append(f"Requested start term: {workflow_state.term}.")
        if plan.courses:
            for semester in range(1, plan.requested_semesters + 1):
                courses = [item for item in plan.courses if item.semester_index == semester]
                if not courses:
                    continue
                lines.append(f"Semester {semester}:")
                for course in courses:
                    title = course.record.title if course.record else ""
                    label = f" — {title}" if title else ""
                    roster_term = f" (roster record: {course.term})" if course.term else ""
                    lines.append(f"- {course.course_code}{label}{roster_term}")
        else:
            lines.append("The planning tool returned no course placements.")
        if plan.validation.status != "indeterminate" and plan.validation.findings:
            lines.append("Validation notes:")
            lines.extend(f"- {item.severity.title()}: {item.message}" for item in plan.validation.findings[:12])
            if len(plan.validation.findings) > 12:
                lines.append(f"- {len(plan.validation.findings) - 12} additional findings are listed in the plan details.")
        lines.append(
            "This is a draft only. Indeterminate validation means prerequisites or program coverage could not be fully confirmed."
        )
        return "\n".join(lines)[:8000]

    async def run(
        self,
        request: ConversationTurnRequest,
        *,
        on_progress: Callable[[str, str], None] | None = None,
    ) -> ConversationTurnResult:
        if _requires_advising_handoff(request.message):
            return ConversationTurnResult(
                status="completed",
                response=(
                    "I can't verify or perform that request with this app's approved sources and tools. "
                    "For an official answer, use [Cornell College Academic Advising]"
                    f"({ACADEMIC_ADVISING_URL})."
                ),
            )

        def report(event: str, detail: str) -> None:
            if on_progress is not None:
                on_progress(event, detail)

        budget = {
            "quick_lookup": 30.0,
            "placement_quiz": 90.0,
            "full_plan": 180.0,
        }[request.operation]
        deadline = time.monotonic() + budget
        report("status", "Finding relevant course and program sources…")
        response_schema = {
            "type": "object",
            "required": ["response", "tool_calls", "follow_up"],
            "additionalProperties": False,
            "properties": {
                "response": {"type": "string"},
                "tool_calls": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["name", "arguments"],
                        "additionalProperties": False,
                        "properties": {
                            "name": {"type": "string"},
                            "arguments": {"type": "object"},
                        },
                    },
                },
                "follow_up": {"type": ["string", "null"]},
            },
        }
        if request.operation == "full_plan":
            try:
                return await self._run_full_plan(request, deadline, response_schema, report)
            except Exception as exc:
                # Keep unexpected planner failures visible without exposing prompt or model content.
                return ConversationTurnResult(
                    status="unavailable",
                    response=(
                        "The planning operation stopped unexpectedly "
                        f"({type(exc).__name__}). The conversation is still available; continue in a new turn."
                    ),
                )
        prompt = json.dumps({
            "task": (
                "Answer the student. Use only registered tools when current supported facts are needed. "
                "For other out-of-scope requests, state the limitation and direct the student to "
                f"Cornell College Academic Advising at {ACADEMIC_ADVISING_URL}. "
                "For placement quiz requests, call generate_placement_quiz only after you have an exact sequence label, "
                "Cornell roster term, and explicit ordered course codes, with prerequisite course(s) first and the target course last. "
                "If any are missing, ask one focused follow-up instead of guessing. Do not claim a quiz is ready unless the tool succeeds. "
                "For each tool call, use exactly the provided arguments schema; do not add extra fields. "
                "Return only one JSON object matching response_schema. Do not include analysis, markdown, or text before or after it."
            ),
            "registered_tools": self._tools.schemas,
            "message": request.message,
            "relevant_context": request.context,
            "response_schema": response_schema,
        }, ensure_ascii=False)
        try:
            raw = await asyncio.wait_for(self._model.generate(prompt, timeout=budget, schema=response_schema), timeout=budget)
            proposed = _parse_json_object(raw)
            if not isinstance(proposed, dict) or not isinstance(proposed.get("response"), str):
                raise ValueError
            calls = proposed.get("tool_calls", [])
            if not isinstance(calls, list):
                raise ValueError
            follow_up = proposed.get("follow_up")
            if follow_up:
                return ConversationTurnResult(status="follow_up", response=follow_up, follow_up=follow_up)
        except asyncio.TimeoutError:
            return ConversationTurnResult(status="unavailable", response="The request timed out. You can retry in a new turn.")
        except OllamaError as exc:
            detail = f" Provider detail: {exc.provider_detail}" if exc.provider_detail else ""
            if exc.category == "timeout":
                message = "Ollama Cloud did not respond before the time limit. You can retry in a new turn."
            elif exc.category == "unavailable":
                message = "The hosted model service could not be reached. Check the network connection, then retry."
            elif exc.category == "unauthorized":
                message = "The hosted model could not authenticate. Check the server's Ollama API key configuration."
            elif exc.category == "model_unavailable":
                message = "The selected hosted model is unavailable. Check the model configuration, then retry."
            elif exc.category == "rate_limited":
                message = "Ollama Cloud is temporarily rate limiting requests. Wait briefly, then retry."
            elif exc.category == "usage_credits_required":
                message = "The Ollama Cloud account needs usage credits or a subscription before it can process requests. See [Ollama plans](https://ollama.com/plans)."
            elif exc.category == "request_rejected":
                message = "Ollama Cloud rejected the request. Check the model request configuration."
            elif exc.category == "service_error":
                message = "Ollama Cloud could not complete the request. Retry later."
            else:
                message = "The hosted model returned an invalid response. You can retry in a new turn."
            message += detail
            return ConversationTurnResult(status="unavailable", response=message)
        except (ValueError, TypeError, json.JSONDecodeError):
            return ConversationTurnResult(status="unavailable", response="The hosted model returned an invalid response. You can retry in a new turn.")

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
            report("tool_started", typed_call.name)
            report("status", _tool_progress(typed_call))
            try:
                result = await asyncio.wait_for(asyncio.to_thread(self._tools.dispatch, typed_call), timeout=remaining)
            except asyncio.TimeoutError:
                report("tool_failed", typed_call.name)
                partial = True
                break
            results.append(result)
            payload_status = getattr(result.data, "status", "completed")
            partial |= result.status != "completed" or payload_status != "completed"
            report("tool_completed" if result.status == "completed" and payload_status == "completed" else "tool_failed", typed_call.name)
        citations = tuple({(c.source_name, c.url, c.source_locator): c for r in results for c in r.citations}.values())
        response = proposed["response"]
        if results:
            quiz_results = [item for item in results if item.name == "generate_placement_quiz"]
            if quiz_results:
                quiz_result = quiz_results[-1]
                quiz_packet = quiz_result.data
                if quiz_result.status != "completed":
                    response = quiz_result.message or "I couldn't prepare a placement quiz from that request."
                elif getattr(quiz_packet, "status", None) == "completed" and getattr(quiz_packet, "quiz", None) is not None:
                    response = "Your validated placement quiz is ready below. Answer the questions, then submit them for an informational placement result."
                else:
                    response = getattr(quiz_packet, "message", None) or "I couldn't prepare a validated placement quiz from the available course evidence."
            if not quiz_results:
                simple_course_lookup = len(results) == 1 and results[0].name == "search_courses"
                needs_course_interpretation = simple_course_lookup and self._asks_course_prerequisites(request.message)
                course_response = (
                    self._course_lookup_fallback(request.message, results)
                    if simple_course_lookup and not needs_course_interpretation else None
                )
                remaining = deadline - time.monotonic()
                if course_response is not None:
                    response = course_response
                elif remaining > 0:
                    report("status", "Putting the course information together…")
                    synthesis = json.dumps({
                        "task": "Answer the student's question directly in natural language using only the supplied typed tool results; do not dump raw roster records. For course prerequisite questions, interpret the course description and explicit prerequisites together to explain the course and prior preparation. Treat only the prerequisites field as an explicit requirement; do not infer mandatory prerequisites from the description. If the prerequisites field is empty, say the roster does not list them. Do not include inline source labels, bracketed source tokens, or source URLs; the UI presents clickable citations and source issues below the answer. Keep uncertainty visible and do not infer missing facts.",
                        "student_message": request.message,
                        "tool_results": [r.model_dump(mode="json") for r in results],
                    }, ensure_ascii=False)
                    try:
                        final_raw = await asyncio.wait_for(
                            self._model.generate(synthesis, timeout=remaining, schema=response_schema), timeout=remaining)
                        final = _parse_json_object(final_raw)
                        if isinstance(final, dict) and isinstance(final.get("response"), str):
                            response = final["response"]
                        else:
                            partial = True
                            response = self._course_lookup_fallback(request.message, results) or "Some supported information was retrieved, but the response could not be completed before the deadline."
                    except (asyncio.TimeoutError, OllamaError, ValueError, TypeError):
                        response = self._course_lookup_fallback(request.message, results)
                        if response is None:
                            partial = True
                            response = "Some supported information was retrieved, but the response could not be completed before the deadline."
                else:
                    response = self._course_lookup_fallback(request.message, results)
                    if response is None:
                        partial = True
                        response = "Some supported information was retrieved, but the response could not be completed before the deadline."
        return ConversationTurnResult(
            status="partial" if partial else "completed", response=response,
            tool_results=tuple(results), citations=citations,
            uncertainty=("Some supported operations could not be completed; review the tool details below.",) if partial else (),
        )

    async def _run_full_plan(self, request, deadline, response_schema, report):
        """Iteratively use retrieved evidence to build a plan within one bounded turn."""
        plan_schema = {
            **response_schema,
            "required": [*response_schema["required"], "workflow_state"],
            "properties": {
                **response_schema["properties"],
                "workflow_state": CoursePlanWorkflowState.model_json_schema(),
            },
        }
        workflow_state = None
        base_prompt = {
            "task": (
                "You are handling a continuing course-plan request. Use conversation_history and any active workflow context; "
                "short confirmations such as 'Let's do it' continue the existing plan and are not a new general question. "
                "Ask one focused follow-up only when a required input is genuinely missing. Preserve user-reported completed or transfer-credit courses as completed inputs, without claiming Cornell has verified external credit. "
                "A starting roster term is required before selecting course offerings; ask for it if the user has not supplied one. "
                "Use fixed tools iteratively: inspect tool results, then call the next needed tool using the returned program/course evidence. "
                "Do not say a plan is being built unless you make the required tool calls. The build_or_refine_plan tool assembles and validates caller-supplied course candidates; it does not invent course offerings. "
                "Retrieve program requirements and search_courses records for every planned offering in the requested term. In generated plans, every validation.courses entry must use provenance roster_confirmed and include the exact matching CourseRecord and term. Never use assumed or user_proposed offerings in a generated plan; if an offering cannot be confirmed, search another supported course or explain the gap. "
                "Only then call build_or_refine_plan with the full required typed request. "
                "After the tool returns, summarize the actual plan, cite only supplied evidence through the UI's citation section, distinguish confirmed from uncertain requirement coverage, and label assumptions. "
                "Maintain workflow_state on every response by merging new facts with its prior value: capture the selected program/college, horizon, completed courses, user-reported transfer credits, term, preferences, and missing inputs. "
                "Set status to collecting while asking follow-ups, ready while gathering evidence/constructing, and generated only after build_or_refine_plan returns an actual plan. Do not claim the plan completes the major or is officially approved. "
                "Use only registered tools and their exact argument schemas. Return one JSON object matching response_schema, with workflow_state and a focused follow_up if input is needed. No markdown or commentary outside the JSON object."
            ),
            "registered_tools": self._tools.schemas,
            "message": request.message,
            "relevant_context": request.context,
            "response_schema": plan_schema,
            "tool_results": [],
            "workflow_state": request.context.get("course_plan_state"),
        }
        results = []
        seen_calls: set[str] = set()
        partial = False

        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                response = "I couldn't finish the course plan before the planning time limit. The conversation and any retrieved evidence are still available; ask me to continue the plan."
                return self._plan_result(response, results, partial or bool(results))
            prompt = json.dumps(base_prompt, ensure_ascii=False)
            try:
                raw = await asyncio.wait_for(
                    self._model.generate(prompt, timeout=remaining, schema=plan_schema), timeout=remaining
                )
            except asyncio.TimeoutError:
                response = "Ollama Cloud did not respond before the planning time limit. You can continue the plan in a new turn."
                return self._plan_result(response, results, bool(results))
            except OllamaError as exc:
                detail = f" Provider detail: {exc.provider_detail}" if exc.provider_detail else ""
                if exc.category == "malformed":
                    response = "Ollama Cloud returned a malformed response envelope (the message content field was missing or not text)."
                elif exc.category == "timeout":
                    response = "Ollama Cloud did not respond before the planning time limit."
                elif exc.category == "request_rejected":
                    response = "Ollama Cloud rejected the planning request."
                else:
                    response = "The hosted model service could not complete this planning request."
                return self._plan_result(response + detail, results, bool(results))

            try:
                proposed = _parse_json_object(raw)
            except (ValueError, TypeError, json.JSONDecodeError):
                response = "Gemma's planning reply did not contain a parseable JSON object matching the required response format. No response content was logged."
                return self._plan_result(response, results, bool(results))
            if not isinstance(proposed.get("tool_calls"), list):
                response = "Gemma's planning JSON has a missing or non-list `tool_calls` field. No response content was logged."
                return self._plan_result(response, results, bool(results))
            try:
                calls = [ToolCallRequest.model_validate(call) for call in proposed["tool_calls"]]
            except ValidationError as exc:
                errors = exc.errors(include_input=False, include_context=False)
                details = "; ".join(
                    f"tool_calls.{'.'.join(str(part) for part in error['loc'])}: {error['msg']}"
                    for error in errors[:5]
                )[:350]
                response = f"Gemma's planning JSON has invalid `tool_calls` entries: {details}. No rejected values or response content were logged."
                return self._plan_result(response, results, bool(results))
            try:
                workflow_state = CoursePlanWorkflowState.model_validate(proposed.get("workflow_state"))
            except ValidationError as exc:
                errors = exc.errors(include_input=False, include_context=False)
                details = "; ".join(
                    f"{'.'.join(str(part) for part in error['loc']) or 'workflow_state'}: {error['msg']}"
                    for error in errors[:5]
                )[:350]
                response = f"Gemma's planning JSON has invalid `workflow_state` fields: {details}. No rejected values or response content were logged."
                return self._plan_result(response, results, bool(results))
            if proposed.get("follow_up") is not None and not isinstance(proposed.get("follow_up"), str):
                response = "Gemma's planning JSON has a non-text `follow_up` field. No response content was logged."
                return self._plan_result(response, results, bool(results))

            follow_up = proposed.get("follow_up")
            if follow_up:
                return ConversationTurnResult(
                    status="follow_up", response=follow_up, follow_up=follow_up,
                    tool_results=tuple(results), citations=self._citations(results), workflow_state=workflow_state,
                )
            if not calls:
                plan_results = [item.data for item in results if isinstance(item.data, PlanningResult)]
                has_plan_result = bool(plan_results)
                model_response = proposed.get("response")
                if (not isinstance(model_response, str) or not model_response.strip()) and plan_results:
                    plan = plan_results[-1]
                    workflow_state = workflow_state.model_copy(
                        update={"status": "generated" if plan.status == "complete" else "ready"}
                    )
                    return ConversationTurnResult(
                        status="partial", response=self._planning_result_fallback(plan, workflow_state),
                        tool_results=tuple(results), citations=self._citations(results),
                        uncertainty=(
                            "Gemma's final response was malformed; this summary uses only the typed plan result.",
                            "Review the deterministic validation findings before relying on the draft.",
                        ), workflow_state=workflow_state,
                    )
                if not isinstance(model_response, str) or not model_response.strip():
                    response = "Gemma's planning JSON is missing a text `response` field. No response content was logged."
                    return self._plan_result(response, results, bool(results))
                rejected_plan = any(
                    item.name == "build_or_refine_plan" and item.status == "rejected"
                    and item.message and "assumed offerings require a cited basis" in item.message
                    for item in results
                )
                if rejected_plan and not has_plan_result:
                    workflow_state = workflow_state.model_copy(update={"status": "collecting" if not workflow_state.term else "ready"})
                    response = (
                        "I couldn't verify the proposed courses because no starting roster term was provided. Which semester should the four-semester plan start in?"
                        if not workflow_state.term else
                        f"Some proposed courses were not confirmed in the {workflow_state.term} roster, so I didn't build a plan from them. Ask me to continue and I'll replace them with roster-confirmed offerings or explain which requirements lack evidence."
                    )
                    return ConversationTurnResult(
                        status="partial", response=response, tool_results=tuple(results),
                        citations=self._citations(results), uncertainty=("The rejected plan was not assembled.",),
                        workflow_state=workflow_state,
                    )
                if workflow_state.status == "generated" and not has_plan_result:
                    workflow_state = workflow_state.model_copy(update={"status": "ready"})
                    return ConversationTurnResult(
                        status="partial" if results else "unavailable",
                        response="I haven't received a typed plan result yet, so I can't say the plan is ready. Ask me to continue and I'll finish the evidence and validation steps.",
                        tool_results=tuple(results), citations=self._citations(results),
                        uncertainty=("No completed plan result was returned.",), workflow_state=workflow_state,
                    )
                return ConversationTurnResult(
                    status="partial" if partial else "completed", response=model_response,
                    tool_results=tuple(results), citations=self._citations(results),
                    uncertainty=("Some planning operations could not be completed; review the tool details below.",) if partial else (),
                    workflow_state=workflow_state,
                )

            for typed_call in calls:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    partial = True
                    break
                fingerprint = json.dumps({"name": typed_call.name, "arguments": typed_call.arguments}, sort_keys=True, ensure_ascii=False)
                if fingerprint in seen_calls:
                    partial = True
                    continue
                seen_calls.add(fingerprint)
                report("tool_started", typed_call.name)
                report("status", _tool_progress(typed_call))
                try:
                    result = await asyncio.wait_for(
                        asyncio.to_thread(self._tools.dispatch, typed_call), timeout=remaining
                    )
                except asyncio.TimeoutError:
                    report("tool_failed", typed_call.name)
                    partial = True
                    break
                results.append(result)
                payload_status = getattr(result.data, "status", "completed")
                partial |= result.status != "completed" or payload_status not in {"completed", "complete"}
                report("tool_completed" if result.status == "completed" and payload_status in {"completed", "complete"} else "tool_failed", typed_call.name)

            base_prompt["tool_results"] = [item.model_dump(mode="json") for item in results]
            base_prompt["workflow_state"] = workflow_state.model_dump(mode="json") if workflow_state else None
            report("status", "Reviewing the retrieved results and choosing the next step…")
            if partial:
                rejected_plan = any(
                    item.name == "build_or_refine_plan" and item.status == "rejected"
                    and item.message and "assumed offerings require a cited basis" in item.message
                    for item in results
                )
                base_prompt["planning_note"] = (
                    "The plan request was rejected because assumed offerings lacked a basis citation. Do not retry with assumed or user_proposed courses. Retrieve matching roster-confirmed CourseRecord evidence for each scheduled course and include its term; if the term is unknown, ask the student."
                    if rejected_plan else
                    "Some tool calls were rejected, unavailable, or incomplete. Use successful returned evidence, repair invalid calls if possible, and disclose any unresolved limits. Do not repeat identical tool calls."
                )
            else:
                base_prompt.pop("planning_note", None)

    @staticmethod
    def _citations(results):
        return tuple({(citation.source_name, citation.url, citation.source_locator): citation for result in results for citation in result.citations}.values())

    @classmethod
    def _plan_result(cls, response, results, partial):
        return ConversationTurnResult(
            status="partial" if results else "unavailable", response=response,
            tool_results=tuple(results), citations=cls._citations(results),
            uncertainty=("Some planning operations could not be completed; review the tool details below.",) if partial else (),
        )
