"""Bounded, immutable source result contracts."""

import re
from datetime import datetime, timezone
from enum import StrEnum
from typing import Generic, TypeVar
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Completeness(StrEnum):
    COMPLETE = "complete"
    PARTIAL = "partial"
    UNAVAILABLE = "unavailable"


class IssueCode(StrEnum):
    REQUEST_INVALID = "request_invalid"
    SOURCE_UNAVAILABLE = "source_unavailable"
    RESPONSE_INVALID = "response_invalid"
    RECORD_MALFORMED = "record_malformed"
    FIELD_MISSING = "field_missing"
    RECORD_DUPLICATE = "record_duplicate"
    CATALOG_UNCERTAIN = "catalog_uncertain"
    DEADLINE_EXHAUSTED = "deadline_exhausted"
    POLICY_UNCLEAR = "policy_unclear"


class SourceCitation(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", str_strip_whitespace=True)

    source_name: str = Field(min_length=1, max_length=80)
    url: str = Field(min_length=12, max_length=2048)
    retrieved_at: datetime
    excerpt: str | None = Field(default=None, max_length=4000)
    source_locator: str | None = Field(default=None, max_length=200)

    @field_validator("url")
    @classmethod
    def https_only(cls, value: str, info) -> str:
        parsed = urlsplit(value)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("citation must be an HTTPS URL without embedded credentials")
        approved = {
            "cornell_roster": ("classes.cornell.edu", ("/browse/roster/", "/api/2.0/")),
            "cu_reviews": ("www.cureviews.org", ("/api/courses/get-by-info", "/api/courses/get-reviews", "/course/")),
            "cornell_programs_catalog": ("catalog.cornell.edu", ("/programs/",)),
        }
        source_name = info.data.get("source_name")
        if source_name not in approved:
            raise ValueError("citation source is not allow-listed")
        host, prefixes = approved[source_name]
        if parsed.hostname != host or not any(parsed.path.startswith(prefix) for prefix in prefixes):
            raise ValueError("citation host or path is outside its source allowlist")
        if source_name == "cu_reviews" and parsed.path.startswith("/course/"):
            if not re.fullmatch(r"/course/[A-Z]{2,6}/\d{4}[A-Za-z]?", parsed.path):
                raise ValueError("CU Reviews course citation path is invalid")
        return value

    @field_validator("retrieved_at")
    @classmethod
    def utc_timestamp(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None or value.utcoffset().total_seconds() != 0:
            raise ValueError("retrieved_at must be timezone-aware UTC")
        return value.astimezone(timezone.utc)


class SourceIssue(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", str_strip_whitespace=True)

    code: IssueCode
    source_name: str = Field(min_length=1, max_length=80)
    message: str = Field(min_length=1, max_length=500)
    severity: str = Field(default="warning", pattern=r"^(info|warning|error)$")
    record_locator: str | None = Field(default=None, max_length=200)


T = TypeVar("T")


class SourceResult(BaseModel, Generic[T]):
    model_config = ConfigDict(frozen=True, extra="forbid")

    data: T
    citations: tuple[SourceCitation, ...] = Field(default=(), max_length=500)
    issues: tuple[SourceIssue, ...] = Field(default=(), max_length=500)
    completeness: Completeness


def now_utc() -> datetime:
    return datetime.now(timezone.utc)
