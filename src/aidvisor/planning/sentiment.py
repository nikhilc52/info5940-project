"""Bounded, transparent sentiment categories for supplied review text."""

from __future__ import annotations

import re

from shared_contracts_and_public_data_foundations.contracts import SourceCitation

from .contracts import ReviewSentimentRequest, ReviewSentimentResult


_WORD = re.compile(r"[a-z']+")
_POSITIVE = {
    "amazing", "approachable", "clear", "engaging", "excellent", "great", "helpful",
    "interesting", "love", "loved", "organized", "patient", "supportive", "useful", "wonderful",
}
_NEGATIVE = {
    "awful", "bad", "boring", "confusing", "disorganized", "difficult", "frustrating",
    "hate", "hated", "terrible", "unclear", "unhelpful", "useless", "unfair", "stressful",
}
_NEGATIONS = {"not", "never", "no", "isn't", "wasn't", "didn't", "don't", "can't", "cannot"}


def _polarity(text: str) -> tuple[int, int]:
    tokens = _WORD.findall(text.casefold())
    positive = negative = 0
    negate_for = 0
    for token in tokens:
        if token in _NEGATIONS:
            negate_for = 3
            continue
        polarity = 1 if token in _POSITIVE else -1 if token in _NEGATIVE else 0
        if polarity:
            if negate_for:
                polarity *= -1
            if polarity > 0:
                positive += 1
            else:
                negative += 1
        if negate_for:
            negate_for -= 1
    return positive, negative


def _unique_citations(items: list[SourceCitation]) -> tuple[SourceCitation, ...]:
    unique: dict[tuple[str, str, str | None], SourceCitation] = {}
    for citation in items:
        unique.setdefault((citation.source_name, citation.url, citation.source_locator), citation)
    return tuple(unique.values())


def score_reviews(request: ReviewSentimentRequest) -> ReviewSentimentResult:
    """Use every non-empty review and return a coarse, non-numeric category."""
    usable = [review for review in request.reviews if review.text.strip()]
    if not usable:
        return ReviewSentimentResult(
            sentiment=None,
            usable_review_count=0,
            insufficient_data=True,
        )

    positive = 0
    negative = 0
    citations: list[SourceCitation] = []
    for review in usable:
        review_positive, review_negative = _polarity(review.text)
        positive += review_positive
        negative += review_negative
        citations.append(review.citation)

    sentiment = (
        "positive" if positive > negative
        else "negative" if negative > positive
        else "mixed/neutral"
    )
    return ReviewSentimentResult(
        sentiment=sentiment,
        usable_review_count=len(usable),
        citations=_unique_citations(citations),
        insufficient_data=False,
    )
