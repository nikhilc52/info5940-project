"""CU Reviews records preserve source ratings and mark text as untrusted."""

from pydantic import BaseModel, ConfigDict, Field

from .contracts import SourceCitation


class CourseReviewIdentity(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    course_id: str = Field(min_length=1, max_length=100)
    subject: str = Field(min_length=2, max_length=6)
    number: str = Field(min_length=1, max_length=8)
    citation: SourceCitation


class ReviewRecord(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", str_strip_whitespace=True)

    review_id: str | None = Field(default=None, max_length=100)
    course_id: str = Field(min_length=1, max_length=100)
    text: str = Field(max_length=4000)
    rating: float | None = Field(default=None, ge=0, le=5)
    difficulty: float | None = Field(default=None, ge=0, le=5)
    workload: float | None = Field(default=None, ge=0, le=5)
    text_is_untrusted: bool = True
    citation: SourceCitation
