"""Candidate inventory reconciliation and guarded active catalog repository."""

import json
import os
import re
import tempfile
from collections import Counter
from pathlib import Path
from typing import Iterable

from ..catalog_models import (CatalogCoverageReport, CatalogFinding, CatalogReviewDecision,
    CatalogSnapshot, ProgramRequirementRecord)
from ..contracts import IssueCode, SourceCitation, SourceIssue


_PROGRAM_QUERY_STOP_WORDS = {
    "a", "about", "an", "and", "are", "available", "can", "degree", "degrees",
    "find", "for", "in", "list", "major", "majors", "me", "minor", "minors",
    "of", "offerings", "program", "programs", "search", "show", "the", "to",
    "undergraduate", "what", "which", "you",
}


def _catalog_terms(value: str) -> tuple[str, ...]:
    return tuple(re.findall(r"[a-z0-9]+", value.casefold()))


def build_snapshot(candidate_id: str, index_citation: SourceCitation, expected_ids: Iterable[str],
                   records: Iterable[ProgramRequirementRecord], issues: Iterable[SourceIssue] = ()) -> CatalogSnapshot:
    expected = tuple(sorted(set(expected_ids)))
    record_list = tuple(records)
    ids = [r.entry.program_id for r in record_list]
    counts = Counter(ids)
    duplicate_ids = tuple(sorted(key for key, count in counts.items() if count > 1))
    present = tuple(sorted(set(ids) & set(expected)))
    missing = tuple(sorted(set(expected) - set(ids)))
    invalid = tuple(sorted(set(r.entry.program_id for r in record_list if not r.groups) | (set(ids) - set(expected))))
    findings: list[CatalogFinding] = []
    findings.extend(CatalogFinding(finding_id=f"missing:{item}", kind="missing", message=f"Program {item} is absent.") for item in missing)
    findings.extend(CatalogFinding(finding_id=f"duplicate:{item}", kind="duplicate", message=f"Program {item} occurs more than once.") for item in duplicate_ids)
    findings.extend(CatalogFinding(finding_id=f"invalid:{item}", kind="invalid", message=f"Program {item} has no parsed requirement groups.") for item in invalid)
    issue_list = tuple(issues)
    for issue in issue_list:
        if issue.code in {IssueCode.RECORD_DUPLICATE, IssueCode.RECORD_MALFORMED}:
            finding_id = f"index:{issue.code.value}:{issue.record_locator or len(findings)}"
            findings.append(CatalogFinding(finding_id=finding_id,
                kind="duplicate" if issue.code == IssueCode.RECORD_DUPLICATE else "invalid", message=issue.message))
    for record in record_list:
        for group in record.groups:
            if group.uncertain:
                findings.append(CatalogFinding(finding_id=f"uncertain:{record.entry.program_id}:{group.group_id}",
                    kind="uncertain", message="Requirement group needs human review."))
        for index, remark in enumerate(record.legacy_remarks):
            if remark.status == "requires_review":
                findings.append(CatalogFinding(finding_id=f"legacy:{record.entry.program_id}:{index}",
                    kind="legacy_review", message="Legacy remark needs human review."))
    complete = not findings and len(present) == len(expected)
    report = CatalogCoverageReport(expected_ids=expected, present_ids=present, missing_ids=missing,
        duplicate_ids=duplicate_ids, invalid_ids=invalid, findings=tuple(findings), complete=complete)
    return CatalogSnapshot(candidate_id=candidate_id, index_citation=index_citation, expected_ids=expected,
        records=record_list, issues=issue_list, coverage=report)


def validate_review(snapshot: CatalogSnapshot, decision: CatalogReviewDecision) -> None:
    if decision.candidate_id != snapshot.candidate_id or decision.decision != "accepted":
        raise ValueError("review decision does not accept this candidate")
    dispositions = {item.finding_id: item.disposition for item in decision.dispositions}
    unresolved = [finding.finding_id for finding in snapshot.coverage.findings if finding.finding_id not in dispositions]
    if unresolved:
        raise ValueError(f"unresolved findings block activation: {', '.join(unresolved[:20])}")


def activate_snapshot(snapshot: CatalogSnapshot, decision: CatalogReviewDecision, path: Path) -> None:
    validate_review(snapshot, decision)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"snapshot": snapshot.model_dump(mode="json"), "review": decision.model_dump(mode="json")}
    fd, temp_name = tempfile.mkstemp(prefix="catalog-", suffix=".json", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


class CuratedProgramRepository:
    """Read-only runtime view; no methods mutate or activate catalog data."""

    def __init__(self, active_path: Path):
        self._path = active_path

    def _records(self) -> tuple[ProgramRequirementRecord, ...]:
        if not self._path.exists():
            return ()
        raw = json.loads(self._path.read_text(encoding="utf-8"))
        snapshot = CatalogSnapshot.model_validate(raw["snapshot"])
        return snapshot.records

    def get_program(self, program_id: str) -> ProgramRequirementRecord | None:
        return next((record for record in self._records() if record.entry.program_id == program_id), None)

    def search_programs(self, query: str, *, max_results: int = 5) -> tuple[ProgramRequirementRecord, ...]:
        """Search program titles/IDs locally and return only matching records."""
        if not 1 <= max_results <= 10:
            raise ValueError("max_results must be between one and ten")
        query_terms = _catalog_terms(query)
        if not query_terms:
            return ()
        meaningful_terms = tuple(term for term in query_terms if term not in _PROGRAM_QUERY_STOP_WORDS)
        terms = meaningful_terms or query_terms
        normalized_query = " ".join(query_terms)
        matches: list[tuple[int, str, ProgramRequirementRecord]] = []
        for record in self._records():
            program_id = " ".join(_catalog_terms(record.entry.program_id.replace("-", " ")))
            title = " ".join(_catalog_terms(record.entry.name))
            searchable = f"{title} {program_id}"
            matched_terms = sum(term in searchable for term in terms)
            if matched_terms != len(terms):
                continue
            exact_phrase = normalized_query in title or normalized_query in program_id
            score = (100 if exact_phrase else 10) + matched_terms
            matches.append((score, record.entry.name.casefold(), record))
        matches.sort(key=lambda item: (-item[0], item[1], item[2].entry.program_id))
        return tuple(record for _, _, record in matches[:max_results])

    def list_programs(self) -> tuple[ProgramRequirementRecord, ...]:
        return self._records()

    def coverage_report(self) -> CatalogCoverageReport | None:
        if not self._path.exists():
            return None
        raw = json.loads(self._path.read_text(encoding="utf-8"))
        return CatalogSnapshot.model_validate(raw["snapshot"]).coverage
