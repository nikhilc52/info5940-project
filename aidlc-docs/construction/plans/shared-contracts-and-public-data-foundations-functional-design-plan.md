# Functional Design Plan: Shared Contracts and Public Data Foundations

## Scope

Design Unit 1 from the approved unit definition, story map, requirements, and application design. The design covers typed contracts, source provenance, Cornell roster and CU Reviews adapters, Cornell catalog ingestion and validation, and the curated read-only program repository. Student data remains outside source adapters and persistent catalog records.

## Plan

- [x] Read approved requirements, stories/personas, application design, unit definition, dependency map, and story map.
- [x] Assess applicable extension settings: limited prototype Security Baseline applies; Resiliency Baseline is disabled; partial PBT applies selectively.
- [x] Draft focused clarification questions for decisions that affect Unit 1 behavior.
- [x] Resolve all clarification answers and ambiguities.
- [x] Define domain entities, field constraints, provenance, result/error contracts, and source boundaries.
- [x] Specify Cornell roster and CU Reviews request/response validation, missing-data behavior, and citation handling.
- [x] Specify catalog parsing, structured requirements, coverage validation, legacy remark treatment, candidate review, and activation rules.
- [x] Identify testable properties for relevant data transformations and note PBT applicability under the configured partial scope.
- [x] Validate cross-artifact consistency, security requirements, PBT rule applicability, and Markdown content.
- [x] Generate functional design artifacts: business-logic-model.md, business-rules.md, and domain-entities.md.
- [x] Present the design for explicit review and approval before advancing to NFR Requirements.

## Clarification Gate

All clarification questions are answered. The generated design was explicitly approved by the user on 2026-12-10 before advancing to NFR Requirements.

## Extension Compliance

- **Security Baseline (limited prototype scope):** Applicable. Design must preserve fixed HTTPS source hosts, bounded validated inputs and payloads, safe treatment of retrieved review text, provenance, and separation of public source/catalog data from student session data. Cloud IAM, production logging infrastructure, and persistent sensitive data controls are N/A to this local prototype where no such components exist.
- **Resiliency Baseline:** N/A; disabled by team decision.
- **Property-Based Testing (partial):** PBT-01 applies to identifying relevant properties; PBT-02 and PBT-03 apply only if a logical inverse or documented invariant is included. PBT-07, PBT-08, and PBT-09 apply if property tests are selected. Other PBT rules are advisory under the configured partial scope; applicability will be stated in the design.
