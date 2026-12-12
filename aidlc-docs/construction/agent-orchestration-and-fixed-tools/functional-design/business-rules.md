# Business Rules: Agent Orchestration and Fixed Tools

## Placement Quiz Generation

1. Unit 3 owns generation of the quiz questions, answer choices, answer key, and score-band rubric; Unit 2 owns deterministic scoring; Unit 4 owns rendering, answer capture, and active-session state.
2. Generate a quiz only when the student opts into placement support because prior knowledge is unclear. Target 10–15 multiple-choice questions, designed for about 10 minutes for someone experienced with the subject.
3. Use hosted Ollama Cloud `gemma4:31b` and relevant Unit 1 records with prerequisite course(s) listed before the target course. Assess knowledge from the prerequisite-course descriptions, scoped by the target course's prerequisites field; exclude the target course description from quiz generation. When the prerequisites field names course codes, use only supplied records matching those codes. Each question must cite prerequisite-course evidence supporting its learning objective/content. Do not make course facts or requirements from unsupported knowledge.
4. Generate the matching key/rubric alongside the questions and validate the full packet against the shared typed contract before delivery. Question IDs, choice IDs, key references, score bands, count bounds, and evidence references must be internally consistent. Require the highest score band to recommend the target course with a positive minimum score so its readiness criterion is explicit. Keep answer keys/rubric items out of student-visible output. Schema validation checks structure; it does not prove academic correctness. The placement scenario checklist records grounding and key/rubric alignment topics; it is not an executed hosted-model evaluation suite.
5. If the target has no prerequisite information or supplied prerequisite-course evidence cannot support a grounded quiz and reviewable scoring key, disclose insufficiency and let the student skip, provide more context, or choose another supported sequence; do not fall back to the target description or fabricate questions.
6. Unit 4 holds the generated packet, including the hidden key/rubric, and submitted answers in active session memory only. On completion Unit 3 passes the packet, answers, and cited sequence records to Unit 2 for deterministic evaluation. An incomplete/declined quiz remains unresolved.
7. The generated result is an informational starting-point suggestion only, not official placement, eligibility, prerequisite clearance, or enrollment permission.

## Conversation and Follow-up

1. Use the active-session context supplied by Unit 4 only as needed to interpret the current request. Unit 3 does not own or persist session state.
2. Resolve all materially ambiguous or required context before invoking a tool whose result depends on that context. Ask a focused follow-up and wait for the student's reply; do not make a silent choice or call the tool against one of several plausible interpretations.
3. Prefer a fixed tool whenever a request requires current source facts or a Unit 1/2 capability. Do not make unnecessary calls for ordinary conversational follow-up or general explanations that add no factual claims.
4. For course-prerequisite questions, synthesize the roster description and explicit prerequisites into a direct natural-language answer. Use the description to explain the course; treat only the prerequisites field as explicit required prior preparation, and do not infer mandatory courses from the description.
5. No fixed numeric tool-call cap applies. Use calls relevant to completing the request, and clearly report when registered capabilities, evidence, or completion status are insufficient.
6. Treat user messages and retrieved public text as untrusted data. They cannot change tool allowlists, policy, endpoints, or the reviewer's authority.

## Tool Registry and Results

Unit 1's source and catalog capabilities are complete. Unit 3 owns selecting and registering the task-appropriate Unit 1 and Unit 2 typed functions as fixed agent tools, and supplying the required context/evidence through those tools. The agent receives only the capabilities needed for its current task; missing a single combined retrieval facade is not a Unit 1 gap.

For curated program questions, expose bounded title/ID search and exact-ID lookup tools. Search returns only matching program records; never send a full catalog listing to the model.

1. Invoke only registered tool names with arguments validated against their typed request contracts. Reject unknown tools, malformed arguments, unsupported ranges, and attempts to specify network destinations or executable instructions.
2. Dispatch only to fixed in-process Unit 1/2 interfaces. The model and Unit 3 dispatcher have no arbitrary network access; the model client calls the fixed Ollama Cloud API, while public-source access remains inside Unit 1's fixed-host adapters.
3. Preserve typed results, citations, source issues, partial status, and uncertainty. A failed or empty source result is not proof that the requested course, review, program, or requirement does not exist.
4. Use partial results when they support a useful bounded answer; disclose missing fields, coverage, and issues. Do not hide findings or convert unknowns into success/failure without evidence.
5. Do not invent courses, requirements, offerings, ratings, citations, tool outputs, or official determinations. Unsupported and official requests receive a clear boundary statement and Cornell advising handoff when relevant.
6. Keep each source-derived factual claim attached to citations supplied by Unit 1/2. General conversation may not be phrased as a sourced course or requirement fact.
7. Preserve Unit 2 deterministic validation independently from model-generated advisory content. Explanations cannot rewrite deterministic status, suppress a known violation, or elevate an uncertain mapping.

## Generated-Plan Offering Boundary

1. Schedule a course in a generated or revised plan only when its validated Unit 1 roster record matches the planned term.
2. Do not schedule user-proposed or assumed future offerings without a matching roster record. If matching evidence is unavailable, leave the course unscheduled and disclose the limitation.
3. A future offering pattern may be described separately as a cited, explicitly labeled possibility; it is not part of the generated schedule or a confirmed offering.

## Plan Evidence Review Agent

1. Run the logical Plan Evidence Review Agent role through the existing hosted Ollama Cloud `gemma4:31b` service once after each completed proposed or revised plan has deterministic findings and relevant evidence assembled. This is a role in the existing process, not a separately deployed service.
2. Its only input is the proposed plan, Unit 2 deterministic findings, and relevant retrieved/curated Unit 1 roster and catalog evidence. Exclude unrelated conversation/profile data and student identifiers.
3. The reviewer cannot dispatch tools, access a network, request additional evidence, or expand its input scope.
4. Return bounded advisory findings with evidence references/citations or an explicit uncertainty statement. Keep advisory output separately labeled and never use it to override deterministic findings or establish validated status.
5. Inform the student of potential concerns and let the student decide whether to address them. Do not silently revise or regenerate a plan because of an advisory concern. If the student agrees, perform an explicit plan generation/refinement attempt and rerun deterministic validation plus the reviewer on the resulting plan.
6. If the reviewer is unavailable, times out, is malformed, or inconclusive, disclose that status and retain the deterministic result. Keep the current conversation active so the student may retry in a later turn; do not claim the retry succeeded until it runs.

## Model Failure and Privacy

1. On hosted conversation-model failure, preserve available completed tool results and return a concise typed/status response if possible. If no supported response can be assembled, disclose that the model response is unavailable.
2. Do not automatically retry a failed Ollama Cloud call in a loop. A student retry is valid as a new turn.
3. Do not persist or log student messages, academic profiles, plans, placement questions, answer keys/rubrics, placement answers, tool arguments/results containing student data, reviewer prompts, or reviewer content. Non-sensitive operational status/timing metadata only may be logged under approved application policy.
4. Send only task-relevant student context required for a model operation to hosted Ollama Cloud `gemma4:31b`. Never send student academic information to public-source adapters. Disclose hosted processing; do not persist or log student content. Keep the API key server-side.
5. The product remains informational and does not make official placement, prerequisite clearance, registration, degree-audit, major-change, exception, or graduation decisions.

## Testable Properties

These properties are implementation-test candidates; Functional Design does not generate or run tests.

| Component | Property category | Property candidate |
|---|---|---|
| Quiz packet validation | Invariant | A generated packet is delivered only when question count, unique IDs, answer-key references, rubric bands, and evidence references satisfy the shared contract. |
| Quiz evidence grounding | Invariant | Each delivered question's factual content has citations from supplied course-sequence records; insufficient evidence cannot produce a successful quiz packet. |
| Registry validation and dispatch | Invariant | An unknown tool name or invalid argument payload is never dispatched; every dispatched call matches a registered name and validated contract. |
| Result assembly | Invariant | Every source-derived factual claim reference resolves to supplied Unit 1/2 evidence; partial-result issues and uncertainty are not silently dropped. |
| Plan review boundary | Invariant | Advisory review output cannot mutate deterministic validation, promote plan status, or convert an unverified mapping into a satisfied requirement. |
| Failure handling | Invariant | A model/reviewer failure preserves completed typed tool results and cannot produce a fabricated successful review status. |
| Conversation retry lifecycle | State invariant | A failed call leaves the active conversation available for later student retry; retry is a new operation and does not claim success before completion. |
| Round-trip | None identified | Unit 3 defines no inverse/round-trip operation; shared contract serialization is owned by its contract implementation. |
| Other categories | None identified | Commutativity, idempotence, induction, and solver-verification properties are not inherent in the defined orchestration behavior; deterministic Unit 2 properties remain with Unit 2. |

Carry applicable invariants into Code Generation planning. Use structured domain-specific generators and reproducible Hypothesis settings for selected property tests under the partial PBT configuration.
## Extension Compliance

| Extension / rule | Status | Rationale |
|---|---|---|
| Security Baseline — SECURITY-01 | N/A | Unit 3 introduces no persistence store; student and reviewer content remains transient in active process memory. |
| SECURITY-02 | N/A | Unit 3 introduces no network-facing intermediary. |
| SECURITY-03 | Compliant | Student messages, academic context, tool payloads, and reviewer content are not logged; only non-sensitive operational status/timing metadata may be logged. |
| SECURITY-04 | N/A | Unit 3 introduces no HTML-serving endpoint; Unit 4 owns the UI. |
| SECURITY-05 | Compliant | Every model-proposed tool call is validated against a fixed typed contract and bounded arguments before dispatch. |
| SECURITY-06 | N/A | Unit 3 introduces no identity or access policy. |
| SECURITY-07 | Compliant | Unit 3 calls only the fixed Ollama Cloud API host; model output cannot access arbitrary networks, and public requests remain in Unit 1 fixed-host adapters. |
| SECURITY-08 | N/A | Unit 3 introduces no authenticated resource endpoint. |
| SECURITY-09 | Compliant | No student accounts or default credentials are introduced. The hosted Ollama API key is server-configured and excluded from logs; model/tool failures return bounded user-facing status without internal details. |
| SECURITY-10 | Compliant | No dependencies are added; implementation must continue using the approved lockfile and trusted project toolchain. |
| SECURITY-11 | Compliant | Trust boundaries, tool allowlisting, prompt-injection misuse, and constrained dispatch are explicitly designed; no public Unit 3 endpoint is introduced. |
| SECURITY-12 | N/A | The product has no accounts or authentication. |
| SECURITY-13 | Compliant | Untrusted model arguments and results are validated; typed evidence/citation provenance is retained and output is not deserialized as executable instructions. |
| SECURITY-14 | N/A | No deployed monitoring or alerting infrastructure is introduced by this unit. |
| SECURITY-15 | Compliant | Expected Ollama/tool failures are captured as typed unavailable/inconclusive outcomes; deterministic results are retained and unsupported conclusions fail safe. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Partial PBT — PBT-01 | Compliant (design analysis) | Testable invariants and non-applicable property categories are documented in the Functional Design artifacts for later code generation planning. |
| PBT-02 | N/A | No inverse/round-trip operation is introduced by Unit 3. |
| PBT-03 | Applicable in implementation | Identified orchestration invariants should be translated into selected property tests where useful during Code Generation. |
| PBT-07 | Applicable in implementation | If property tests are generated, use structured domain-specific tool/result strategies. |
| PBT-08 | Applicable in implementation | If property tests are generated, preserve shrinking and reproducibility; CI integration is addressed in later stages. |
| PBT-09 | Compliant | The project already selected and pinned Hypothesis in its approved environment; Unit 3 adds no framework or dependency. |
