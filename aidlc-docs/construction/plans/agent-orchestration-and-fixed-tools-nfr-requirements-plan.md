# NFR Requirements Plan: Agent Orchestration and Fixed Tools

> **Superseded model baseline (2026-12-12):** This approved plan's local model, no-hosted-model, and local-only student-data constraints are historical. Current Unit 3 requirements target hosted Ollama Cloud `gemma4:31b`; the original questions and answers remain in the record of the prior decision.

## Plan Status

**Hosted revision approval reconciliation (2026-12-12):** The team confirmed on 2026-12-12 that the hosted revisions had already been approved but that AI-DLC omitted the approval from its record, and explicitly reaffirmed approval now. The earlier approval time was not supplied; the current confirmation is recorded in audit.md.

The NFR requirements and tech-stack decisions were explicitly approved by the team on 2026-12-11. The existing Python/Ollama stack and project-wide targets are the baseline; no new service or dependency is proposed.

## Unit Context

- **Unit:** Unit 3 — Agent Orchestration and Fixed Tools.
- **Scope:** Conversation orchestration, fixed tool dispatch, evidence-grounded placement quiz/key/rubric generation, and the dedicated advisory Plan Evidence Review Agent. The plan's local Ollama assumption is superseded by hosted Ollama Cloud `gemma4:31b`.
- **Dependencies:** Unit 1 source records/interfaces; Unit 2 typed planning and placement evaluation contracts; Unit 4 conversation/session interface; hosted Ollama Cloud `gemma4:31b` (superseding the original local model assumption).
- **Approved cross-unit targets at plan time:** Simple lookups under 30 seconds and complete multi-semester plans under 180 seconds on a typical team laptop; one plan-review call with a maximum 30-second timeout inside the overall plan budget; citation and tool-selection quality targets; at least 15 model-quality scenario topics; privacy and no student-content logging/persistence; deterministic code coverage targets. The later hosted Gemma decision supersedes the original local-model assumption. The current 19-item artifact is an inventory checklist, not an executable evaluation suite or scored result set.

## Execution Steps

- [x] Read the approved Unit 3 Functional Design, project NFRs, Technical Environment, and applicable Security/PBT extension rules.
- [x] Assess Unit 3 performance, grounding/evaluation, resource bounds, privacy/security, local model availability/failure, maintainability, and test isolation against existing project targets.
- [x] Create targeted NFR clarification questions for quiz-generation latency, local-model fallback, and agent-turn time budgeting with no numeric tool-call cap.
- [x] Analyze answers for consistency with the approved local-only architecture, Unit 3 design, and existing project NFRs.
- [x] Create Unit 3 `nfr-requirements.md` and `tech-stack-decisions.md`; reuse existing dependencies and services unless the team explicitly approves a change.
- [x] Record extension compliance, traceability, and validation.
- [x] Obtain explicit team review approval (team approved on 2026-12-11).
- [x] Record the team’s confirmation of prior hosted Gemma revision approval and current reaffirmation on 2026-12-12; close the approval-record omission.

## Extension Applicability

- **Security Baseline (limited prototype scope):** Applies to fixed tools, local-only model/source boundaries, data minimization, untrusted text, failure disclosure, and safe logging.
- **Resiliency Baseline:** N/A; disabled by the team's recorded decision.
- **Property-Based Testing (partial):** PBT-09 is relevant to framework reuse; selected orchestration invariants may guide tests later. Model-generated quiz/reviewer quality is evaluated with scenarios, not treated as a deterministic property oracle.
