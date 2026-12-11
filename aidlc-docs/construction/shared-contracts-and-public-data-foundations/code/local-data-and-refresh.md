# Local Catalog Data and Refresh Workflow

## Candidate creation

From the repository root, install the project and its pinned environment with `uv sync`, then use the virtual environment Python. Cornell's catalog rejects the default HTTP client in some environments; retrieval uses `curl_cffi` with Chrome 120 TLS/browser impersonation for the approved catalog host only. It still verifies certificates, disables redirects, uses the fixed HTTPS host/path allowlist, and observes sequential pacing and retry limits:

```text
.venv/Scripts/python scripts/catalog_workflow.py refresh
```

The command prints index-fetch status, the number of unique pages found, one progress line per program (including success/failure and parsed requirement groups), and a cumulative summary every 25 pages and at completion. The current Cornell index yields about 229 undergraduate program and minor pages, so the configured pacing adds roughly four minutes of request spacing before network and parsing time. It writes progress to stderr so the final candidate and coverage report remain easy to find in stdout. It selects only Cornell's `Undergraduate Programs` and `Undergraduate Minors` index sections (excluding graduate and professional sections) and deduplicates repeated identical links, and requests each approved program page sequentially. It writes a candidate JSON file under `data/catalog/candidates/` and prints the coverage findings. If the index has no approved links, or every program page fails retrieval/parsing, it reports that failure and writes no candidate. The error includes the HTTP status or failure type when available. It does not modify the active catalog. Failed or incomplete retrieval leaves the active snapshot unchanged.

## Inspection and review

Inspect a saved candidate with:

```text
.venv/Scripts/python scripts/catalog_workflow.py inspect data/catalog/candidates/<candidate-id>.json
```

The team can review all findings together, then record one explicit bulk acceptance:

```text
.venv/Scripts/python scripts/catalog_workflow.py approve-all data/catalog/candidates/<candidate-id>.json
```

This writes a review decision under `data/catalog/review-decisions/`, with an `explicitly_accepted` disposition for every finding. It refuses to overwrite an existing decision. Bulk acceptance records the team's review; it does not inspect, resolve, or change candidate findings, and it does not activate the candidate. To prepare a decision with individual dispositions instead, inspect missing, duplicate, invalid, uncertain, and legacy findings against their source citations and create a review JSON with one `resolved` or `explicitly_accepted` disposition for every finding. A rejection or any unresolved finding blocks activation.

## Activation and rollback boundary

After the team completes the review, run:

```text
.venv/Scripts/python scripts/catalog_workflow.py activate data/catalog/candidates/<candidate-id>.json path/to/review-decision.json
```

Activation validates the decision and atomically replaces `data/catalog/active.json`. Runtime services receive only the read-only `CuratedProgramRepository`. Keep prior reviewed snapshots in version control or a separate backup before activation if rollback history is needed. Student profiles, plans, conversations, and quiz answers do not belong in candidate, review, or active catalog files.

## Current data state

No active snapshot is generated as part of code generation. An incomplete or uncertain scrape must remain a candidate until a human has reviewed and disposed every finding.
