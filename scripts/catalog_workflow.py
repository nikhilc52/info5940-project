"""Local catalog candidate/review/activation helper; never auto-activates."""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from shared_contracts_and_public_data_foundations.catalog_models import (
    CatalogReviewDecision, CatalogSnapshot, FindingDisposition,
)
from shared_contracts_and_public_data_foundations.catalog.repository import activate_snapshot, validate_review
from shared_contracts_and_public_data_foundations.sources.programs_catalog import scrape_candidate

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

ACTIVE = ROOT / "data/catalog/active.json"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    refresh = sub.add_parser("refresh", help="fetch a candidate snapshot for human review; never activates it")
    candidate = sub.add_parser("inspect")
    candidate.add_argument("candidate", type=Path)
    approve_all = sub.add_parser("approve-all", help="record explicit acceptance of every finding after team review")
    approve_all.add_argument("candidate", type=Path)
    activate = sub.add_parser("activate")
    activate.add_argument("candidate", type=Path)
    activate.add_argument("review", type=Path)
    args = parser.parse_args()
    if args.command == "refresh":
        candidate_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-") + uuid4().hex[:8]
        snapshot, error = scrape_candidate(candidate_id, progress=True)
        if snapshot is None:
            print(f"Catalog retrieval failed: {error}. Active data was left unchanged.")
            return 1
        directory = ROOT / "data/catalog/candidates"
        directory.mkdir(parents=True, exist_ok=True)
        destination = directory / f"{candidate_id}.json"
        destination.write_text(json.dumps({"snapshot": snapshot.model_dump(mode="json")}, indent=2) + "\n", encoding="utf-8")
        print(f"Candidate: {destination}\nCoverage report: {json.dumps(snapshot.coverage.model_dump(mode='json'), indent=2)}\nReview and record dispositions before activation.")
        return 0
    envelope = json.loads(args.candidate.read_text(encoding="utf-8"))
    snapshot = CatalogSnapshot.model_validate(envelope["snapshot"])
    if args.command == "inspect":
        print(json.dumps(snapshot.coverage.model_dump(mode="json"), indent=2))
        return 0
    if args.command == "approve-all":
        review_directory = ROOT / "data/catalog/review-decisions"
        review_directory.mkdir(parents=True, exist_ok=True)
        review_path = review_directory / f"{args.candidate.stem}.json"
        if review_path.exists():
            print(f"Review decision already exists: {review_path}. Refusing to overwrite it.")
            return 1
        decision = CatalogReviewDecision(
            candidate_id=snapshot.candidate_id,
            decision="accepted",
            reviewed_at=datetime.now(timezone.utc),
            dispositions=tuple(
                FindingDisposition(finding_id=finding.finding_id, disposition="explicitly_accepted")
                for finding in snapshot.coverage.findings
            ),
            notes="The team manually reviewed the candidate and explicitly accepted all findings in one bulk decision.",
        )
        validate_review(snapshot, decision)
        review_path.write_text(json.dumps(decision.model_dump(mode="json"), indent=2) + "\n", encoding="utf-8")
        print(f"Accepted {len(decision.dispositions)} findings for candidate {snapshot.candidate_id}.")
        print(f"Review decision: {review_path}")
        print("Activate separately after confirming this bulk review decision.")
        return 0
    decision = CatalogReviewDecision.model_validate_json(args.review.read_text(encoding="utf-8"))
    validate_review(snapshot, decision)
    activate_snapshot(snapshot, decision, ACTIVE)
    print(f"Activated reviewed catalog candidate {snapshot.candidate_id} at {ACTIVE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
