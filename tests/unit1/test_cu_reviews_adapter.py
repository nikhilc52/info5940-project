import httpx
import pytest
import respx

from shared_contracts_and_public_data_foundations.contracts import Completeness
from shared_contracts_and_public_data_foundations.queries import CourseIdentityQuery
from shared_contracts_and_public_data_foundations.sources.cu_reviews import IDENTITY_URL, REVIEWS_URL, get_reviews
from shared_contracts_and_public_data_foundations.sources import cu_reviews


@pytest.fixture(autouse=True)
def reset_cu_reviews_pacing():
    cu_reviews._last_request = 0.0


@respx.mock
def test_reviews_use_two_sequential_read_routes_and_mark_text_untrusted():
    respx.post(IDENTITY_URL).mock(return_value=httpx.Response(200, json={"result": {"courseId": "c1"}}))
    respx.post(REVIEWS_URL).mock(return_value=httpx.Response(200, json={"result": [{"id": "r1", "reviewText": "text", "rating": 4}]}))
    tick = iter([1.0, 2.1, 3.2, 4.3])
    result = get_reviews(CourseIdentityQuery(subject="INFO", number="1200"), deadline=100,
        monotonic=lambda: next(tick, 5.0), sleep=lambda _: None)
    assert len(result.data) == 1 and result.data[0].text_is_untrusted


@respx.mock
def test_identity_404_is_unavailable():
    respx.post(IDENTITY_URL).mock(return_value=httpx.Response(404))
    result = get_reviews(CourseIdentityQuery(subject="INFO", number="1200"), deadline=100,
        monotonic=lambda: 1.0, sleep=lambda _: None)
    assert result.completeness == Completeness.UNAVAILABLE
    assert "404" in result.issues[0].message


@respx.mock
def test_reviews_404_is_unavailable_without_claiming_course_missing():
    respx.post(IDENTITY_URL).mock(return_value=httpx.Response(200, json={"result": {"courseId": "c1"}}))
    respx.post(REVIEWS_URL).mock(return_value=httpx.Response(404))
    result = get_reviews(CourseIdentityQuery(subject="INFO", number="1200"), deadline=100,
        monotonic=lambda: 10.0, sleep=lambda _: None)
    assert result.completeness == Completeness.UNAVAILABLE
    assert "course existence" in result.issues[0].message


@respx.mock
def test_identity_429_respects_retry_after_before_retry():
    waits = []
    route = respx.post(IDENTITY_URL).mock(side_effect=[
        httpx.Response(429, headers={"Retry-After": "2"}),
        httpx.Response(200, json={"result": {"courseId": "c1"}}),
    ])
    respx.post(REVIEWS_URL).mock(return_value=httpx.Response(200, json={"result": []}))
    result = get_reviews(CourseIdentityQuery(subject="INFO", number="1200"), deadline=100,
        monotonic=lambda: 10.0, sleep=waits.append)
    assert route.call_count == 2
    assert 2.0 in waits
    assert result.completeness == Completeness.COMPLETE


@pytest.mark.parametrize("identity", [{}, {"result": None}, {"result": {"courseId": []}}])
@respx.mock
def test_malformed_identity_response_is_safely_unavailable(identity):
    respx.post(IDENTITY_URL).mock(return_value=httpx.Response(200, json=identity))
    result = get_reviews(CourseIdentityQuery(subject="INFO", number="1200"), deadline=100,
                         monotonic=lambda: 1.0, sleep=lambda _: None)
    assert result.completeness == Completeness.UNAVAILABLE
    assert result.issues[0].code.value == "response_invalid"


@respx.mock
def test_review_collection_keeps_valid_entries_and_marks_malformed_records():
    respx.post(IDENTITY_URL).mock(return_value=httpx.Response(200, json={"result": {"_id": "c1"}}))
    respx.post(REVIEWS_URL).mock(return_value=httpx.Response(200, json={"result": [
        {"id": "ok", "text": "clear explanation", "difficulty": "2"},
        {"id": "bad", "text": 42}, None,
    ]}))
    result = get_reviews(CourseIdentityQuery(subject="INFO", number="1200"), deadline=100,
                         monotonic=lambda: 10.0, sleep=lambda _: None)
    assert len(result.data) == 1
    assert result.data[0].difficulty == 2
    assert result.completeness == Completeness.PARTIAL
    assert len(result.issues) == 2
