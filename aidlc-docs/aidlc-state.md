# AI-DLC State Tracking

## Project Information

- Project: info5940-project
- Project type: Greenfield
- Current stage: CONSTRUCTION — Build and Test complete and approved; Operations is intentionally not started at the user's direction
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
- [x] Code Generation — Unit 2: all 12 approved generation steps completed and the generated code explicitly approved by the user on 2026-12-11. Tests were not run during generation; later Build and Test covered Unit 2 and met its approved coverage targets.
- [x] Functional Design — Unit 3: design artifacts, including evidence-grounded placement quiz generation, explicitly approved by the team on 2026-12-11.
- [x] NFR Requirements — Unit 3: all three clarifications answered; NFR and tech-stack artifacts explicitly approved by the team on 2026-12-11.
- [x] NFR Design — Unit 3: deadline clarification answered; design artifacts explicitly approved by the team on 2026-12-11.
- [x] Code Generation Planning — Unit 3: detailed plan explicitly approved by the user on 2026-12-11.
- [x] Code Generation — Unit 3: implementation and focused tests generated; generated code explicitly approved by the user on 2026-12-11. Tests were not run during generation; later Build and Test covered Unit 3 and met its approved coverage targets.
- [x] Functional Design — Unit 4: all 13 clarification answers incorporated; artifacts explicitly approved by the user on 2026-12-11.
- [x] NFR Requirements — Unit 4: original and FastAPI revision artifacts explicitly approved.
- [x] NFR Design — Unit 4: original and FastAPI revision artifacts explicitly approved.
- [x] Code Generation Planning — Unit 4: original and FastAPI revision plans explicitly approved.
- [x] Code Generation — Unit 4 FastAPI: all 13 steps completed and generated code explicitly approved; the original Streamlit implementation is superseded.
- [x] Build and Test: completed and approved; final results and user-reported checks are summarized below and in the build summary.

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

The approved requirements set minimums of 80% line and 70% branch coverage for deterministic code in Units 1–3. The initial coverage measurement below target was superseded after test expansion. Final results: Unit 1 88.66% line / 70.56% branch, Unit 2 92.21% / 76.29%, and Unit 3 84.68% / 70.69%; all pass. Build and Test is complete and approved. Operations has not started, per the user's explicit instruction.
## Workflow Planning Summary

- **Stages recommended to execute**: User Stories, Workflow Planning, Application Design, Units Generation, Functional Design, NFR Requirements, NFR Design, Code Generation, Build and Test.
- **Stages assessed to skip**: Reverse Engineering (greenfield, already assessed), Infrastructure Design (local prototype), Operations (placeholder).
- **Current gate**: Build and Test is complete and approved. Operations remains unstarted at the user's explicit direction.

## Unit 4 FastAPI and Build/Test Completion

Unit 1–3 are complete. Unit 4 FastAPI Functional Design, NFR Requirements, NFR Design, Code Generation Plan, and generated code were explicitly approved on 2026-12-12. The initial Build and Test run passed its package build, 70-test suite, and dependency audit; coverage was initially short of target. After additional tests, the full 148-test suite passes and all three units meet coverage targets. The user approved Build and Test on 2026-12-12. Operations is intentionally not started.

- [x] NFR Requirements — Unit 4: artifacts explicitly approved by the user on 2026-12-11.
- [x] NFR Design — Unit 4: artifacts explicitly approved by the user on 2026-12-11.
- [x] Code Generation Planning — Unit 4: detailed plan explicitly approved by the user on 2026-12-11.
- [x] Code Generation — Unit 4 (original Streamlit version): UI code was generated under the earlier approved plan; this implementation is superseded by the team's FastAPI decision and is not the current target.
- [x] Unit 4 NFR Requirements revision — FastAPI and screenshot-guided HTML/CSS/JavaScript: artifacts approved by the user on 2026-12-12.
- [x] Unit 4 NFR Design revision — FastAPI session/API/security patterns: artifacts explicitly approved by the user on 2026-12-12.
- [x] Unit 4 Code Generation Planning revision — FastAPI implementation: detailed plan explicitly approved by the user on 2026-12-12.
- [x] Unit 4 Code Generation — FastAPI version: all 13 plan steps and requested UI refinements are complete; explicitly approved by the user on 2026-12-12.
- [x] Build and Test: package build and dependency audit pass; the expanded full suite has 148 passing tests. All Units 1–3 meet approved 80% line / 70% branch targets (U1 88.66% / 70.56%; U2 92.21% / 76.29%; U3 84.68% / 70.69%). The user reports the GitHub Actions workflow passed. Automated load testing was omitted per the Technical Environment's single-local-user rationale; manual timing checks were reported passing. Operations is intentionally not started.
## Hosted Gemma Documentation Reconciliation

- [x] Inventory current model assumptions and distinguish active documents from historical decisions/plans.
- [x] Update README, vision, requirements, technical environment, stories, application design, and dependency/flow summaries for hosted Ollama Cloud `gemma4:31b`.
- [x] Update Unit 2 and Unit 3 NFR/design documentation to describe transient task-relevant context, fixed-host requests, typed validation, deterministic scoring, and model-failure behavior.
- [x] Update Unit 4 integration requirements to disclose hosted processing while retaining local transient browser/session behavior.
- [x] Update code-generation summaries and add supersession notes to affected historical plans/questions without rewriting historical answers or checkboxes.
- [x] Preserve `audit.md` as append-only and record this reconciliation.
- [x] Complete final stale-reference and whitespace review.

Current decision: hosted Ollama Cloud `gemma4:31b` is the only supported model. The student-facing app has no login; the developer configures `OLLAMA_API_KEY` server-side. Only task-relevant academic context is sent to the fixed Ollama API host. Unit 2 remains deterministic. The current Unit 3 client already targets this hosted API. No tests were added or run during Unit 4 FastAPI code generation. The initial Build and Test run added five Unit 4 checks and passed 70 tests; later coverage work expanded the full suite to 148 passing tests and all unit targets pass. The dependency audit passes after the lxml 6.1.0 update. The user approved Build and Test; Operations remains unstarted by explicit request.

## Hosted Gemma Code Generation

- [x] Code-generation plan explicitly approved by the user on 2026-12-12.
- [x] Confirm current Unit 3 Ollama client and model composition already target hosted `gemma4:31b`; no transport rewrite was needed.
- [x] Add hosted-processing notice to the current runnable UI and update the model evaluation inventory wording.
- [x] Document server-side `OLLAMA_API_KEY` configuration and provide a credential-free `.env.example` reference.
- [x] Add direct formatting for single-tool course lookups and safe tool-status display without exposing hidden reasoning or arguments. A later UI follow-up removed the dedicated agent activity area and tool progress display; ordinary busy status remains.
- [x] Reconcile code summary, plan, state, and audit trail.
- [x] Review diff and whitespace; tests not run.
- [x] Follow up on CU Reviews sentiment feedback by mapping the current review `text` field into the typed review record and preserving older text aliases.
- [x] Follow up on citation presentation feedback by carrying nested provenance to the UI, removing inline source placeholders, and linking CU Reviews course pages in the source section.
- [x] Replace model-facing full-catalog listing with bounded local title/ID search and exact program lookup.
- [x] Route prerequisite questions through Gemma synthesis to interpret full course descriptions alongside explicit roster prerequisites.
- [x] Align placement quiz generation instructions and schema, parse harmless JSON wrappers, validate citation values, and classify hosted-model timeouts accurately.
- [x] Register conversational placement quiz generation, retrieve only the explicit course sequence, and reuse the quiz panel's hidden-key session renderer.
- [x] Scope placement questions to prerequisite-course topics for the final target course; exclude the target course description and fail safely when prerequisite evidence is insufficient.
- [x] Show the quiz weighted score, target-course readiness threshold, and rubric score-band criteria after submission while keeping answer keys/item-level rubric hidden.
- [x] Carry typed plan-request state across chat turns, route plan workflows with the extended budget, and iteratively feed tool evidence into subsequent planning decisions.
- [x] Require roster-confirmed scheduled courses and a starting term in generated plans; turn assumed-offering validation errors into explicit recovery guidance.
- [x] Distinguish hosted planning response-contract failures with bounded diagnostics that omit raw model output and rejected values; validate tool calls before dispatch.
- [x] Preserve and display a typed plan result when only Gemma's final narration fails contract validation; keep indeterminate validation explicit.
- [x] Suppress individual prerequisite/catalog indeterminate findings in the plan display while retaining the overall status.
- [x] Unit 4 FastAPI generated code was explicitly approved on 2026-12-12. The earlier Build and Test snapshot recorded 70 passing tests; superseded final results are 148 passing tests, all three coverage targets met, successful package build, clean dependency audit, and manual checks reported passing by the user. Build and Test was approved; Operations is intentionally not started.
