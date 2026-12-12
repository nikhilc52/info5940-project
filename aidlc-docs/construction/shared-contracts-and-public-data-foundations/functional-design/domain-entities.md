# Domain Entities: Shared Contracts and Public Data Foundations

## Modeling Conventions

- Entities are immutable validated records at Unit 1 boundaries; collections are bounded.
- Identifiers are normalized only where the source contract defines a stable normalization. Preserve the original source identifier for citation and display.
- Optional source fields stay optional. Unknown or absent facts are not replaced with inferred values.
- Every timestamp is timezone-aware UTC. Every source URL is parsed and checked against the configured host allow-list before acceptance.
- `SourceResult[T]` is a typed result envelope; callers must inspect completeness and issues before making claims.

## Shared Source Contracts

### `SourceCitation`

| Field | Meaning and constraint |
|---|---|
| `source_name` | Controlled identifier for Cornell Roster, CU Reviews, or Cornell Programs Catalog. |
| `url` | Validated HTTPS URL on the configured host and approved path family. |
| `retrieved_at` | UTC retrieval time for the represented source data. |
| `excerpt` | Optional bounded verbatim source text. Required for each structured catalog requirement group. |
| `source_locator` | Optional bounded identifier or location, such as course ID, review ID, program ID, or page section. |

### `SourceIssue`

| Field | Meaning and constraint |
|---|---|
| `code` | Stable enum such as `request_invalid`, `source_unavailable`, `response_invalid`, `record_malformed`, `field_missing`, `record_duplicate`, or `catalog_uncertain`. |
| `source_name` | Source where the issue occurred. |
| `record_locator` | Optional safe identifier or response position; never include student content. |
| `message` | Bounded factual explanation, without raw sensitive data or untrusted markup. |
| `severity` | `info`, `warning`, or `error`, used for disclosure and candidate review. |

### `SourceResult[T]`

| Field | Meaning and constraint |
|---|---|
| `data` | Validated record or bounded sequence of valid records. Malformed data points are omitted. |
| `citations` | Provenance for returned data. Catalog requirement records carry their own group-level excerpt citation. |
| `issues` | Zero or more typed issues, including validation omissions and source failures. |
| `completeness` | `complete`, `partial`, or `unavailable`. Successful empty search results are `complete` with empty data. |

## Query Entities

### `CourseQuery`

Carries a required term identifier and bounded optional subject, course number, level, keyword, and supported time/credit filters. Reject invalid term formats, overlong text, unsupported filter names, and excessive filter counts before network access.

### `CourseIdentityQuery`

Carries the minimum course identity needed to resolve a CU Reviews record (for example, subject and course number). It contains no student profile or free-form conversation.

### `CourseReviewIdentity`

Validated CU Reviews course identifier and display identity returned by the approved resolver endpoint, plus citation and retrieval time. It cannot contain a host, URL override, or endpoint path.

## Public Record Entities

### `CourseRecord`

Contains source course identity, title, optional description, subject/number, credits, term, optional instructor, meeting details, prerequisites, forbidden overlaps, and other approved roster fields. Preserve field-level absence through optional values or `SourceIssue`; citation records identify the roster response and retrieval time. A record is a confirmed offering only for the term returned by the roster.

### `ReviewRecord`

Contains review identifier when available, course identity, optional source ratings and workload fields, review text, and citation. Review text is explicitly marked untrusted and is bounded. Unit 1 preserves source-provided rating values without deriving sentiment.

### `ProgramIndexEntry`

Contains stable program identifier, display name, program-page URL validated to the catalog host, and citation to the retrieved undergraduate index.

### `RequirementGroup`

Contains a stable program-local group identifier, source heading or grouping label, verbatim source requirement text, optional structured category/conditions only when supported by the source, an uncertainty status, and a group-level `SourceCitation` including the relevant excerpt. An uncertain group remains available for display/review but is excluded from definitive requirement coverage.

### `LegacyRemark`

Contains verbatim remark, page context/source locator, citation, and a status such as `requires_review`, `accepted_as_context`, or `resolved`. It does not assert that the remark is a current requirement.

### `ProgramRequirementRecord`

Contains `ProgramIndexEntry` identity, bounded collection of requirement groups and legacy remarks, page retrieval timestamp, record validation status, and issues. Duplicate program identifiers are represented as candidate validation findings, not silently merged.

## Catalog Candidate and Repository Entities

### `CatalogSnapshot`

Contains candidate ID, index retrieval time/citation, expected program ID set, parsed program records, candidate-level issues, and validation report. It is immutable after validation/review so a reviewer evaluates a stable candidate.

### `CatalogCoverageReport`

Contains inventory timestamp, expected count and identifiers, present identifiers, missing identifiers, duplicate identifiers, invalid records, uncertain groups, and legacy remarks requiring review. `complete` is true only when every expected program is represented by a valid reviewed record and no unaccepted uncertainty prevents definitive coverage; all counts reconcile to the inventory.

### `CatalogValidationReport`

Contains validation status and findings grouped into coverage gaps, duplicate identities, malformed records, uncertain requirements, and legacy remarks. Each finding points to affected program/group and relevant source citation where available.

### `CatalogReviewDecision`

Contains candidate ID, reviewer decision (`accepted` or `rejected`), review timestamp, finding dispositions (`resolved` or `explicitly_accepted`), and bounded notes. It is a lightweight maintenance record containing public catalog information only. Activation is prohibited while any finding remains unresolved and unaccepted.

### `CuratedProgramRepository`

Read-only runtime view over the currently active reviewed snapshot. Exposes exact `get_program(program_id)`, bounded `search_programs(query, max_results)` over program titles and IDs, `list_programs()` for internal repository consumers, and `coverage_report()`; agent tools use search/exact lookup and do not expose the full listing to the model. Runtime consumers cannot mutate or activate snapshots.

## Invariants

- Every constructed record has passed its Pydantic/schema validation.
- Each returned source record is traceable to a valid source citation.
- No malformed record enters `SourceResult.data`; each dropped record produces a `SourceIssue`.
- An uncertain requirement group cannot count as definitively covered.
- The candidate's expected inventory comes from the retrieved catalog index, not model-generated or user-provided values.
- Active catalog data can only come from a reviewed candidate with all findings resolved or explicitly accepted.
- These public entities contain no student profile, plan, conversation, or quiz answers.
