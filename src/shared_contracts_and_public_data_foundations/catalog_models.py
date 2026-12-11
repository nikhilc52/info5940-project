"""Public program catalog records and review-gate contracts."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from urllib.parse import urlsplit

from .contracts import SourceCitation, SourceIssue


class ProgramIndexEntry(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    program_id: str = Field(min_length=1, max_length=120)
    name: str = Field(min_length=1, max_length=300)
    url: str = Field(min_length=12, max_length=2048)
    citation: SourceCitation

    @field_validator("url")
    @classmethod
    def approved_program_url(cls, value: str) -> str:
        parsed = urlsplit(value)
        if parsed.scheme != "https" or parsed.hostname != "catalog.cornell.edu" or not parsed.path.startswith("/programs/"):
            raise ValueError("program URL is outside the approved catalog host/path")
        return value


class RequirementGroup(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    group_id: str = Field(min_length=1, max_length=160)
    heading: str = Field(min_length=1, max_length=300)
    source_text: str = Field(min_length=1, max_length=8000)
    uncertain: bool = False
    citation: SourceCitation


class LegacyRemark(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    text: str = Field(min_length=1, max_length=4000)
    citation: SourceCitation
    status: Literal["requires_review", "accepted_as_context", "resolved"] = "requires_review"


class ProgramRequirementRecord(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    entry: ProgramIndexEntry
    groups: tuple[RequirementGroup, ...] = Field(max_length=500)
    legacy_remarks: tuple[LegacyRemark, ...] = Field(default=(), max_length=200)
    retrieved_at: datetime
    issues: tuple[SourceIssue, ...] = Field(default=(), max_length=500)

    @field_validator("retrieved_at")
    @classmethod
    def retrieved_time_is_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None or value.utcoffset().total_seconds() != 0:
            raise ValueError("retrieved_at must be timezone-aware UTC")
        return value


class CatalogFinding(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    finding_id: str = Field(min_length=1, max_length=300)
    kind: Literal["missing", "duplicate", "invalid", "uncertain", "legacy_review"]
    message: str = Field(min_length=1, max_length=500)


class CatalogCoverageReport(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    expected_ids: tuple[str, ...] = Field(max_length=2000)
    present_ids: tuple[str, ...] = Field(max_length=2000)
    missing_ids: tuple[str, ...] = Field(max_length=2000)
    duplicate_ids: tuple[str, ...] = Field(max_length=2000)
    invalid_ids: tuple[str, ...] = Field(max_length=2000)
    findings: tuple[CatalogFinding, ...] = Field(default=(), max_length=5000)
    complete: bool


class CatalogSnapshot(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    candidate_id: str = Field(min_length=1, max_length=100)
    index_citation: SourceCitation
    expected_ids: tuple[str, ...] = Field(max_length=2000)
    records: tuple[ProgramRequirementRecord, ...] = Field(max_length=2000)
    issues: tuple[SourceIssue, ...] = Field(default=(), max_length=5000)
    coverage: CatalogCoverageReport


class FindingDisposition(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    finding_id: str = Field(min_length=1, max_length=300)
    disposition: Literal["resolved", "explicitly_accepted"]


class CatalogReviewDecision(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    candidate_id: str = Field(min_length=1, max_length=100)
    decision: Literal["accepted", "rejected"]
    reviewed_at: datetime
    dispositions: tuple[FindingDisposition, ...] = Field(max_length=5000)
    notes: str = Field(default="", max_length=2000)

    @field_validator("reviewed_at")
    @classmethod
    def reviewed_time_is_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None or value.utcoffset().total_seconds() != 0:
            raise ValueError("reviewed_at must be timezone-aware UTC")
        return value
