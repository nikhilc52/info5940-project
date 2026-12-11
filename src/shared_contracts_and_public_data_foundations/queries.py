"""Bounded, allow-list-shaped external lookup queries."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CourseQuery(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", str_strip_whitespace=True)

    term: str = Field(pattern=r"^(FA|WI|SP|SU)\d{2}$")
    subject: str = Field(min_length=2, max_length=6, pattern=r"^[A-Za-z]{2,6}$")
    number: str | None = Field(default=None, max_length=8, pattern=r"^\d{4}[A-Za-z]?$" )
    keyword: str | None = Field(default=None, max_length=100)
    max_results: int = Field(default=100, ge=1, le=500)

    @field_validator("subject")
    @classmethod
    def uppercase_subject(cls, value: str) -> str:
        return value.upper()


class CourseIdentityQuery(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", str_strip_whitespace=True)

    subject: str = Field(min_length=2, max_length=6, pattern=r"^[A-Za-z]{2,6}$")
    number: str = Field(min_length=4, max_length=8, pattern=r"^\d{4}[A-Za-z]?$")

    @field_validator("subject")
    @classmethod
    def uppercase_subject(cls, value: str) -> str:
        return value.upper()
