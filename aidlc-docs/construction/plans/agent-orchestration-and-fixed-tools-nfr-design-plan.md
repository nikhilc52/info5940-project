# NFR Design Plan: Agent Orchestration and Fixed Tools

> **Superseded model baseline (2026-12-12):** This approved plan records the earlier local `qwen3:8b` inference and local-only student-data assumptions. Current Unit 3 NFR design uses hosted Ollama Cloud `gemma4:31b`, with task-relevant context transmission and prompt-requested JSON validated against typed contracts.

## Plan Status

**Hosted revision approval reconciliation (2026-12-12):** The team confirmed on 2026-12-12 that the hosted revisions had already been approved but that AI-DLC omitted the approval from its record, and explicitly reaffirmed approval now. The earlier approval time was not supplied; the current confirmation is recorded in audit.md.

Unit 3 NFR Requirements and tech-stack decisions were explicitly approved on 2026-12-11. The deadline clarification was answered, and the team explicitly approved the NFR Design on 2026-12-11. Subsequent Code Generation and Build and Test are complete; Operations remains intentionally unstarted.

## Unit Context

- **Unit:** Unit 3 — Agent Orchestration and Fixed Tools.
- **Inputs:** Approved Unit 3 NFR Requirements, tech-stack decisions, Functional Design artifacts, and in-process Unit 1/2/4 boundaries.
- **Core constraints:** 30-second quiz-generation/quick-lookup budgets; 180-second full-plan budget; one reviewer call capped at 30 seconds; no numeric tool-call cap; qwen3:8b only; no automatic retry/fallback; typed fixed tools; evidence preservation; local-only student data.

## Execution Steps

- [x] Read approved Unit 3 NFR and Functional Design artifacts, project architecture, and applicable Security/PBT rules.
- [x] Evaluate resilience patterns; account for approved no-retry/no-fallback behavior and typed unavailable/inconclusive outcomes.
- [x] Evaluate scalability and availability; local single-user scope makes distributed scaling/failover patterns N/A.
- [x] Evaluate performance patterns and deadline propagation for quick lookups, quiz generation, full plans, and the reviewer call.
- [x] Evaluate security patterns for fixed tool allowlists, typed validation, prompt/data separation, privacy, and safe error mapping.
- [x] Resolve the end-to-end budget-expiration behavior question.
- [x] Create `nfr-design-patterns.md` and `logical-components.md` with responsibilities, interactions, failure paths, and extension compliance.
- [x] Reconcile NFR Design with the approved NFR/Functional Design; review consistency and extension applicability.
- [x] Obtain explicit team approval (team approved on 2026-12-11).
- [x] Record the team’s confirmation of prior hosted Gemma revision approval and current reaffirmation on 2026-12-12; close the approval-record omission.

## Extension Applicability

- **Security Baseline (limited prototype scope):** Applies to tool boundaries, local-only model use, input/output validation, privacy, and safe failures.
- **Resiliency Baseline:** N/A; disabled by the team's recorded decision. The NFR-approved no-retry/no-fallback policy remains mandatory.
- **Property-Based Testing (partial):** NFR-Design patterns preserve deterministic testable boundaries; selected properties/generators belong to implementation. PBT-09 uses the existing approved Hypothesis dependency.
