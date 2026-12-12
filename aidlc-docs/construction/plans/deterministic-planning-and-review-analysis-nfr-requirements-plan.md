# NFR Requirements Plan: Deterministic Planning and Review Analysis

## Scope

Define Unit 2 performance, privacy/security, maintainability, and testability requirements for placement-answer evaluation, requirement mapping, plan validation/assembly, and local review sentiment. Reuse approved project-wide targets and the established Python stack unless a verified gap requires a question. The team also requested a separate Unit 3 advisory plan review; its scenario checklist must distinguish review topics from deterministic validation, without implying an executed evaluator.

## Plan

- [x] Read the explicitly approved Unit 2 Functional Design and review-question answers, project requirements, Technical Environment, Unit 1 NFR artifacts, and extension configuration.
- [x] Carry forward approved project-wide constraints: local-only processing, no student-data persistence/logging, Python 3.12+/Pydantic/pytest/uv, 80% line and 70% branch coverage targets, and selective Hypothesis use.
- [x] Assess applicability: limited prototype Security Baseline applies to bounded student inputs and privacy; Resiliency Baseline is disabled; partial PBT applies to selected pure mapping, validation, and assessment invariants.
- [x] Identify the Unit 2-specific NFR ambiguity: placement answer-evaluation response time, excluding Unit 3 quiz generation/delivery, quiz-taking, and the separate plan-review call, and Unit 4 rendering.
- [x] Create the focused NFR clarification question file.
- [x] Incorporate option B: placement answer evaluation completes within 5 seconds on a typical team laptop after completed answers and evidence are available; quiz generation/delivery, quiz-taking, rendering, and the separate Unit 3 plan-review call are excluded.
- [x] Generate Unit 2 `nfr-requirements.md` and `tech-stack-decisions.md`.
- [x] Validate consistency, content, and extension compliance; present artifacts for explicit review approval.
- [x] Receive explicit team approval of the Unit 2 NFR Requirements artifacts on 2026-12-11; record approval and advance to NFR Design.
> **Model-change update (2026-12-12):** The local-only processing and no-student-data-transfer assumptions recorded below predate the selected hosted Ollama Cloud `gemma4:31b` reviewer. Unit 2 remains deterministic and makes no model call; Unit 3 may send task-relevant context to the hosted model under the current requirements.
