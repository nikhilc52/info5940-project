from datetime import datetime, timezone

import pytest
from hypothesis import given, settings

from shared_contracts_and_public_data_foundations.catalog.repository import build_snapshot, validate_review
from shared_contracts_and_public_data_foundations.catalog_models import CatalogReviewDecision, FindingDisposition
from shared_contracts_and_public_data_foundations.contracts import SourceCitation
from .strategies import program_records


def test_unresolved_findings_block_activation():
    citation = SourceCitation(source_name="cornell_programs_catalog", url="https://catalog.cornell.edu/programs/",
                             retrieved_at=datetime.now(timezone.utc))
    snapshot = build_snapshot("candidate", citation, ["missing"], [])
    decision = CatalogReviewDecision(candidate_id="candidate", decision="accepted",
                                     reviewed_at=citation.retrieved_at, dispositions=())
    with pytest.raises(ValueError):
        validate_review(snapshot, decision)


def test_missing_inventory_item_is_reported():
    citation = SourceCitation(source_name="cornell_programs_catalog", url="https://catalog.cornell.edu/programs/",
                             retrieved_at=datetime.now(timezone.utc))
    snapshot = build_snapshot("candidate", citation, ["expected"], [])
    assert snapshot.coverage.missing_ids == ("expected",)


@settings(max_examples=30, deadline=None)
@given(program_records())
def test_duplicate_program_records_are_reported(record):
    snapshot = build_snapshot("candidate", record.entry.citation, [record.entry.program_id], [record, record])
    assert snapshot.coverage.duplicate_ids == (record.entry.program_id,)
    assert not snapshot.coverage.complete


def test_a_review_can_explicitly_dispose_every_finding():
    citation = SourceCitation(source_name="cornell_programs_catalog", url="https://catalog.cornell.edu/programs/",
                             retrieved_at=datetime.now(timezone.utc))
    snapshot = build_snapshot("candidate", citation, ["expected"], [])
    decision = CatalogReviewDecision(candidate_id="candidate", decision="accepted",
        reviewed_at=citation.retrieved_at, dispositions=tuple(
            FindingDisposition(finding_id=f.finding_id, disposition="explicitly_accepted")
            for f in snapshot.coverage.findings))
    validate_review(snapshot, decision)


def test_candidate_records_contain_only_public_catalog_fields():
    citation = SourceCitation(source_name="cornell_programs_catalog", url="https://catalog.cornell.edu/programs/",
                             retrieved_at=datetime.now(timezone.utc))
    snapshot = build_snapshot("candidate", citation, [], [])
    serialized = snapshot.model_dump(mode="json")
    assert "student_profile" not in str(serialized)
    assert "conversation" not in str(serialized)
