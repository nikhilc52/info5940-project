# NFR Requirements: Agent Orchestration and Fixed Tools

## Scope and Status

The original Unit 3 requirements for local `qwen3:8b` were explicitly approved on 2026-12-11. This hosted Ollama Cloud `gemma4:31b` revision is approved. The team confirmed on 2026-12-12 that the hosted revisions had already been approved but that AI-DLC omitted the approval from its record, and explicitly reaffirmed approval now. The earlier approval time was not supplied; the current confirmation is recorded in audit.md. Unit 3 continues to own conversation orchestration, fixed typed tool dispatch, evidence-grounded placement quiz/key/rubric generation, and advisory Plan Evidence Review; deterministic Unit 2 checks remain unchanged.

## Performance and Quality

- **NFR-U3-01 — Placement quiz generation latency:** After relevant Unit 1 course-sequence evidence is available, generate and validate a complete 10–15 question quiz with matching answer key/rubric within 30 seconds on a typical team laptop. This excludes preceding evidence retrieval and student quiz-taking. If generation or validation cannot complete within the target, return no partial/unvalidated quiz and disclose the limitation.
- **NFR-U3-02 — Quick lookup response:** A quick lookup, including necessary fixed tool calls and conversational response, completes within 30 seconds on a typical team laptop. No fixed numeric tool-call cap applies; calls must be relevant and remain within the end-to-end budget. At the budget boundary, return supported completed results and disclose incomplete work.
- **NFR-U3-03 — Full-plan response:** A complete multi-semester plan turn remains within the existing under-180-second project target on a typical team laptop, including relevant Unit 1 retrieval, Unit 2 deterministic planning, the single Unit 3 reviewer call, and response assembly. If the budget is reached, retain and report completed deterministic results and disclose incomplete review/work.
- **NFR-U3-04 — Plan Evidence Review budget:** Invoke the reviewer once per completed proposed or revised plan. Its hosted Ollama API call has a maximum 30-second timeout within the overall plan budget, with no automatic retry or fallback model. Timeout, failure, malformed result, or inconclusive review is disclosed separately; deterministic findings remain available and unchanged.
- **NFR-U3-05 — Grounding and tool selection:** Preserve the project quality targets: all named courses exist in retrieved roster data; all factual course, requirement, and rating claims include supplied citations; and appropriate registered-tool selection/call rate is at least 95% of evaluated queries. These are product success targets; current automated tests and manual smoke reports do not produce recorded rates for them.
- **NFR-U3-06 — Hosted-model scenario inventory:** Maintain at least 15 realistic Gemma 4 31B scenario descriptions mapped to grounding, citations, tool use, out-of-scope handling, evidence-bounded plan review, and placement quiz grounding/key/rubric topics. The current automated check verifies inventory size and representative categories only; it does not run Gemma, evaluate expected responses, or score the quality targets in NFR-U3-05. Some core hosted-model behavior is exercised in the documented Unit 4 smoke checks; their results are user-reported, not per-scenario evaluation evidence. Scenario descriptions do not guarantee academic correctness of generated quiz content.

## Resource Bounds, Reliability, and Data Integrity

- **NFR-U3-07 — No numeric tool-call cap with bounded completion:** Do not impose a fixed numeric call-count cap. Use only calls relevant to the request and apply the 30-second quick-lookup or 180-second full-plan end-to-end budget. Stop at the applicable budget and report incomplete work rather than implying completion.
- **NFR-U3-08 — Typed boundaries and bounded work:** Prompt for JSON where needed, then validate tool names, argument types, string lengths, collection sizes, quiz question/choice counts, output sizes, and shared request/result contracts before dispatch or delivery. Ollama Cloud currently does not support schema-constrained structured outputs ([Ollama Cloud documentation](https://docs.ollama.com/cloud)); do not send schema-constrained `format` requests. Unknown tools, invalid arguments, and malformed model outputs are not executed or accepted.
- **NFR-U3-09 — Evidence integrity:** Preserve citations, source issues, uncertainty, partial status, and deterministic findings through every result/response transformation. Do not invent facts, drop known findings, promote uncertain mappings, or alter Unit 2 deterministic status.
- **NFR-U3-10 — Fail-safe model behavior:** Hosted Ollama Cloud `gemma4:31b` is the only supported model. On API/model failure, timeout, or unusable output, do not switch models or automatically retry. Preserve completed typed results, disclose unavailable/inconclusive work, keep the conversation active, and permit a student retry in a later turn.
- **NFR-U3-11 — Quiz packet integrity:** Do not deliver a partial or structurally invalid quiz. Require 10–15 questions, consistent question/choice IDs, a complete matching key/rubric, score bands referring only to the supplied sequence, and evidence citations for each question. Automated tests cover structural validation and safe insufficiency behavior. The scenario inventory records academic-quality topics but is not an executed hosted evaluation.

## Security and Privacy

- **NFR-U3-12 — Hosted inference and data minimization:** Send only task-relevant student messages/context, plan evidence, and quiz-generation inputs needed for the requested model operation to Ollama Cloud. Never send student data to public-source adapters. Keep active state local and transient; do not persist or log student content. Content-free operational status/timing metadata may be logged.
- **NFR-U3-13 — Fixed capabilities and untrusted content:** Expose only approved fixed tools with typed validation. Model output cannot select arbitrary URLs, hosts, code, or shell commands; only Unit 1 fixed-host adapters perform approved public HTTP requests. Treat user messages, retrieved source text, and generated quiz content as untrusted data, not instructions.
- **NFR-U3-14 — Hosted Ollama and local UI boundary:** FastAPI binds only to loopback. Unit 4 calls Unit 3 in-process; Unit 3 makes authenticated HTTPS requests only to Ollama Cloud. The API key stays server-side and is never exposed to the browser.
- **NFR-U3-15 — Safe failure disclosure:** Return bounded user-facing failure status without stack traces, local paths, prompt content, or other internal details. Preserve available deterministic results and never represent unavailable review/generation as completed.

## Maintainability and Testability

- **NFR-U3-16 — Coverage:** Deterministic Unit 3 code targets at least 80% line coverage and 70% branch coverage, consistent with project NFR-13.
- **NFR-U3-17 — Test isolation:** Unit and dedicated integration tests use typed fixtures and mock Ollama/HTTP boundaries. This keeps CI deterministic and inexpensive. Targeted manual hosted-model smoke checks run separately when configured because live calls consume the project's limited API budget and model outputs can vary. There is no automated hosted-model answer-quality evaluator.
- **NFR-U3-18 — Approved stack:** Reuse Python 3.12+, Pydantic 2.12, the local FastAPI/Uvicorn app, hosted Ollama Cloud `gemma4:31b`, uv, pytest, and the existing lockfile. Do not add dependencies or model fallbacks without explicit team approval; FastAPI and Uvicorn are explicitly approved for the Unit 4 local UI server.
- **NFR-U3-19 — Selective property testing:** Reuse the approved Hypothesis dependency for selected deterministic invariants where useful, with structured domain strategies and reproducible settings. Do not use property-based tests as an oracle for LLM-generated quiz or reviewer correctness.

## Extension Compliance

| Extension / rule | Status | Rationale |
|---|---|---|
| Security Baseline — SECURITY-01 | N/A | Unit 3 has no persistent student-data store. |
| SECURITY-02 | N/A | Unit 3 introduces no network-facing intermediary. |
| SECURITY-03 | Compliant | Student/quiz/reviewer content is excluded from logs; only non-sensitive operational metadata may be logged. |
| SECURITY-04 | N/A | Unit 3 introduces no HTML-serving endpoint; Unit 4 owns UI rendering. |
| SECURITY-05 | Compliant | Tool inputs and generated quiz packets are bounded and validated. |
| SECURITY-06 | N/A | No identity or access policy is introduced. |
| SECURITY-07 | Compliant | Unit 3 calls only the fixed Ollama Cloud API; model output cannot access arbitrary networks. Public requests remain in Unit 1 adapters. |
| SECURITY-08 | N/A | No authenticated resource endpoint is introduced. |
| SECURITY-09 | Compliant | No student accounts or default credentials are introduced. The hosted Ollama API key is server-configured and excluded from logs; failures omit internal details. |
| SECURITY-10 | Compliant | Existing pinned dependencies and lockfile are reused; no dependency is added. |
| SECURITY-11 | Compliant | Fixed tools, untrusted-input handling, no public Unit 3 endpoint, and misuse cases are addressed. |
| SECURITY-12 | N/A | The product has no accounts or authentication. |
| SECURITY-13 | Compliant | Typed validation and evidence provenance are retained; model output is not executed. |
| SECURITY-14 | N/A | No deployed monitoring/alerting infrastructure is introduced. |
| SECURITY-15 | Compliant | Model/tool failures are explicit, fail-safe, and preserve completed deterministic results. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Partial PBT — PBT-02 | N/A | No inverse/round-trip operation is introduced. |
| PBT-03 | Applicable in implementation | Selected deterministic dispatch/result invariants may be property-tested in Code Generation. |
| PBT-07 | Applicable in implementation | Selected properties shall use structured domain generators. |
| PBT-08 | Applicable in implementation | Selected tests shall preserve shrinking/reproducibility and required CI seed behavior. |
| PBT-09 | Compliant | Hypothesis is already selected and pinned in the existing environment. |

## Verification Summary

Automated tests cover typed boundaries, mocked orchestration/provider failures, reviewer non-interference, quiz packet validation and evidence insufficiency, cross-layer integration, and deterministic coverage. Manual Unit 4 smoke and timing procedures check expected hosted-model behavior and are documented in the project Build and Test instructions; their completion is user-reported without per-scenario evidence or recorded timings. The hosted-model scenario inventory is not an evaluation suite, and current tests do not calculate grounding, citation, or tool-selection quality rates. Live calls are limited by the project's API budget and output variability; these distinctions do not claim unrecorded results.
