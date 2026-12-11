"""Validated Cornell course records."""

from pydantic import BaseModel, ConfigDict, Field

from .contracts import SourceCitation


class CourseRecord(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", str_strip_whitespace=True)

    subject: str = Field(min_length=2, max_length=6, pattern=r"^[A-Z]{2,6}$")
    number: str = Field(min_length=1, max_length=8)
    title: str = Field(min_length=1, max_length=300)
    description: str | None = Field(default=None, max_length=4000)
    prerequisites: str | None = Field(default=None, max_length=2000)
    credits: float | None = Field(default=None, ge=0, le=30)
    term: str = Field(pattern=r"^(FA|WI|SP|SU)\d{2}$")
    instructor: str | None = Field(default=None, max_length=300)
    citation: SourceCitation

    @property
    def course_code(self) -> str:
        return f"{self.subject} {self.number}"
