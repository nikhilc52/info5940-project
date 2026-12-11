from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from shared_contracts_and_public_data_foundations.contracts import (
    Completeness, IssueCode, SourceCitation, SourceIssue, SourceResult)


def test_citation_requires_https_and_utc():
    with pytest.raises(ValidationError):
        SourceCitation(source_name="cornell_roster", url="http://classes.cornell.edu/browse/roster/FA26", retrieved_at=datetime.now(timezone.utc))
    with pytest.raises(ValidationError):
        SourceCitation(source_name="cornell_roster", url="https://classes.cornell.edu/browse/roster/FA26", retrieved_at=datetime.now())


def test_source_result_is_immutable_and_empty_complete_is_supported():
    result = SourceResult(data=(), completeness=Completeness.COMPLETE)
    assert result.data == ()
    with pytest.raises(ValidationError):
        result.completeness = Completeness.PARTIAL


def test_issue_code_is_stable_enum():
    issue = SourceIssue(code=IssueCode.RECORD_MALFORMED, source_name="roster", message="bad record")
    assert issue.code.value == "record_malformed"
