from datetime import datetime, timezone

import pytest
from hypothesis import given, settings

from shared_contracts_and_public_data_foundations.catalog.repository import (
    CuratedProgramRepository, activate_snapshot, build_snapshot, validate_review,
)
from shared_contracts_and_public_data_foundations.catalog_models import (
    CatalogReviewDecision, FindingDisposition, ProgramIndexEntry, ProgramRequirementRecord, RequirementGroup,
)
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


def test_activation_round_trips_records_and_searches_only_matching_programs(tmp_path):
    citation = SourceCitation(source_name="cornell_programs_catalog", url="https://catalog.cornell.edu/programs/",
                              retrieved_at=datetime.now(timezone.utc))
    records = tuple(
        ProgramRequirementRecord(
            entry=ProgramIndexEntry(program_id=slug, name=name,
                url=f"https://catalog.cornell.edu/programs/{slug}/", citation=citation),
            groups=(RequirementGroup(group_id="core", heading="Core", source_text="Complete core courses.", citation=citation),),
            retrieved_at=citation.retrieved_at,
        )
        for slug, name in (("info-science", "Information Science"), ("computer-science", "Computer Science"))
    )
    snapshot = build_snapshot("candidate", citation, [r.entry.program_id for r in records], records)
    decision = CatalogReviewDecision(candidate_id="candidate", decision="accepted",
                                     reviewed_at=citation.retrieved_at, dispositions=())
    path = tmp_path / "nested" / "active.json"
    activate_snapshot(snapshot, decision, path)
    repo = CuratedProgramRepository(path)
    assert repo.get_program("info-science") == records[0]
    assert repo.get_program("unknown") is None
    assert [r.entry.program_id for r in repo.search_programs("information science")] == ["info-science"]
    assert [r.entry.program_id for r in repo.search_programs("what information science major") ] == ["info-science"]
    assert repo.search_programs("physics") == ()
    assert repo.list_programs() == records
    assert repo.coverage_report() == snapshot.coverage


def test_missing_catalog_returns_empty_runtime_view(tmp_path):
    repo = CuratedProgramRepository(tmp_path / "missing.json")
    assert repo.get_program("x") is None
    assert repo.list_programs() == ()
    assert repo.search_programs("computer science") == ()
    assert repo.coverage_report() is None


@pytest.mark.parametrize("limit", [0, 11])
def test_catalog_search_rejects_out_of_range_limit(tmp_path, limit):
    with pytest.raises(ValueError):
        CuratedProgramRepository(tmp_path / "missing.json").search_programs("science", max_results=limit)
