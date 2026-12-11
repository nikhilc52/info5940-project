"""Reusable, domain-valid Unit 2 test data and Hypothesis strategies."""

from datetime import datetime, timezone

from hypothesis import strategies as st

from shared_contracts_and_public_data_foundations.contracts import SourceCitation
from shared_contracts_and_public_data_foundations.course_models import CourseRecord


def citation(source_locator: str = "course-description") -> SourceCitation:
    return SourceCitation(
        source_name="cornell_roster",
        url="https://classes.cornell.edu/api/2.0/courses",
        retrieved_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        excerpt="Course sequence evidence.",
        source_locator=source_locator,
    )


def course(code: str, *, prerequisites: str | None = "", term: str = "FA26") -> CourseRecord:
    subject, number = code.split(" ", 1)
    return CourseRecord(
        subject=subject,
        number=number,
        title=f"{code} sample course",
        prerequisites=prerequisites,
        term=term,
        citation=citation(f"course-{code.replace(' ', '-')}"),
    )


def catalog_citation(source_locator: str = "program-requirement") -> SourceCitation:
    return SourceCitation(
        source_name="cornell_programs_catalog",
        url="https://catalog.cornell.edu/programs/cs/",
        retrieved_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        excerpt="Program requirement evidence.",
        source_locator=source_locator,
    )


COURSE_CODES = st.sampled_from(("CS 1110", "CS 2110", "MATH 1110", "MATH 2210", "ORIE 3300"))
