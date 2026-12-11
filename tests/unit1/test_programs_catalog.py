from pathlib import Path
from datetime import datetime, timezone

from shared_contracts_and_public_data_foundations.sources.programs_catalog import (
    INDEX_URL, parse_index, parse_program_page, scrape_candidate,
)

FIXTURES = Path(__file__).parents[1] / "fixtures/public_sources"


def test_index_parser_only_keeps_approved_program_paths():
    result = parse_index((FIXTURES / "program_index.html").read_text())
    assert {entry.program_id for entry in result.data} == {"computer-science-bs", "operations-research-bs"}
    assert not any("phd" in entry.program_id or "graduate" in entry.program_id or "ms" in entry.program_id
                   for entry in result.data)


def test_page_parser_preserves_uncertainty_and_verbatim_text():
    indexed = parse_index((FIXTURES / "program_index.html").read_text()).data[0]
    record = parse_program_page(indexed, (FIXTURES / "program_page.html").read_text(), retrieved_at=datetime.now(timezone.utc))
    assert record.groups
    assert any(group.uncertain for group in record.groups)
    assert record.legacy_remarks


def test_malformed_empty_page_is_not_fabricated_into_requirement_groups():
    indexed = parse_index((FIXTURES / "program_index.html").read_text()).data[0]
    record = parse_program_page(indexed, "<html><body><p>unstructured text only</p></body></html>")
    assert record.groups == ()


def test_empty_successful_index_returns_specific_failure_without_candidate(monkeypatch):
    class EmptyResponse:
        status_code = 202
        text = ""
        content = b""

        @staticmethod
        def raise_for_status():
            return None

    class MockClient:
        def get(self, url, **kwargs):
            assert kwargs["impersonate"] == "chrome120"
            assert kwargs["allow_redirects"] is False
            return EmptyResponse()

    monkeypatch.setattr("shared_contracts_and_public_data_foundations.sources.programs_catalog.time.sleep", lambda _: None)
    snapshot, error = scrape_candidate("candidate", client=MockClient())

    assert snapshot is None
    assert "HTTP 202" in error
    assert "no approved program links" in error


def test_index_deduplicates_repeated_navigation_links():
    html = """<html><body><h2 class="toggle">Undergraduate Programs</h2>
    <div class="sitemap"><a href="/programs/example-bs/">Example BS</a>
    <a href="/programs/example-bs/">Example BS</a></div></body></html>"""
    result = parse_index(html)
    assert len(result.data) == 1
    assert not any(issue.code.value == "record_duplicate" for issue in result.issues)


def test_scrape_candidate_reports_progress_for_each_page(monkeypatch, capsys):
    entries = parse_index((FIXTURES / "program_index.html").read_text()).data
    index_html = (FIXTURES / "program_index.html").read_text()
    page_html = "<html><body><h2>Requirements</h2><p>Complete these courses.</p></body></html>"

    class Response:
        status_code = 200
        def __init__(self, text):
            self.text = text
            self.content = text.encode()

        @staticmethod
        def raise_for_status():
            return None

    class MockClient:
        def get(self, url, **kwargs):
            return Response(index_html if url == INDEX_URL else page_html)

    monkeypatch.setattr("shared_contracts_and_public_data_foundations.sources.programs_catalog.time.sleep", lambda _: None)
    snapshot, error = scrape_candidate("candidate", client=MockClient(), progress=True)
    output = capsys.readouterr().err
    assert error is None
    assert snapshot is not None
    assert "Fetching Cornell program index" in output
    assert "Found 2 unique program pages" in output
    assert "[1/2]" in output and "[2/2]" in output
    assert "2 succeeded, 0 failed" in output
