import pytest
from pydantic import ValidationError

from shared_contracts_and_public_data_foundations.queries import CourseIdentityQuery, CourseQuery


def test_query_normalizes_subject_and_bounds_fields():
    query = CourseQuery(term="FA26", subject="info", number="1200")
    assert query.subject == "INFO"
    with pytest.raises(ValidationError):
        CourseQuery(term="FA26", subject="https://host", max_results=99999)
    with pytest.raises(ValidationError):
        CourseIdentityQuery(subject="INFO", number="../")
