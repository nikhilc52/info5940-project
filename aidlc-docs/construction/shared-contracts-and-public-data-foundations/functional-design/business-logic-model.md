# Business Logic Model: Shared Contracts and Public Data Foundations

## Purpose and Boundary

Unit 1 supplies validated public course, review, and program requirement facts through typed records. It owns source retrieval, response parsing, provenance, candidate catalog validation, and the read-only curated program repository. It does not map courses to requirements, validate plans, hold student profiles, choose tools, or make official academic decisions; those responsibilities belong to later units or Cornell advisors.

## Source Result Lifecycle

1. A caller supplies a bounded typed query. The adapter maps it only to the configured HTTPS host and approved endpoint; a caller or model cannot supply a host or arbitrary path.
2. The adapter validates the query before network I/O, requests public read-only data, and records the retrieval time.
3. The response parser examines each returned data point. It emits typed records for valid points and drops malformed points while adding a typed issue for each dropped point. It never fills missing fields with guesses.
4. The adapter returns valid data together with citations and issues. Completeness is `complete` when all expected records were parsed, `partial` when some valid records remain alongside issues, and `unavailable` when no usable result exists because the source failed or supplied no usable data. An empty valid search result is distinguished from source failure.
5. Downstream services can use only returned typed records. Issue details and citation provenance travel with them so callers can disclose uncertainty or missing data.

The adapter treats source review text as untrusted content. It is retained only as source data for local analysis, never interpreted as executable instructions. Unit 1 does not send any student profile, plan, or conversation to public endpoints.

## Cornell Class Roster Flow

`CourseQuery` identifies a requested semester and bounded search criteria. The roster adapter queries the fixed Cornell Roster API host, validates the response envelope and each course record, and returns typed course facts with a citation. Fields such as instructor, credits, meeting times, prerequisites, forbidden overlaps, descriptions, and offering context are optional when absent at the source. Missing fields produce issues where relevant; the adapter does not infer them. Only data actually returned for a term can be represented as a confirmed offering for that term.

## CU Reviews Flow

Course identity is resolved through the configured CU Reviews `get-by-info` endpoint. The approved identity is then used with `get-reviews`; neither endpoint can be redirected by query data. Each review is validated independently. Valid review records retain a source citation and an untrusted-text marker. Malformed review points are omitted and reported. Source ratings remain source-provided values; locally derived sentiment is owned by Unit 2 and must not be conflated with these records.

## Catalog Candidate Lifecycle

1. Retrieve the Cornell Programs Catalog undergraduate program index and preserve its citation and retrieval time. This index is the expected inventory for coverage.
2. For each listed program, retrieve its program page and extract structured requirement groups. Preserve the source wording and context per group. Each group's citation contains the program-page URL, retrieval time, and relevant source excerpt, as selected in clarification answer 4.
3. When a requirement grouping or current status cannot be determined confidently, preserve the source text, mark the structured interpretation uncertain, and exclude it from definitive coverage claims. Legacy or transitional remarks stay attributed to their source context and are not treated as current requirements without review.
4. Validate the candidate against the index. Report missing programs, duplicate IDs, malformed records, uncertain groups, and legacy remarks as findings. Malformed catalog data points are discarded with issues; valid independent points remain available for review.
5. A reviewer performs a light check of coverage gaps, duplicates, invalid records, and flagged legacy or uncertain requirements. The reviewer resolves findings or explicitly accepts them. The review records the candidate identifier, decision, findings, dispositions, and review time; it contains no student data.
6. Only a reviewed candidate whose findings are resolved or explicitly accepted can replace the active curated snapshot. The active repository is read-only to runtime application services. Its coverage report exposes expected, present, missing, uncertain, and review-accepted data so downstream mapping cannot imply completeness when it is absent.

## Testable Properties

- **Invariant — adapter filtering:** Every emitted record passes its entity validation; every malformed data point is absent from output and represented by an issue. Valid independent data points are retained when another point is malformed.
- **Invariant — source isolation:** Parsed records and citations derive only from the configured source response and configured host. Invalid queries fail before network access.
- **Invariant — catalog inventory accounting:** Each expected program ID is accounted for as present, missing, or duplicated/invalid in the coverage report; no ID outside the retrieved catalog index is silently added to the expected inventory.
- **Invariant — uncertainty exclusion:** A requirement marked uncertain is not counted as definitively satisfied/covered by the catalog snapshot's definitive coverage totals.
- **Invariant — review before activation:** An unreviewed candidate, or one with unresolved unaccepted findings, cannot become the active curated snapshot.

PBT-01 applies to these pure transformations and predicates. PBT-03 applies to the documented invariants and requires property tests for the selected pure functions during code generation. Example-based tests remain necessary for known source shapes, malformed payload regressions, and business-critical catalog review outcomes. No serialization/parse inverse is specified here, so PBT-02 is N/A. The framework and generated-data strategy are selected in NFR Requirements; PBT-07 and PBT-08 apply if property tests are selected, and PBT-09 applies to that framework selection.
