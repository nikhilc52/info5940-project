# Unit 1 Code Generation Summary

## Package

Application code is under `src/shared_contracts_and_public_data_foundations/`. The package exposes immutable Pydantic contracts, bounded `CourseQuery` and `CourseIdentityQuery`, course and review records, Cornell Roster and CU Reviews adapters, a Cornell Programs Catalog parser, and catalog candidate/repository operations.

## Source behavior

- Cornell Roster reads the fixed `classes.cornell.edu` endpoint, validates each course independently, preserves valid records when another record is malformed, and returns typed completeness and issues.
- CU Reviews uses the approved sequential JSON POST routes `get-by-info` and `get-reviews`. The identity adapter accepts the returned course identifier as either the current Mongo document `_id` or the older `courseId` alias. Review prose is read from the current `text` field, with `reviewText` and `review` retained as compatibility aliases; review text is bounded and marked untrusted. Citations link to the human-readable course review page while API requests remain on the approved POST routes. Either route's HTTP 404 is `unavailable`; only the Cornell Class Roster determines Cornell course existence. Source ratings remain distinct from any derived sentiment.
- Cornell Programs Catalog reads only `catalog.cornell.edu/programs/` paths using `curl_cffi` Chrome 120 impersonation; it retains certificate verification, disables redirects, and keeps source-specific pacing/retry bounds. It includes Cornell's undergraduate program and undergraduate minor sections only, excluding graduate and professional sections. It deduplicates identical program links repeated in Cornell navigation while reporting conflicting URLs for a single identifier. It retains page citations and excerpts, flags ambiguous requirement groups, and reconciles candidate records against the retrieved program index.
- Requests are sequential, certificate verified, fixed host/path, and bounded by response size and per-attempt timeout. Course lookups accept one caller-created monotonic deadline and adapters propagate the remaining time.

## Catalog maintenance

The read-only runtime repository also searches program titles and IDs locally and returns a bounded set of matching records. Agent callers should use this search or exact ID lookup instead of passing the full catalog to the model.

Run `.venv/Scripts/python scripts/catalog_workflow.py refresh` to write an unreviewed candidate and coverage report under `data/catalog/candidates/`. Inspect it with the `inspect` command, prepare a separate review decision JSON containing a disposition for every finding, then use `activate` to atomically replace `data/catalog/active.json`. Refresh never activates data. No starter production catalog is included.

## Dependencies and tests

Direct runtime dependencies, including `curl_cffi` for the catalog's verified Chrome 120 impersonated transport, are pinned in `pyproject.toml`; development dependencies include pytest, Hypothesis, and respx. Exact transitive resolutions are committed in `uv.lock`. Run `uv audit --locked` as the dependency vulnerability scan before building or updating dependencies. Tests and representative source-shape fixtures are under `tests/unit1/` and `tests/fixtures/public_sources/`; the fixtures are bounded examples for parser tests, not a reviewed production catalog. Tests are generated only; they were not executed during Code Generation.

## Story traceability

This unit supplies cited roster/review and program requirement facts for J1-S3, J1-S4, J1-S6, J2-S1 through J2-S3, J2-S5, J2-S6, and J3-S1. Mapping, plan validation, sentiment derivation, agent behavior, and UI remain assigned to later units.

## Known limits

Catalog HTML parsing intentionally preserves source groups as excerpts and marks ambiguous language for human review; it does not determine official requirement equivalency. A real retrieved snapshot must be reviewed before activation. The adapters do not contact any source during test execution.

