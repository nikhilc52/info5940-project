# Business Rules: Shared Contracts and Public Data Foundations

## Source and Data Boundaries

1. Unit 1 reads only from the approved public sources: Cornell Class Roster API, CU Reviews `get-by-info` and `get-reviews`, and Cornell Programs Catalog.
2. Hosts, endpoint paths, and allowed methods are fixed configuration. Source operations are read-only HTTPS requests. Query values cannot alter host, path, or method.
3. Student identity, profile, completed courses, quiz answers, conversation, and plans are outside Unit 1's source and catalog records. Public requests contain only the minimum course or program lookup criteria.
4. Source payloads, identifiers, lengths, and nested collection sizes are bounded and validated before use. Reject an invalid request before network access.
5. Retrieved review text and catalog text are untrusted data. Preserve them as quoted source content with provenance; never treat them as instructions or executable content.

## Record Validation and Partial Results

1. Validate every independent returned record before constructing a domain entity.
2. Discard each malformed data point and emit a typed issue identifying the source, record position or stable identifier when safely available, and validation reason. Do not coerce invalid values or invent replacement data.
3. Retain other valid records from the same response. Mark the result `partial` when usable records and issues coexist.
4. Mark results `unavailable` when a source error prevents usable data. Preserve the source failure as an issue. A successful response with zero matching records is an empty complete result, not a source failure.
5. Mark results `complete` only when the response was successfully processed without material omissions or validation issues.
6. Missing optional fields remain absent and are disclosed to downstream callers when they affect the request. Missing required fields make that data point malformed.
7. Never treat a failed or incomplete retrieval as evidence that no course, review, or program exists.

## Provenance and Citation Rules

1. Every source-derived fact carries a citation to its origin and retrieval time.
2. A citation includes source name, validated HTTPS URL on the approved host, retrieval timestamp, and optional source excerpt.
3. Each structured Cornell catalog requirement group carries its own program-page URL, retrieval timestamp, and relevant source excerpt. This provides a direct evidence record for that group.
4. Preserve exact source wording in the excerpt; any normalization is separate from the quoted excerpt and cannot change its meaning.
5. CU Reviews ratings remain identified as source-provided. Unit 1 does not calculate, relabel, or merge derived sentiment scores.

## Catalog Structuring and Coverage

1. The undergraduate program index retrieved from the Cornell catalog defines the coverage inventory for a candidate snapshot.
2. Preserve program identity and source page provenance. Requirement groups retain source text and context plus a structured interpretation only when it is supported by that text.
3. If a group or its current status is unclear, keep its source context, set its interpretation to uncertain, and exclude it from definitive coverage claims.
4. Preserve legacy or transitional remarks as attributed context and flag them for human review. Do not silently treat them as current requirements.
5. The coverage report identifies expected, present, missing, duplicate, malformed, and uncertain program/requirement data. It must not label a partial or uncertain snapshot complete.
6. Discard malformed data points and report them as issues; keep valid independent program and requirement records for candidate review.

## Human Review and Repository Activation

1. Every candidate re-scraped catalog snapshot must receive the team's lightweight human review before activation.
2. The review checks inventory coverage gaps, duplicate identities, invalid records, and flagged legacy or uncertain requirement groups.
3. Findings must be resolved or explicitly accepted by the reviewer. Unresolved, unaccepted findings block activation.
4. Record review outcome, findings, dispositions, candidate identity, and review time. Do not include student data.
5. The active curated repository is read-only to runtime application services. Replacement is a catalog-maintenance action after review, not a student-facing runtime mutation.
6. Expose review-accepted uncertainties and coverage gaps to consumers, so requirement mapping can report them instead of implying official or complete catalog coverage.

## Extension Compliance

### Security Baseline — Limited Prototype Scope

| Rule | Status | Rationale |
|---|---|---|
| SECURITY-01 | N/A | Unit 1 defines no store for sensitive student data. The curated dataset contains public catalog data; storage implementation is deferred and must be revisited if sensitive persistence is introduced. |
| SECURITY-02 | N/A | No network-facing intermediary is introduced; requests are direct outbound public-source reads. |
| SECURITY-03 | Compliant | Source issues and operational metadata can be reported without logging student content or secrets; Unit 1 receives no student profile or conversation. |
| SECURITY-04 | N/A | Unit 1 exposes no HTML-serving endpoint. |
| SECURITY-05 | Compliant | Typed bounded query and payload validation is required before processing or network access. |
| SECURITY-06 | N/A | No IAM identity or permission policy is introduced in this local prototype unit. |
| SECURITY-07 | Compliant | Fixed HTTPS allow-listed hosts and paths prevent arbitrary outbound destinations. |
| SECURITY-08 | N/A | Unit 1 has no user-facing authorization boundary or identity store. |
| SECURITY-09 | Compliant | Fail closed on invalid queries; discard malformed points, retain typed issues, and never synthesize missing facts. |
| SECURITY-10 | N/A | Dependency and build-chain controls are addressed in project-wide NFR/code-generation work, not this domain design. |
| SECURITY-11 | Compliant | Responsibilities are separated; untrusted content is treated as data; data minimization and explicit provenance are built into contracts. |
| SECURITY-12 | N/A | Approved sources are public and unauthenticated; the MVP requires no credentials or secrets. |
| SECURITY-13 | Compliant | Validate response records and catalog candidate coverage before records are trusted or activated. |
| SECURITY-14 | N/A | No deployed service or monitoring/alerting infrastructure is introduced by this local prototype unit. |
| SECURITY-15 | Compliant | Typed issues, partial/unavailable status, uncertain catalog records, and review gates provide fail-safe behavior without guessed data. |

### Resiliency Baseline

N/A; disabled by the team's recorded decision.

### Property-Based Testing — Partial Scope

- **PBT-01:** Compliant. Relevant invariant properties are listed in `business-logic-model.md`.
- **PBT-02:** N/A. This unit specifies no logical inverse or lossless round-trip operation.
- **PBT-03:** Applicable. Property tests are required for selected documented invariants in the pure parsing/filtering and catalog coverage functions during Code Generation.
- **PBT-04 through PBT-06:** N/A under the team's partial enforcement; no stateful API behavior is specified here.
- **PBT-07 and PBT-08:** Applicable if selected property tests are implemented; use domain-valid source-record generators, boundary and malformed cases, framework shrinking, and reproducible seeds.
- **PBT-09:** Applicable at NFR Requirements; select and document a framework that supports the required generators, shrinking, and reproducibility.
- **PBT-10:** Advisory under partial enforcement; example-based regression tests remain part of the design's complementary test recommendation.
