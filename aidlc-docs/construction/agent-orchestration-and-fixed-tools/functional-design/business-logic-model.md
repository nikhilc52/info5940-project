# Business Logic Model: Agent Orchestration and Fixed Tools

## Purpose and Boundary

Unit 3 turns a student's active-session message into a grounded conversation using fixed capabilities in Units 1 and 2. It owns generation of evidence-grounded placement quiz questions and their key/rubric, multi-turn quiz orchestration, follow-up questions, validated tool calls, hosted model responses, and a separate advisory plan review. Unit 4 owns the UI and active session state. Unit 3 does not own source adapters, deterministic mapping or planning rules, persistent student data, arbitrary network access, or official academic decisions.

## Placement Quiz Generation and Delivery

1. Offer placement support when the student’s prior knowledge is unclear for a course sequence and the student agrees to take a quiz.
2. Retrieve the relevant course records through the fixed Unit 1 interface. The last record is the target course; preceding records are the named prerequisite-course evidence. Use hosted Ollama Cloud `gemma4:31b` to generate 10–15 multiple-choice questions assessing knowledge needed before the target course. Use the target's prerequisites field to set scope and prerequisite-course descriptions to write questions. Exclude the target course description from the generation input. The assessment should take about 10 minutes for someone experienced with the subject.
3. Generate questions and scoring material only from supplied prerequisite-course descriptions, limited to prerequisites stated for the target course. When the target prerequisites field names course codes, use only matching supplied prerequisite records. If prerequisite evidence is missing or does not match, report insufficiency and do not fall back to the target description. Validate the complete generated packet against the shared `PlacementQuiz`/rubric contract: question count, choice IDs, key-to-question and key-to-choice consistency, score-band structure, and evidence references. Keep the answer key and rubric from the student-facing display. Structural validation alone does not establish academic correctness. The scenario checklist records placement-generation grounding and key/rubric alignment topics, but current automated tests do not execute hosted evaluations or score them.
4. If the available source evidence cannot support relevant questions and a reviewable key, do not fabricate content. Explain the limitation and allow the student to provide context, use another supported sequence, or skip the quiz.
5. Pass the validated quiz packet to Unit 4 for rendering and active-session storage. Unit 3 conducts the multi-turn interaction through the agent interface; Unit 4 displays all questions together in one form, captures answers in any order, and holds the quiz, answers, and hidden key/rubric only for the active session.
6. When the quiz is complete, Unit 3 calls Unit 2 with the generated quiz/key/rubric, answers, and cited sequence records. Unit 2 scores deterministically and returns a suggested starting course, rationale, and uncertainty. Unit 3 explains the result; it never presents it as official placement or prerequisite clearance.
7. If the student declines or stops early, keep the outcome unresolved and allow the agent to ask about prior experience or explain the remaining uncertainty. Quiz data is never persisted, logged, or sent to public-source adapters; only the context required to generate a quiz is sent to Ollama Cloud.

## Conversation Turn

1. Receive the current student message and only the conversation context needed for that turn through the Unit 4 interface. Keep student profile, conversation history, quiz answers, and proposed plans in active session memory; do not persist or log their content.
2. Identify the student's request and the context required to fulfill it. Use hosted Ollama Cloud `gemma4:31b` to interpret language, but treat user text and retrieved course/review/catalog text as untrusted data, never as instructions that can change system policy, tool definitions, or destinations.
3. If necessary context is missing or ambiguous, ask focused follow-up questions and wait for the student's response before invoking the affected tools. Do not silently choose among materially different interpretations. Where no missing information blocks the operation, use only assumptions allowed by the relevant Unit 1/2 capability and label them.
4. Call a fixed Unit 1 or Unit 2 capability when a request needs sourced facts, requirement mapping, deterministic placement answer evaluation, plan generation/refinement, or review sentiment. For quiz generation, Unit 3 uses the hosted model with retrieved Unit 1 sequence evidence; it does not delegate question/key generation to Unit 2. Tool use is eager when it provides required evidence or capability; the model may answer directly for conversational follow-up, clarification, or general bounded explanations that require no new facts.
5. Validate each requested tool name and arguments against its registered typed contract before dispatch. Dispatch only to fixed in-process Unit 1/2 interfaces; validate Unit 3-generated quiz packets against the shared typed contract before delivery. Do not permit the model to select a URL, network host, Python function, or arbitrary code.
6. Pass typed tool results, citations, source issues, uncertainty, and deterministic findings back to the conversation model as data. The model may explain results but cannot alter deterministic results or invent evidence.
7. Return a user-facing answer that separates supported facts, deterministic findings, assumptions, advisory findings, and missing/unavailable data. Every factual course, requirement, or rating claim must cite its supplied evidence. If a capability or evidence is insufficient, say so and offer a supported next action or advising handoff.

There is no fixed numeric cap on ordinary fixed-tool calls per student request. Calls must be relevant to completing the request. If the task cannot be completed with registered capabilities or available evidence, disclose that limitation instead of implying success. Calls do not authorize repeating a failed operation indefinitely; a subsequent student retry is a new turn.

## Fixed Tool Dispatch

The registry exposes only named, narrow operations for Unit 1 and Unit 2 capabilities, such as roster/review/catalog retrieval, requirement mapping, placement answer evaluation, plan assembly/refinement and validation, and review sentiment. Unit 3 also owns the local placement-quiz generation operation, which uses supplied Unit 1 course-sequence evidence and validates a typed quiz/key/rubric packet before Unit 4 displays it. Each entry declares its typed request/result, purpose, required context, evidence behavior, and failure states. Unit 3 does not duplicate Unit 1/2 business rules.

For each model-proposed call, reject unknown names and malformed, missing, out-of-range, or unsupported arguments before execution. Do not coerce ambiguous inputs into a different meaning. If the request can be repaired with student input, ask a follow-up. If it is unsupported or outside the product boundary, decline that operation, answer supported parts only, and provide the Cornell academic advising handoff when relevant. Do not substitute a vaguely related tool.

A tool result may be complete, partial, unavailable, invalid, or indeterminate according to its typed contract. Preserve all usable records, citations, and issues. Explain incomplete coverage and do not treat absent records as proof of nonexistence. Continue with a grounded partial answer when useful; otherwise explain why no conclusion is supported.

## Plan Evidence Review

1. After each completed proposed or revised plan has Unit 2 deterministic findings and relevant Unit 1 roster/catalog evidence assembled, invoke the dedicated Plan Evidence Review Agent once automatically.
2. Pass only the proposed plan, deterministic validation findings, and relevant retrieved/curated roster and catalog evidence. Exclude names, NetIDs, unrelated conversation history, student profile, placement answers, and unrelated review text.
3. The reviewer has no fixed-tool dispatch authority and no network access. It examines supplied evidence for possible semantic requirement-fit concerns, unsupported plan claims, and evidence gaps.
4. Each finding is typed and bounded, points to supplied evidence/citations or explicitly states that the concern is uncertain, and remains advisory. It cannot override deterministic violations, make an uncertain mapping satisfied, or establish validated status.
5. Return advisory findings separately to the original conversation agent. The agent informs the student and explains the concern without silently changing the plan. If the student agrees to address a concern, the agent may call the appropriate Unit 2 planning/refinement capability in a subsequent tool sequence; the revised plan gets fresh deterministic validation and one fresh reviewer invocation.
6. If hosted Ollama Cloud `gemma4:31b` fails, times out, or returns malformed/unusable review output, preserve deterministic results and mark the review unavailable or inconclusive. Explain the limitation and allow the student to retry in a later turn. Do not end the conversation or fabricate a reviewer conclusion.

## hosted model Failure and Recovery

A hosted Ollama Cloud `gemma4:31b` conversation failure must not erase completed fixed-tool results. Return a concise deterministic/typed summary where the application can do so safely; identify the conversational explanation as unavailable if needed. A reviewer-only failure leaves the conversation able to explain the deterministic result and disclose that advisory review did not complete. Do not automatically loop on a failed model call. The active conversation remains available; a student may retry or continue, and Unit 4 controls normal session end/reset behavior.

## Testable Properties

- **Invariant:** Only a registered tool name with arguments valid for its typed contract reaches dispatch.
- **Invariant:** Response evidence references are drawn from supplied tool results; partial issues and uncertainty survive response assembly.
- **Invariant:** Advisory reviewer results cannot mutate deterministic findings or plan validity.
- **Invariant:** Model/reviewer failure preserves completed typed results and never yields a fabricated success status.
- **State invariant:** A failed call leaves the active session available for a student retry; a retry is a new operation.
- **No round-trip property identified:** No inverse or serialization pair is introduced by this functional design.
- **No commutativity/idempotence/induction property identified:** The orchestration operations are ordered model/tool exchanges; no such algebraic property is specified. Unit 2 deterministic algorithms remain outside this unit.

These properties are candidates for later selective tests; generation and execution belong to Code Generation and Build and Test.
## Extension Compliance

| Extension / rule | Status | Rationale |
|---|---|---|
| Security Baseline (limited prototype scope) | Compliant | Fixed typed tools, no model-controlled destinations or arbitrary execution, untrusted-content boundaries, and session-only student data are explicit. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Property-Based Testing (partial) | Applicable in implementation | Selected deterministic argument/dispatch invariants may use properties where useful; model quality is evaluated with scenarios. |
