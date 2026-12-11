"""Cornell Class Roster adapter with fixed endpoints and per-source pacing."""

import time
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Callable

import httpx
from pydantic import ValidationError

from ..contracts import Completeness, IssueCode, SourceCitation, SourceIssue, SourceResult, now_utc
from ..course_models import CourseRecord
from ..queries import CourseQuery

SOURCE = "cornell_roster"
API_URL = "https://classes.cornell.edu/api/2.0/search/classes.json"
ALLOWED_HOST = "classes.cornell.edu"
MAX_BODY_BYTES = 2_000_000
MAX_RECORDS = 500
MIN_INTERVAL_SECONDS = 1.0
_last_request = 0.0


def _remaining(deadline: float, monotonic: Callable[[], float]) -> float:
    return deadline - monotonic()


def _citation(query: CourseQuery, retrieved: datetime) -> SourceCitation:
    return SourceCitation(source_name=SOURCE,
        url=f"https://classes.cornell.edu/browse/roster/{query.term}", retrieved_at=retrieved)


def search_courses(query: CourseQuery, *, deadline: float,
                   client: httpx.Client | None = None,
                   monotonic: Callable[[], float] = time.monotonic,
                   sleep: Callable[[float], None] = time.sleep) -> SourceResult[tuple[CourseRecord, ...]]:
    global _last_request
    issues: list[SourceIssue] = []
    request_client = client or httpx.Client(verify=True, follow_redirects=False)
    for attempt in range(2):
        remaining = _remaining(deadline, monotonic)
        if remaining <= 0:
            issues.append(SourceIssue(code=IssueCode.DEADLINE_EXHAUSTED, source_name=SOURCE,
                                      message="Lookup deadline expired before roster request.", severity="error"))
            return SourceResult(data=(), issues=tuple(issues), completeness=Completeness.UNAVAILABLE)
        wait = max(0.0, MIN_INTERVAL_SECONDS - (monotonic() - _last_request))
        if wait:
            if wait >= remaining:
                issues.append(SourceIssue(code=IssueCode.DEADLINE_EXHAUSTED, source_name=SOURCE,
                                          message="Roster pacing wait exceeds remaining lookup budget.", severity="error"))
                return SourceResult(data=(), issues=tuple(issues), completeness=Completeness.UNAVAILABLE)
            sleep(wait)
        remaining = _remaining(deadline, monotonic)
        if remaining <= 0:
            continue
        try:
            response = request_client.get(API_URL, params={"roster": query.term, "subject": query.subject},
                timeout=min(10.0, remaining), follow_redirects=False)
            _last_request = monotonic()
        except httpx.HTTPError:
            if attempt == 0 and _remaining(deadline, monotonic) > 0:
                continue
            issues.append(SourceIssue(code=IssueCode.SOURCE_UNAVAILABLE, source_name=SOURCE,
                                      message="Roster request failed after the permitted attempt."))
            return SourceResult(data=(), issues=tuple(issues), completeness=Completeness.UNAVAILABLE)
        if response.status_code == 429 or response.status_code >= 500:
            if attempt == 0:
                delay = _retry_after(response.headers.get("Retry-After")) if response.status_code == 429 else 0.0
                if delay < _remaining(deadline, monotonic):
                    sleep(delay)
                    continue
            issues.append(SourceIssue(code=IssueCode.SOURCE_UNAVAILABLE, source_name=SOURCE,
                                      message=f"Roster returned retryable HTTP {response.status_code}; retry budget exhausted."))
            return SourceResult(data=(), issues=tuple(issues), completeness=Completeness.UNAVAILABLE)
        if response.status_code >= 400:
            return SourceResult(data=(), issues=(SourceIssue(code=IssueCode.SOURCE_UNAVAILABLE,
                source_name=SOURCE, message=f"Roster returned HTTP {response.status_code}."),),
                completeness=Completeness.UNAVAILABLE)
        if len(response.content) > MAX_BODY_BYTES:
            return SourceResult(data=(), issues=(SourceIssue(code=IssueCode.RESPONSE_INVALID, source_name=SOURCE,
                message="Roster response exceeded the 2 MB processing limit.", severity="error"),),
                completeness=Completeness.UNAVAILABLE)
        try:
            payload = response.json()
            raw_records = payload["data"]["classes"]
            if payload.get("status") != "success" or not isinstance(raw_records, list) or len(raw_records) > MAX_RECORDS:
                raise ValueError("unexpected roster response envelope or record count")
        except (ValueError, KeyError, TypeError):
            return SourceResult(data=(), issues=(SourceIssue(code=IssueCode.RESPONSE_INVALID, source_name=SOURCE,
                message="Roster response did not match the approved response envelope.", severity="error"),),
                completeness=Completeness.UNAVAILABLE)
        retrieved = now_utc()
        citation = _citation(query, retrieved)
        courses: list[CourseRecord] = []
        for index, raw in enumerate(raw_records):
            try:
                if not isinstance(raw, dict):
                    raise ValueError("record is not an object")
                subject, number = str(raw["subject"]).upper(), str(raw["catalogNbr"])
                groups = raw.get("enrollGroups") or []
                credits_values = [float(g["unitsMaximum"]) for g in groups if isinstance(g, dict) and g.get("unitsMaximum") is not None]
                course = CourseRecord(subject=subject, number=number, title=raw.get("titleLong") or raw.get("title") or "",
                    description=raw.get("description") or None, prerequisites=raw.get("catalogPrereq") or None,
                    credits=max(credits_values) if credits_values else None, term=query.term, citation=citation)
                number_matches = query.number is None or course.number.casefold() == query.number.casefold()
                keyword_matches = query.keyword is None or query.keyword.casefold() in (course.title + " " + (course.description or "")).casefold()
                if number_matches and keyword_matches:
                    courses.append(course)
            except (KeyError, TypeError, ValueError, ValidationError):
                issues.append(SourceIssue(code=IssueCode.RECORD_MALFORMED, source_name=SOURCE,
                    message="Roster record was omitted because required fields failed validation.", record_locator=str(index)))
        completeness = (Completeness.UNAVAILABLE if issues and not courses else
                        Completeness.PARTIAL if issues else Completeness.COMPLETE)
        return SourceResult(data=tuple(courses[:query.max_results]), citations=(citation,), issues=tuple(issues), completeness=completeness)
    issues.append(SourceIssue(code=IssueCode.DEADLINE_EXHAUSTED, source_name=SOURCE,
                              message="Lookup deadline expired during retry handling.", severity="error"))
    return SourceResult(data=(), issues=tuple(issues), completeness=Completeness.UNAVAILABLE)


def _retry_after(value: str | None) -> float:
    if value is None:
        return 0.0
    try:
        return max(float(value), 0.0)
    except ValueError:
        try:
            return max((parsedate_to_datetime(value) - now_utc()).total_seconds(), 0.0)
        except (TypeError, ValueError, OverflowError):
            return 0.0
