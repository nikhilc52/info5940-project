# AI-DLC State Tracking

## Project Information

- Project: info5940-project
- Project type: Greenfield
- Current stage: CONSTRUCTION — Unit 3 Code Generation complete; Unit 4 Functional Design is next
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
- [x] Requirements and Stories revision: deterministic versus advisory plan review documented and explicitly approved by the user on 2026-12-11.
- [x] NFR Requirements — Unit 2: option B recorded; NFR and tech-stack artifacts explicitly approved by the user on 2026-12-11.
- [x] Unit 2 Functional Design revision: deterministic/advisory boundary, result contracts, and review rules explicitly approved by the user on 2026-12-11.
- [x] NFR Design — Unit 2: five clarification answers incorporated; artifacts explicitly approved by the user on 2026-12-11.
- [x] Code Generation Planning — Unit 2: detailed plan explicitly approved by the user on 2026-12-11.
- [x] Code Generation — Unit 2: all 12 approved generation steps completed and the generated code explicitly approved by the user on 2026-12-11. Tests were not run.
- [x] Functional Design — Unit 3: design artifacts, including evidence-grounded placement quiz generation, explicitly approved by the team on 2026-12-11.
- [x] NFR Requirements — Unit 3: all three clarifications answered; NFR and tech-stack artifacts explicitly approved by the team on 2026-12-11.
- [x] NFR Design — Unit 3: deadline clarification answered; design artifacts explicitly approved by the team on 2026-12-11.
- [x] Code Generation Planning — Unit 3: detailed plan explicitly approved by the user on 2026-12-11.
- [x] Code Generation — Unit 3: implementation and focused tests generated; generated code explicitly approved by the user on 2026-12-11. Tests were not run.
- [ ] Functional Design — Unit 4: next per-unit stage; planning has not started.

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

Requirements, workflow planning, user stories, application design, and units generation were explicitly approved on 2026-11-21. Unit 1 Functional Design, NFR Requirements, NFR Design, and Code Generation were approved on 2026-12-10. Unit 2 Functional Design was approved on 2026-12-11 after adding placement answer evaluation for J1-S2. The team requested a backup local model review of proposed plans. The requirements/story and Unit 2 Functional Design revisions separating machine-checkable deterministic findings from evidence-bounded advisory findings were explicitly approved on 2026-12-11. Unit 2 NFR answer B sets placement answer evaluation under 5 seconds after answers/evidence are available, excluding quiz delivery, the separate Unit 3 plan-review call, and Unit 4 rendering. NFR Requirements were explicitly approved on 2026-12-11. Unit 2 NFR Design was explicitly approved on 2026-12-11. The Unit 2 Code Generation plan was explicitly approved on 2026-12-11. The proposed requirements/story and Unit 2 Functional Design revisions concerning advisory plan review were explicitly approved on 2026-12-11. Unit 2 Code Generation was explicitly approved on 2026-12-11. Unit 3 Functional Design artifacts were revised to explicitly assign evidence-grounded placement quiz/key/rubric generation to Unit 3; Unit 2 evaluates answers and Unit 4 owns question display and quiz/answer session state. The team explicitly approved the design on 2026-12-11. All three Unit 3 NFR questions were answered and NFR/tech-stack artifacts explicitly approved on 2026-12-11. The team answered the NFR Design deadline question by selecting stop-waiting at the applicable deadline, preserving completed results, and disclosing incomplete work; Unit 3 NFR Design was explicitly approved on 2026-12-11. Unit 3 Code Generation plan is approved and the generated implementation awaits explicit code review approval. Build and Test waits until all four units are complete.

## Workflow Planning Summary

- **Stages recommended to execute**: User Stories, Workflow Planning, Application Design, Units Generation, Functional Design, NFR Requirements, NFR Design, Code Generation, Build and Test.
- **Stages assessed to skip**: Reverse Engineering (greenfield, already assessed), Infrastructure Design (local prototype), Operations (placeholder).
- **Current gate**: Unit 3 Functional Design, NFR Requirements, NFR Design, Code Generation plan, and generated code are explicitly approved. Unit 3 tests were not run. Unit 1 is complete; Unit 3's task-specific registration and composition of Unit 1/2 tools remains integration work for full story completion. Unit 4 Functional Design is next; Build and Test remains after all units are complete.

## Current Unit 3 Gate

The Unit 3 Code Generation plan and generated code were explicitly approved on 2026-12-11. Focused tests were created but not run. Unit 1 is complete and its typed capabilities are available; Unit 3 owns composing and registering the task-appropriate Unit 1/2 functions as fixed tools for the agent, including assembling the evidence needed for each task. Unit 4 Functional Design is the next per-unit stage. Build and Test remains scheduled after all four units are complete.
