from hypothesis import given, settings

from shared_contracts_and_public_data_foundations.catalog.repository import build_snapshot, validate_review
from shared_contracts_and_public_data_foundations.catalog_models import CatalogReviewDecision
from .strategies import citations, program_records


@settings(max_examples=50, deadline=None)
@given(citations())
def test_catalog_inventory_reconciles(citation):
    # A missing indexed program is always exposed and prevents complete coverage.
    snapshot = build_snapshot("candidate", citation, ["expected"], [])
    assert set(snapshot.coverage.present_ids) | set(snapshot.coverage.missing_ids) == {"expected"}
    assert not snapshot.coverage.complete


@settings(max_examples=40, deadline=None)
@given(citations())
def test_unreviewed_candidates_cannot_activate(citation):
    snapshot = build_snapshot("candidate", citation, [], [])
    decision = CatalogReviewDecision(candidate_id="candidate", decision="rejected",
        reviewed_at=citation.retrieved_at, dispositions=())
    try:
        validate_review(snapshot, decision)
    except ValueError:
        return
    raise AssertionError("rejected candidate was accepted")


@settings(max_examples=50, deadline=None)
@given(citations())
def test_uncertain_inventory_finding_blocks_definitive_coverage(citation):
    # Empty indexed coverage must never be presented as complete, independent of citation values.
    snapshot = build_snapshot("candidate", citation, ["program"], [])
    assert snapshot.coverage.complete is False
    assert snapshot.coverage.missing_ids == ("program",)


@settings(max_examples=40, deadline=None)
@given(program_records())
def test_uncertain_requirement_group_never_counts_as_complete(record):
    from shared_contracts_and_public_data_foundations.catalog_models import RequirementGroup

    uncertain = record.model_copy(update={"groups": tuple(
        group.model_copy(update={"uncertain": True}) for group in record.groups)})
    snapshot = build_snapshot("candidate", record.entry.citation, [record.entry.program_id], [uncertain])
    assert snapshot.coverage.complete is False
    assert any(finding.kind == "uncertain" for finding in snapshot.coverage.findings)
