# Academic Advising Handoff Plan

## Scope

Implement the approved FR-20 and story J3-S3 handoff in the existing Unit 3 conversation boundary. Cornell's college advising page is the fixed destination. Keep the response bounded and make the link clickable through the existing safe Markdown renderer.

## Steps

- [x] Check current source, tests, requirements, and Git history for the advising URL and verify the destination page.
- [x] Add a deterministic handoff for requests beyond the app's authority or available sources.
- [x] Add focused tests for the handoff and ordinary supported requests.
- [x] Run focused and full verification, inspect the diff, and update state and audit records.

## Stage assessment

This is an isolated correction to an approved user-facing requirement. Existing application design and Unit 3 contracts suffice; no new component, infrastructure, data model, or NFR design is needed. Security Baseline applies at the selected prototype scope through fixed destination and safe rendering. Property-Based Testing is partial; this bounded request-routing behavior uses example-based tests. Resiliency Baseline is disabled.
