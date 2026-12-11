"""Deterministic Cornell Programs Catalog HTML retrieval and parsing."""

import hashlib
import sys
import time
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Callable
from urllib.parse import urljoin, urlsplit

from curl_cffi import requests
from bs4 import BeautifulSoup

from ..catalog_models import LegacyRemark, ProgramIndexEntry, ProgramRequirementRecord, RequirementGroup
from ..contracts import Completeness, IssueCode, SourceCitation, SourceIssue, SourceResult, now_utc

SOURCE = "cornell_programs_catalog"
INDEX_URL = "https://catalog.cornell.edu/programs/"
ALLOWED_HOST = "catalog.cornell.edu"
PROGRAM_PATH_PREFIX = "/programs/"
MAX_BODY_BYTES = 2_000_000
MAX_PROGRAMS = 2000
UNDERGRADUATE_SECTIONS = {"Undergraduate Programs", "Undergraduate Minors"}
MIN_INTERVAL_SECONDS = 1.0
_last_request = 0.0


def _approved_url(url: str) -> bool:
    parsed = urlsplit(url)
    return parsed.scheme == "https" and parsed.hostname == ALLOWED_HOST and parsed.path.startswith(PROGRAM_PATH_PREFIX)


def _get(url: str, client):
    global _last_request
    if not _approved_url(url):
        raise ValueError("catalog URL is outside the fixed host/path allowlist")
    wait = MIN_INTERVAL_SECONDS - (time.monotonic() - _last_request)
    if wait > 0:
        time.sleep(wait)
    for attempt in range(2):
        try:
            response = client.get(url, timeout=10.0, allow_redirects=False, impersonate="chrome120")
        except requests.errors.RequestsError:
            if attempt == 0:
                continue
            raise
        _last_request = time.monotonic()
        if response.status_code == 429 or response.status_code >= 500:
            if attempt == 0:
                try:
                    retry_after = response.headers.get("Retry-After", "0")
                    try:
                        delay = max(float(retry_after), 0.0)
                    except ValueError:
                        delay = max((parsedate_to_datetime(retry_after) - now_utc()).total_seconds(), 0.0)
                except (TypeError, ValueError, OverflowError):
                    delay = 31.0
                if delay <= 30.0:
                    time.sleep(delay)
                    continue
        response.raise_for_status()
        if len(response.content) > MAX_BODY_BYTES:
            raise ValueError("catalog page exceeds 2 MB")
        return response
    raise requests.errors.RequestException("catalog retry budget exhausted")


def parse_index(html: str, *, retrieved_at: datetime | None = None) -> SourceResult[tuple[ProgramIndexEntry, ...]]:
    retrieved = retrieved_at or now_utc()
    citation = SourceCitation(source_name=SOURCE, url=INDEX_URL, retrieved_at=retrieved)
    soup = BeautifulSoup(html[:MAX_BODY_BYTES], "lxml")
    entries: list[ProgramIndexEntry] = []
    issues: list[SourceIssue] = []
    seen: dict[str, str] = {}
    anchors = []
    for heading in soup.select("h2.toggle"):
        section_name = " ".join(heading.get_text(" ", strip=True).split())
        if section_name not in UNDERGRADUATE_SECTIONS:
            continue
        section = heading.find_next_sibling("div", class_="sitemap")
        if section is not None:
            anchors.extend(section.select(f'a[href^="{PROGRAM_PATH_PREFIX}"]'))
    for anchor in anchors[:MAX_PROGRAMS * 2]:
        name = " ".join(anchor.get_text(" ", strip=True).split())
        url = urljoin(INDEX_URL, anchor.get("href", ""))
        if not name or not _approved_url(url):
            continue
        slug = urlsplit(url).path.rstrip("/").split("/")[-1]
        if slug in seen:
            if seen[slug] != url:
                issues.append(SourceIssue(code=IssueCode.RECORD_DUPLICATE, source_name=SOURCE,
                    message="Program index maps one identifier to multiple URLs.", record_locator=slug))
            continue
        seen[slug] = url
        try:
            entries.append(ProgramIndexEntry(program_id=slug, name=name, url=url, citation=citation))
        except ValueError:
            issues.append(SourceIssue(code=IssueCode.RECORD_MALFORMED, source_name=SOURCE,
                message="Program index entry failed validation."))
    if not entries:
        issues.append(SourceIssue(code=IssueCode.RESPONSE_INVALID, source_name=SOURCE,
            message="No approved program links were found in the index.", severity="error"))
    return SourceResult(data=tuple(entries), citations=(citation,), issues=tuple(issues),
        completeness=Completeness.PARTIAL if issues else Completeness.COMPLETE)


def parse_program_page(entry: ProgramIndexEntry, html: str, *, retrieved_at: datetime | None = None) -> ProgramRequirementRecord:
    if not _approved_url(entry.url):
        raise ValueError("program URL is outside the fixed host/path allowlist")
    retrieved = retrieved_at or now_utc()
    soup = BeautifulSoup(html[:MAX_BODY_BYTES], "lxml")
    citation_base = dict(source_name=SOURCE, url=entry.url, retrieved_at=retrieved)
    groups: list[RequirementGroup] = []
    legacy: list[LegacyRemark] = []
    issues: list[SourceIssue] = []
    for index, heading in enumerate(soup.select("h2, h3, h4")[:500]):
        chunks: list[str] = []
        node = heading.find_next_sibling()
        total_chars = 0
        oversized = False
        while node is not None and node.name not in {"h2", "h3", "h4"} and len(chunks) < 100:
            text = " ".join(node.get_text(" ", strip=True).split())
            if text:
                total_chars += len(text)
                if total_chars > 8000:
                    oversized = True
                    break
                chunks.append(text)
            node = node.find_next_sibling()
        text = "\n".join(chunks)
        title = " ".join(heading.get_text(" ", strip=True).split())[:300]
        if oversized:
            issues.append(SourceIssue(code=IssueCode.RECORD_MALFORMED, source_name=SOURCE,
                message="Requirement group exceeded the 8,000-character processing bound and was omitted.",
                record_locator=f"heading:{index}"))
            continue
        if not title or not text:
            continue
        citation = SourceCitation(**citation_base, excerpt=text[:4000], source_locator=f"heading:{index}")
        uncertain = any(term in (title + " " + text).casefold() for term in ("contact department", "see advisor", "check with", "may be required", "legacy"))
        group_id = hashlib.sha256(f"{entry.program_id}:{index}:{title}".encode()).hexdigest()[:24]
        groups.append(RequirementGroup(group_id=group_id, heading=title, source_text=text, uncertain=uncertain, citation=citation))
        if "legacy" in (title + " " + text).casefold():
            legacy.append(LegacyRemark(text=text[:4000], citation=citation))
    issues.extend(SourceIssue(code=IssueCode.CATALOG_UNCERTAIN, source_name=SOURCE,
        message="Requirement group contains language flagged for human review.", record_locator=group.group_id)
        for group in groups if group.uncertain)
    return ProgramRequirementRecord(entry=entry, groups=tuple(groups), legacy_remarks=tuple(legacy),
        retrieved_at=retrieved, issues=tuple(issues))


def scrape_candidate(candidate_id: str, *, client=None, progress: bool = False):
    """Retrieve catalog pages sequentially; optionally print progress to stderr."""
    from ..catalog.repository import build_snapshot

    owns_client = client is None
    http = client or requests.Session(impersonate="chrome120")
    try:
        if progress:
            print("Fetching Cornell program index...", file=sys.stderr, flush=True)
        index_response = _get(INDEX_URL, http)
        index_result = parse_index(index_response.text)
        if not index_result.data:
            return None, f"catalog index returned HTTP {index_response.status_code} but contained no approved program links"
        total = len(index_result.data)
        records = []
        page_failures = 0
        if progress:
            print(f"Found {total} unique program pages. Fetching sequentially (about {total} seconds at the configured pacing).", file=sys.stderr, flush=True)
        for current, entry in enumerate(index_result.data, start=1):
            try:
                response = _get(entry.url, http)
                record = parse_program_page(entry, response.text)
                records.append(record)
                status = f"ok, {len(record.groups)} requirement groups"
            except (requests.errors.RequestsError, ValueError, TypeError) as exc:
                page_failures += 1
                status = f"failed ({type(exc).__name__})"
            if progress:
                print(f"[{current}/{total}] {entry.name}: {status}", file=sys.stderr, flush=True)
                if current % 25 == 0 or current == total:
                    parsed_groups = sum(len(record.groups) for record in records)
                    print(f"Progress: {current}/{total} pages; {len(records)} succeeded, {page_failures} failed; {parsed_groups} groups parsed.", file=sys.stderr, flush=True)
        if page_failures == len(index_result.data):
            return None, f"all {page_failures} program pages failed to retrieve or parse"
        return build_snapshot(candidate_id, index_result.citations[0],
            (entry.program_id for entry in index_result.data), records, issues=index_result.issues), None
    except (requests.errors.RequestsError, ValueError) as exc:
        return None, f"catalog index request failed: {type(exc).__name__}: {exc}"
    finally:
        if owns_client:
            http.close()
