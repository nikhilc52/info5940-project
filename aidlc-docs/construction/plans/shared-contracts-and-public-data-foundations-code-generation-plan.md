# Code Generation Plan: Shared Contracts and Public Data Foundations

## Plan Status

Part 2 — Generation. This document is the single source of truth for Unit 1 Code Generation. The team explicitly approved the complete plan on 2026-12-10. Tests are generated but not executed until Build and Test.

## Unit Context

- **Project type:** Greenfield, multi-unit monolith; all runtime modules remain in one local Python application.
- **Workspace root:** `C:/Users/nikhi/OneDrive/Documents/GitHub/info5940-project`.
- **Application code location:** `src/shared_contracts_and_public_data_foundations/`.
- **Test location:** `tests/unit1/`; public response fixtures under `tests/fixtures/public_sources/`.
- **Documentation location:** `aidlc-docs/construction/shared-contracts-and-public-data-foundations/code/`.
- **Unit 1 responsibility:** Shared typed contracts, public source adapters, provenance and validation, catalog candidate coverage/review, and a read-only curated program repository.
- **Dependencies:** No earlier implementation unit. Unit 2 will consume Unit 1 contracts and data. Unit 3 and Unit 4 consume these capabilities through Units 2/3 respectively. Use direct typed Python calls.
- **External access:** Only approved public Cornell Roster, CU Reviews, and Cornell Programs Catalog endpoints over read-only HTTPS. No Cornell login, student data, hosted LLM, or arbitrary URL access.
- **Course existence:** The Cornell Class Roster is authoritative for whether a course exists. CU Reviews lookup failures or 404 responses describe CU Reviews availability only and do not establish course existence or nonexistence.
- **Approved stack:** Python 3.12+, Pydantic 2.12, `httpx` 0.28, `pytest` 9.2, `uv`; Hypothesis is approved as a pinned development dependency. Use existing preferred `respx` and Beautiful Soup 4 with `lxml` where appropriate. `curl-cffi` was added after a read-only Cornell smoke test confirmed Chrome 120 impersonation returns index/page HTML where the prior client received empty HTTP 202 responses.
- **NFR design constraints:** Sequential calls; one monotonic deadline for a complete simple lookup passed through adapter calls; per-adapter 10-second maximum attempt timeout, one eligible retry, policy/rate handling, and independent source controls; no cross-operation cache, cooldown, circuit breaker, concurrent fan-out, or shared HTTP policy service.
- **Data boundary:** Student profiles, quiz answers, plans, and conversations stay out of Unit 1 requests, logs, and catalog records. Public-source text is untrusted data.

## Story Traceability

Unit 1 provides shared foundations for all stories using public course, review, or program data. Its direct story support is:

- **J1-S3:** Source-grounded course and review information.
- **J1-S4:** Course and requirement facts with citations for four-semester planning.
- **J1-S6:** Fixed public-source boundary and separation from student session data.
- **J2-S1, J2-S2, J2-S3:** Curated major/minor requirements and validated course data.
- **J2-S5, J2-S6:** Economics major-change and ORIE graduation-requirement source facts.
- **J3-S1:** Cited course details and review records.

Unit 1 does not implement mapping, plan validation, sentiment analysis, agent decisions, placement assessment, or UI behavior; those remain with later units.

## Numbered Generation Steps

### Step 1 — Establish Greenfield Project Structure and Dependency Configuration

- [x] Create `pyproject.toml` with the approved Python/package settings and pinned direct dependencies: Pydantic 2.12, `httpx` 0.28 for course sources, `curl-cffi` 0.17.1 for the Cornell catalog transport, pytest 9.2, Hypothesis, and selected preferred libraries.
- [x] Create `.python-version` for Python 3.12 and configure `uv` development/test dependency groups.
- [x] Generate `uv.lock` with exact resolved dependency versions and include it in the project files for version control. This plan does not include a Git commit action.
- [x] Create/update `.gitignore` for `.venv`, local environment files, caches, and generated candidate data that should not be committed.
- [x] Create the package/test/data directories required by subsequent steps.

### Step 2 — Implement Shared Typed Contracts and Domain Records

- [x] Create `src/shared_contracts_and_public_data_foundations/__init__.py`.
- [x] Create `contracts.py` for generic `SourceResult`, `SourceCitation`, `SourceIssue`, completeness, and stable issue codes.
- [x] Create `queries.py` for bounded `CourseQuery` and `CourseIdentityQuery` types.
- [x] Create `course_models.py` and `review_models.py` for validated course, CU Reviews identity, and review records.
- [x] Create `catalog_models.py` for program index entries, requirement groups, legacy remarks, program requirement records, candidate snapshots, coverage/validation reports, review decisions, and repository-facing contracts.
- [x] Enforce immutable/typed fields, UTC timestamps, approved-host/path citation validation at the relevant source boundary, and explicit collection/text bounds. Choose documented limits that accommodate approved source contracts and prevent unbounded processing; do not silently coerce invalid data.
- [x] Keep source ratings separate from derived sentiment; do not implement sentiment scoring in Unit 1.

### Step 3 — Implement Cornell Roster Adapter

- [x] Create `src/shared_contracts_and_public_data_foundations/sources/__init__.py` and `sources/cornell_roster.py`.
- [x] Implement fixed HTTPS host/path and read-only method configuration, bounded query-to-parameter mapping, certificate-verified `httpx` requests, injectable client and monotonic clock. Require the calling operation to pass its monotonic deadline for simple lookups.
- [x] Enforce a 10-second maximum attempt timeout, one retry only for transient connection errors, HTTP 429 respecting `Retry-After`, or HTTP 5xx, the shared operation deadline, and no more than one roster request per second.
- [x] Parse the response envelope and validate records independently; preserve valid courses, emit typed issues for malformed records, and attach citations/retrieval time.
- [x] Return complete, partial, unavailable, or valid empty results without fabricating facts.

### Step 4 — Implement CU Reviews Adapter

- [x] Create `sources/cu_reviews.py` with independent endpoint allowlist, read-only calls, timeout, retry, pacing, and bounded response policy.
- [x] Implement the verified CU Reviews read flow as sequential JSON `POST` calls: send `{"subject": ..., "number": ...}` to `https://www.cureviews.org/api/courses/get-by-info`, read the current course document's `result._id` (accept legacy `result.courseId`), then send `{"courseId": ...}` to `https://www.cureviews.org/api/courses/get-reviews`; both success routes wrap data in `{"result": ...}`. Cite the human-readable `https://www.cureviews.org/course/{subject}/{number}` page while keeping retrieval on the approved API routes. Pass the same monotonic operation deadline through both calls.
- [x] Treat HTTP 404 from either CU Reviews route as an `unavailable` result with a typed CU Reviews issue; disclose the review lookup as unavailable and never infer that the Cornell course does not exist. The Cornell Class Roster remains the course-existence source of truth. This follows the team's answer in [the Code Generation clarification file](shared-contracts-and-public-data-foundations-code-generation-clarification-questions.md).
- [x] Validate each returned record independently; read current CU Reviews prose from `text` (retaining `reviewText` and `review` compatibility aliases), preserve provenance, bound and mark the text untrusted, and retain source-provided ratings without deriving sentiment.
- [x] Represent unavailable or malformed results with typed issues and completeness status.

### Step 5 — Implement Programs Catalog Retrieval and Parsing

- [x] Create `sources/programs_catalog.py` with independent approved HTTPS host/path configuration, sequential catalog requests, timeout/retry/rate controls, and bounded HTML/text processing.
- [x] Use Beautiful Soup 4 with `lxml` only if needed for approved HTML parsing; keep parsing deterministic and testable with local fixtures.
- [x] Retrieve the undergraduate program index as the candidate coverage inventory and parse each approved program page into requirement groups and legacy remarks.
- [x] Preserve exact source excerpts, page URL, retrieval timestamp, uncertainty markers, and typed issues; do not infer unclear current requirements.
- [x] Keep all outbound calls read-only and prevent caller-provided URL/host/path overrides.

### Step 6 — Implement Candidate Validation, Review Record, and Curated Repository

- [x] Create `catalog/__init__.py` and `catalog/repository.py` for candidate inventory reconciliation, duplicate/malformed/uncertain finding reports, review decision handling, and read-only runtime repository operations.
- [x] Account for every indexed program as present, missing, duplicate, or invalid; ensure counts reconcile and partial/uncertain coverage is never reported as complete.
- [x] Block activation unless a human review decision exists and each finding is resolved or explicitly accepted.
- [x] Store the active reviewed public catalog snapshot in a documented structured JSON file under `data/catalog/`; do not include student data. Keep unreviewed candidate output separate from active data.
- [x] Implement a local refresh/review/activation entry point under `scripts/` or the package CLI. It shall produce a reviewable candidate/report first and shall never auto-activate a newly scraped snapshot.
- [x] Do not invent or silently populate an incomplete production catalog. If source retrieval or candidate coverage is incomplete, leave the active snapshot unchanged and expose the status/findings.

### Step 7 — Integrate the Monotonic Operation Deadline

- [x] Add a monotonic absolute deadline parameter to source adapter entry points for simple lookups without introducing a shared request-policy component; callers must provide one deadline for the complete simple lookup.
- [x] Ensure the calling operation can create one deadline and pass it unchanged to each sequential adapter call.
- [x] Before each request, pacing wait, or retry, calculate remaining time; cap each attempt timeout at the lesser of 10 seconds and remaining budget; do not begin work or retry when the deadline cannot accommodate it.
- [x] Return typed deadline-exhaustion issues/results and preserve any valid earlier source data as partial when appropriate.

### Step 8 — Generate Contract and Model Tests

- [x] Create `tests/unit1/test_contracts.py` and `test_queries.py` for schema validation, immutable contracts, bounds, citation constraints, timestamps, and completeness semantics.
- [x] Create domain-valid Hypothesis strategies in `tests/unit1/strategies.py`.
- [x] Create `test_properties.py` for selected Functional Design invariants: malformed points are excluded with issues while valid independent points remain; catalog inventory accounting reconciles; uncertain groups do not count toward definitive coverage; unreviewed/unaccepted candidates cannot activate.
- [x] Keep example-based tests for representative source shapes, malformed regressions, empty-valid results, and business-critical catalog outcomes.

### Step 9 — Generate Adapter Tests and Public Fixtures

- [x] Add version-controlled public-source response fixtures under `tests/fixtures/public_sources/` for roster, CU Reviews identity/reviews, catalog index, and representative program pages.
- [x] Create `test_roster_adapter.py` and `test_cu_reviews_adapter.py` using `respx`/mocked `httpx`; verify no live network use, allowlist enforcement, bounded inputs, parsing, citations, retry eligibility, `Retry-After`, rate limits, deadline exhaustion, typed partial/unavailable results, and CU Reviews 404 handling without inferring Cornell course existence.
- [x] Cover malformed payloads, oversized/nested content bounds, non-retryable errors, and valid empty results.

### Step 10 — Generate Catalog Workflow and Repository Tests

- [x] Create `test_programs_catalog.py` and `test_catalog_repository.py` for index/page parsing, provenance, uncertain and legacy groups, inventory coverage, duplicates, malformed data, review dispositions, activation blocking, read-only retrieval, and no student-data persistence.
- [x] Verify refresh produces a candidate and review report without replacing the active snapshot automatically.

### Step 11 — Document Unit 1 Code and Local Data Workflow

- [x] Create `aidlc-docs/construction/shared-contracts-and-public-data-foundations/code/code-generation-summary.md` documenting package modules, public contracts, source behavior, catalog refresh/review/activation flow, dependency configuration, story traceability, and known limitations.
- [x] Create `aidlc-docs/construction/shared-contracts-and-public-data-foundations/code/local-data-and-refresh.md` documenting how to create a catalog candidate, inspect coverage/findings, record human review, activate an accepted candidate, and preserve the current active data if review fails.
- [x] Keep application code and JSON data under the workspace root and Markdown summaries under `aidlc-docs/`.

### Step 12 — Review Generation Against the Approved Plan

- [x] Check each plan deliverable exists at its exact planned path and no student data, arbitrary external host, or unapproved service/library has been introduced.
- [x] Check cross-module interfaces against Functional Design and NFR Design, story traceability, policy boundaries, deadline propagation, and extension requirements.
- [x] Do not run tests in this Code Generation pass; test execution and build verification were performed in the subsequent Build and Test stage. See its summary for final results.
- [x] Update plan checkboxes immediately as each generation step is completed and update `aidlc-state.md` progress.

## Explicit Exclusions

- Unit 2 mapping, plan validation, planning, and sentiment scoring.
- Unit 3 agent/tool orchestration and Unit 4 UI/session implementation (the original Streamlit decision is superseded by the current FastAPI revision).
- Student data persistence, hosted services, Cornell authentication, database servers, cloud resources, concurrency, cross-operation caching, circuit breakers, cooldowns, and shared HTTP policy services.
- Live-source test execution. A real catalog candidate must pass the lightweight human review before activation.

## Local Program Search Follow-up

- [x] Add bounded local search over curated program titles and IDs so runtime callers can retrieve selected records without supplying the complete catalog to the model.

## Approval Gate

This plan contains 12 numbered steps and covers Unit 1 public contracts, adapters, catalog validation/repository, source fixtures, example and selected Hypothesis tests, and documentation. Code and tests will be generated only after the team explicitly approves the complete plan. Tests will not be executed until Build and Test.
