"""Coarse sentiment uses all available review text and exposes sample size."""

from aidvisor.planning.contracts import ReviewSentimentRequest
from aidvisor.planning.sentiment import score_reviews
from .strategies import citation
from shared_contracts_and_public_data_foundations.review_models import ReviewRecord


def _review(text, index):
    return ReviewRecord(course_id="course-1", text=text, citation=citation(f"review-{index}"))


def test_sentiment_uses_all_nonempty_reviews_and_keeps_source_data_separate():
    reviews = tuple(_review(text, index) for index, text in enumerate(("Excellent and helpful.", "Not boring.", "The lectures were clear.")))
    result = score_reviews(ReviewSentimentRequest(reviews=reviews))
    assert result.usable_review_count == 3
    assert result.sentiment == "positive"
    assert len(result.citations) == 3
    assert not result.insufficient_data


def test_empty_review_input_is_insufficient():
    result = score_reviews(ReviewSentimentRequest(reviews=()))
    assert result.sentiment is None
    assert result.usable_review_count == 0
    assert result.insufficient_data


def test_neutral_text_is_still_counted_in_the_sample_size():
    result = score_reviews(ReviewSentimentRequest(reviews=(_review("The course meets twice weekly.", 1),)))
    assert result.sentiment == "mixed/neutral"
    assert result.usable_review_count == 1
