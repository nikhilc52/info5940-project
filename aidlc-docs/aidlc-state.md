# AI-DLC State Tracking

## Project Information

- Project: info5940-project
- Project type: Greenfield
- Current stage: CONSTRUCTION — NFR Requirements for Unit 2 (question pending)
- Scope: Develop a locally run Course AIdvisor as defined in the approved requirements and execution plan.
- Rule details resolved to: aidlc-rules/aws-aidlc-rule-details/ (standard paths absent).

## Workspace State

- Existing application code: Yes (Unit 1 generation)
- Programming languages and build system: Python 3.12+, uv, Pydantic, httpx, curl-cffi, pytest
- Reverse engineering needed: No
- Workspace root: C:/Users/nikhi/OneDrive/Documents/GitHub/info5940-project

## Code Location Rules

- Application code belongs at the workspace root, never in aidlc-docs/.
- Documentation belongs in aidlc-docs/.

## Stage Progress

- [x] Workspace Detection
- [x] Reverse Engineering assessed: skipped, no application code
- [x] Requirements Analysis: answers recorded, requirements revised, and explicitly approved
- [x] Workflow Planning: execution plan explicitly approved; User Stories, Application Design, Units Generation, and Construction are authorized
- [x] User Stories: generated personas and stories, including testable Economics major-change and ORIE graduation-requirement outcomes, explicitly approved by the user on 2026-11-21
- [x] Application Design: plan and generated artifacts explicitly approved; includes structured catalog requirements, lightweight review on every re-scrape, and derived CU Reviews sentiment scores
- [x] Units Generation: plan approved; four unit artifacts generated, validated, and explicitly approved by the user on 2026-11-21
- [x] Functional Design — Unit 1: design artifacts explicitly approved by the user on 2026-12-10.
- [x] NFR Requirements — Unit 1: artifacts explicitly approved by the team on 2026-12-10; one bounded retry policy and Hypothesis development dependency recorded.
- [x] NFR Design — Unit 1: artifacts and consistency-review clarification explicitly approved by the team on 2026-12-10.
- [x] Code Generation — Unit 1: all 12 approved generation steps completed; generated artifacts explicitly approved by the user on 2026-12-10.
- [x] Functional Design — Unit 2: all review questions answered and clarified; placement answer assessment added to the design; explicitly approved by the user on 2026-12-11.
- [ ] NFR Requirements — Unit 2: plan and performance question prepared; answer pending before final NFR artifacts.
- Construction is in progress. Unit 2 NFR Requirements is the current review gate. Unit 2 NFR Design, Code Generation, Unit 3, Unit 4, Build and Test, and Operations have not started.

## Document Setup Plan

- [x] Locate and read common AI-DLC rules and extension opt-in prompts.
- [x] Inspect repository and identify existing documentation and code.
- [x] Validate plain Markdown content, table structure, and relative links before creation.
- [x] Create Vision draft template without inventing project requirements.
- [x] Create Technical Environment draft template with observed facts and pending decisions.
- [x] Create required requirements questions and record the workflow state.
- [x] Receive and validate team answers; repair the malformed Other option formatting while preserving answers.
- [x] Synthesize requirements from the completed Vision and Technical Environment; document measurable criteria, constraints, open decisions, and extension applicability.
- [x] Receive explicit approval of requirements before marking the stage complete or advancing to Workflow Planning.

## Extension Configuration

| Extension | Enabled | Decided At |
|---|---|---|
| Security Baseline | Limited: standard prototype practices | Requirements Analysis answer 3 |
| Resiliency Baseline | No | Requirements Analysis answer 4 |
| Property-Based Testing | Partial: selected function tests; ask when test style is uncertain | Requirements Analysis answer 5 |

## Extension Applicability for This Document Setup

- Security Baseline: enabled at limited prototype-standard scope per user response. Full baseline loaded; apply relevant standard controls during later design and implementation, with applicability assessed by stage.
- Resiliency Baseline: disabled by user response; full rules not loaded.
- Property-Based Testing: partial enforcement enabled per user response. Full rules loaded; only PBT-02, PBT-03, PBT-07, PBT-08, and PBT-09 are blocking. Use PBT selectively for functions where example-based tests are difficult; ask the user when the test style is uncertain.
- Full rules loaded for the limited Security Baseline and partial Property-Based Testing selections; full Resiliency Baseline rules remain unloaded.

## Next Step

Requirements, workflow planning, user stories, application design, and units generation were explicitly approved on 2026-11-21. Unit 1 Functional Design, NFR Requirements, NFR Design, and Code Generation were approved on 2026-12-10. Unit 2 Functional Design was explicitly approved on 2026-12-11 after adding placement answer evaluation for J1-S2. Unit 3 manages the multi-turn interaction and Unit 4 owns quiz display/session state. Current stage: Unit 2 NFR Requirements. Project-wide privacy, local-only, test coverage, and approved stack requirements carry forward. One focused response-time question for Unit 2 placement answer evaluation is pending; NFR artifacts follow the answer. Build and Test waits until all four units are complete.

## Workflow Planning Summary

- **Stages recommended to execute**: User Stories, Workflow Planning, Application Design, Units Generation, Functional Design, NFR Requirements, NFR Design, Code Generation, Build and Test.
- **Stages assessed to skip**: Reverse Engineering (greenfield, already assessed), Infrastructure Design (local prototype), Operations (placeholder).
- **Current gate**: Answer the Unit 2 NFR question in `construction/plans/deterministic-planning-and-review-analysis-nfr-requirements-questions.md` before completing NFR artifacts.
