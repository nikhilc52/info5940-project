# Technology Stack Decisions: Shared Contracts and Public Data Foundations

## Decisions

| Area | Decision | Rationale and constraints |
|---|---|---|
| Language and runtime | Python 3.12+ | Required by the approved Technical Environment; use the project-pinned Python version. |
| Data validation | Pydantic 2.12 | Required project library; use typed bounded models at query and source-record boundaries. |
| HTTP | `httpx` 0.28 for course sources; `curl_cffi` 0.17.1 for Cornell Programs Catalog | `httpx` is used for roster and CU Reviews. A verified direct-source experiment found Cornell catalog pages return HTTP 200 with HTML using `curl_cffi` `impersonate="chrome120"`, while the prior transport returned an empty HTTP 202. Keep the impersonated transport restricted to the fixed catalog host/path, with certificate verification, redirects disabled, 10-second timeout, injectable client, source pacing, and the existing retry bound. Pin `curl_cffi` as a runtime dependency and update the lockfile. This is a targeted transport substitution after the previous HTTP client consistently received empty HTTP 202 responses from Cornell's catalog edge; only `programs_catalog.py` uses browser impersonation. |
| Unit and integration tests | `pytest` 9.2 | Required project test runner. Mock public-source HTTP calls; do not scrape live sources in routine tests. |
| Property-based testing | Hypothesis, team-approved development dependency | The team selected and approved Hypothesis in Unit 1 NFR Question 2. It integrates with pytest and provides strategies, shrinking, and reproducibility for selected pure invariants. Add as a pinned development dependency and commit the updated lockfile. |
| Dependency management | `uv`, `pyproject.toml`, committed `uv.lock` | Required by the Technical Environment. Pin direct dependency versions. Hypothesis adds no service, credential, paid-tier, or cloud requirement. |

## HTTP Retry Policy

Apply at most one retry for transient connection errors, HTTP 429, or HTTP 5xx. Every attempt has a 10-second timeout. Respect `Retry-After` and source-specific published terms, scraping/access guidance, and rate limits. Retry only if the delay and second attempt fit within the remaining simple-lookup budget under 30 seconds. Otherwise stop and return the appropriate typed source issue/result status. Do not retry other status codes, validation failures, or requests that source policy prohibits. Retries count toward rate limits; roster requests remain paced to no more than one per second. Do not bypass access restrictions or scrape disallowed paths.

## Dependency Approval Record

Hypothesis is not listed in the original required or preferred framework table. The team's answer to NFR Question 2 explicitly approves its addition as a development dependency alongside pytest, satisfying the project's majority-approval gate as recorded for this workflow. The exact version shall be selected and pinned when the dependency manifest is generated; this stage does not invent a version or modify project code/dependency files.

## Deferred Implementation Details

Concrete response-size and record-count limits shall be chosen from the approved source contracts and encoded in validation schemas during implementation planning. Live endpoint behavior shall not be used to weaken the approved source-policy, failure-disclosure, citation, or under-30-second lookup requirements.
