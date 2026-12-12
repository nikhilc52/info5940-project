import json
from pathlib import Path

import httpx
import pytest
import respx

from shared_contracts_and_public_data_foundations.contracts import Completeness
from shared_contracts_and_public_data_foundations.queries import CourseQuery
from shared_contracts_and_public_data_foundations.sources.cornell_roster import API_URL, search_courses
from shared_contracts_and_public_data_foundations.sources import cornell_roster

FIXTURE = json.loads((Path(__file__).parents[1] / "fixtures/public_sources/roster.json").read_text())


@pytest.fixture(autouse=True)
def reset_roster_pacing():
    cornell_roster._last_request = 0.0


@pytest.mark.parametrize(("header", "expected"), [(None, 0.0), ("-3", 0.0), ("nonsense", 0.0)])
def test_retry_after_invalid_or_missing_value_is_zero(header, expected):
    assert cornell_roster._retry_after(header) == expected


@respx.mock
def test_roster_keeps_valid_records_and_reports_malformed_ones():
    respx.get(API_URL).mock(return_value=httpx.Response(200, json=FIXTURE))
    result = search_courses(CourseQuery(term="FA26", subject="INFO"), deadline=10**12,
        monotonic=lambda: 1.0, sleep=lambda _: None)
    assert [item.course_code for item in result.data] == ["INFO 1200"]
    assert result.completeness == Completeness.PARTIAL
    assert result.issues


def test_expired_deadline_does_not_make_request():
    result = search_courses(CourseQuery(term="FA26", subject="INFO"), deadline=0, monotonic=lambda: 1)
    assert result.completeness == Completeness.UNAVAILABLE


@respx.mock
def test_transient_server_failure_gets_at_most_one_retry():
    route = respx.get(API_URL).mock(side_effect=[httpx.Response(503), httpx.Response(200, json={"status": "success", "data": {"classes": []}})])
    result = search_courses(CourseQuery(term="FA26", subject="INFO"), deadline=10**12,
        monotonic=lambda: 1.0, sleep=lambda _: None)
    assert route.call_count == 2
    assert result.completeness == Completeness.COMPLETE


@respx.mock
def test_non_retryable_client_error_is_not_retried():
    route = respx.get(API_URL).mock(return_value=httpx.Response(400))
    result = search_courses(CourseQuery(term="FA26", subject="INFO"), deadline=10**12,
        monotonic=lambda: 1.0, sleep=lambda _: None)
    assert route.call_count == 1
    assert result.completeness == Completeness.UNAVAILABLE


@respx.mock
def test_successful_empty_roster_response_is_complete():
    respx.get(API_URL).mock(return_value=httpx.Response(200, json={"status": "success", "data": {"classes": []}}))
    result = search_courses(CourseQuery(term="FA26", subject="INFO"), deadline=10**12,
        monotonic=lambda: 1.0, sleep=lambda _: None)
    assert result.data == ()
    assert result.completeness == Completeness.COMPLETE


@respx.mock
def test_oversized_response_is_rejected_before_parsing():
    respx.get(API_URL).mock(return_value=httpx.Response(200, content=b"x" * 2_000_001))
    result = search_courses(CourseQuery(term="FA26", subject="INFO"), deadline=10**12,
        monotonic=lambda: 1.0, sleep=lambda _: None)
    assert result.completeness == Completeness.UNAVAILABLE
    assert "2 MB" in result.issues[0].message


@pytest.mark.parametrize("payload", [{}, {"status": "error", "data": {"classes": []}},
                                      {"status": "success", "data": {"classes": "bad"}}])
@respx.mock
def test_invalid_envelopes_are_reported(payload):
    respx.get(API_URL).mock(return_value=httpx.Response(200, json=payload))
    result = search_courses(CourseQuery(term="FA26", subject="INFO"), deadline=10**12,
                            monotonic=lambda: 1.0, sleep=lambda _: None)
    assert result.completeness == Completeness.UNAVAILABLE
    assert result.issues[0].code.value == "response_invalid"


@respx.mock
def test_retryable_failure_after_budget_returns_unavailable():
    route = respx.get(API_URL).mock(return_value=httpx.Response(503))
    result = search_courses(CourseQuery(term="FA26", subject="INFO"), deadline=10**12,
                            monotonic=lambda: 1.0, sleep=lambda _: None)
    assert route.call_count == 2
    assert result.completeness == Completeness.UNAVAILABLE
