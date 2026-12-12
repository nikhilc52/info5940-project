"""CU Reviews read-only POST routes. A 404 means review data is unavailable."""

import time
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Callable

import httpx
from pydantic import ValidationError

from ..contracts import Completeness, IssueCode, SourceCitation, SourceIssue, SourceResult, now_utc
from ..queries import CourseIdentityQuery
from ..review_models import CourseReviewIdentity, ReviewRecord

SOURCE = "cu_reviews"
IDENTITY_URL = "https://www.cureviews.org/api/courses/get-by-info"
REVIEWS_URL = "https://www.cureviews.org/api/courses/get-reviews"
_last_request = 0.0
MIN_INTERVAL_SECONDS = 1.0
MAX_BODY_BYTES = 2_000_000
MAX_REVIEWS = 500


def _post(url: str, body: dict, client: httpx.Client, deadline: float,
          monotonic: Callable[[], float], sleep: Callable[[float], None]) -> httpx.Response:
    global _last_request
    for attempt in range(2):
        remaining = deadline - monotonic()
        if remaining <= 0:
            raise TimeoutError("lookup deadline exhausted")
        wait = max(0.0, MIN_INTERVAL_SECONDS - (monotonic() - _last_request))
        if wait >= remaining:
            raise TimeoutError("source pacing exceeds lookup deadline")
        if wait:
            sleep(wait)
        remaining = deadline - monotonic()
        if remaining <= 0:
            raise TimeoutError("lookup deadline exhausted during source pacing")
        try:
            response = client.post(url, json=body, timeout=min(10.0, remaining), follow_redirects=False)
            _last_request = monotonic()
        except httpx.HTTPError:
            if attempt == 0 and deadline - monotonic() > 0:
                continue
            raise
        if response.status_code == 429 or response.status_code >= 500:
            if attempt == 0 and deadline - monotonic() > 0:
                delay = _retry_after(response.headers.get("Retry-After")) if response.status_code == 429 else 0
                if delay < deadline - monotonic():
                    sleep(delay)
                    continue
        return response
    raise httpx.HTTPError("retry budget exhausted")


def get_reviews(query: CourseIdentityQuery, *, deadline: float,
                client: httpx.Client | None = None,
                monotonic: Callable[[], float] = time.monotonic,
                sleep: Callable[[float], None] = time.sleep) -> SourceResult[tuple[ReviewRecord, ...]]:
    http = client or httpx.Client(verify=True, follow_redirects=False)
    try:
        identity_response = _post(IDENTITY_URL, {"subject": query.subject, "number": query.number}, http, deadline, monotonic, sleep)
        if identity_response.status_code == 404:
            return _unavailable("CU Reviews returned 404 while resolving the course. Cornell course existence must be determined by the Class Roster.")
        identity_response.raise_for_status()
        _check_size(identity_response)
        identity_payload = identity_response.json()
        course_data = identity_payload["result"]
        if not isinstance(course_data, dict):
            raise ValueError("invalid course identity")
        # Current CU Reviews returns a Mongo course document with `_id`; accept
        # the prior `courseId` envelope alias for compatibility with fixtures/older responses.
        course_id = course_data.get("courseId") or course_data.get("_id")
        if not isinstance(course_id, (str, int)) or len(str(course_id)) > 100:
            raise ValueError("invalid course id")
        retrieved = now_utc()
        course_page_url = f"https://www.cureviews.org/course/{query.subject}/{query.number}"
        identity_citation = SourceCitation(source_name=SOURCE, url=course_page_url, retrieved_at=retrieved)
        identity = CourseReviewIdentity(course_id=str(course_id), subject=query.subject, number=query.number, citation=identity_citation)
        review_response = _post(REVIEWS_URL, {"courseId": identity.course_id}, http, deadline, monotonic, sleep)
        if review_response.status_code == 404:
            return _unavailable("CU Reviews returned 404 while retrieving reviews. Cornell course existence must be determined by the Class Roster.")
        review_response.raise_for_status()
        _check_size(review_response)
        review_payload = review_response.json()
        raw_reviews = review_payload["result"]
        if not isinstance(raw_reviews, list) or len(raw_reviews) > MAX_REVIEWS:
            raise ValueError("invalid review collection")
    except (httpx.HTTPError, TimeoutError):
        return _unavailable("CU Reviews could not be retrieved within the approved request and retry policy.")
    except (ValueError, KeyError, TypeError):
        return _unavailable("CU Reviews response did not match the approved response contract.", IssueCode.RESPONSE_INVALID)
    citations = [identity_citation]
    reviews: list[ReviewRecord] = []
    issues: list[SourceIssue] = []
    review_citation = SourceCitation(source_name=SOURCE, url=course_page_url, retrieved_at=now_utc())
    citations.append(review_citation)
    for i, raw in enumerate(raw_reviews):
        try:
            if not isinstance(raw, dict):
                raise ValueError
            # Current CU Reviews review documents store their prose as `text`;
            # retain older aliases so existing response variants still parse.
            text = raw.get("text") or raw.get("reviewText") or raw.get("review") or ""
            if not isinstance(text, str) or len(text) > 4000:
                raise ValueError("review text exceeds bounds or is not text")
            reviews.append(ReviewRecord(review_id=str(raw["id"])[:100] if raw.get("id") is not None else None,
                course_id=identity.course_id, text=text,
                rating=_number(raw.get("rating")), difficulty=_number(raw.get("difficulty")),
                workload=_number(raw.get("workload")), citation=review_citation))
        except (ValueError, TypeError, ValidationError):
            issues.append(SourceIssue(code=IssueCode.RECORD_MALFORMED, source_name=SOURCE,
                message="Review record was omitted because it failed validation.", record_locator=str(i)))
    completeness = (Completeness.UNAVAILABLE if issues and not reviews else
                    Completeness.PARTIAL if issues else Completeness.COMPLETE)
    return SourceResult(data=tuple(reviews), citations=tuple(citations), issues=tuple(issues), completeness=completeness)


def _number(value):
    return None if value is None else float(value)


def _check_size(response: httpx.Response) -> None:
    if len(response.content) > MAX_BODY_BYTES:
        raise ValueError("response body exceeds limit")


def _retry_after(value: str | None) -> float:
    try:
        return max(float(value or 0), 0)
    except ValueError:
        try:
            return max((parsedate_to_datetime(value) - now_utc()).total_seconds(), 0.0) if value else 0.0
        except (TypeError, ValueError, OverflowError):
            return 0.0


def _unavailable(message: str, code: IssueCode = IssueCode.SOURCE_UNAVAILABLE) -> SourceResult[tuple[ReviewRecord, ...]]:
    return SourceResult(data=(), issues=(SourceIssue(code=code, source_name=SOURCE,
        message=message, severity="error"),), completeness=Completeness.UNAVAILABLE)
