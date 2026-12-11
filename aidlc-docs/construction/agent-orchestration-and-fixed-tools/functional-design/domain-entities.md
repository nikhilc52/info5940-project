# Domain Entities: Agent Orchestration and Fixed Tools

## Modeling Conventions

These are technology-agnostic concepts for later typed implementation. Unit 1/2 records remain the source of truth for course, review, catalog, mapping, planning, placement, citation, and deterministic validation data. Unit 3 holds request/result data transiently in the active process and does not own student session persistence.

## Conversation Concepts

### `ConversationTurnRequest`

Contains the current user message and the minimum active-session context supplied by Unit 4 that is needed to interpret it. It may include prior turns and a current proposed plan only when relevant. It excludes identity credentials and does not establish permission to persist any content.

### `ConversationTurnResult`

Contains the response text or bounded structured response segments, any typed tool results used, source citation references for factual claims, follow-up question(s) when required context is missing, disclosed assumptions, uncertainty/issues, and completion status. A result may be partial or unavailable. It does not alter Unit 2 deterministic findings.

### `FollowUpRequest`

Identifies the missing or ambiguous context required for a specific operation and asks the student to resolve it. The pending operation is resumed only after the answer removes the material ambiguity; it is not silently executed before that point.

## Placement Quiz Concepts

### `PlacementQuizGenerationRequest`

Contains the selected course sequence and only relevant Unit 1 course records/citations needed to generate a bounded quiz. It excludes names, NetIDs, unrelated conversation history, and any data not needed to assess sequence familiarity.

### `PlacementQuiz`

A locally generated, typed packet of 10–15 multiple-choice questions. Each question contains a prompt, bounded choices, a learning objective, and citations to supplied sequence evidence. The packet also contains a matching hidden answer key and score-band rubric whose course suggestions refer only to courses in the supplied sequence. The packet is validated before Unit 4 displays questions and is held only in active session memory.

### `PlacementQuizGenerationResult`

Contains either a validated `PlacementQuiz` packet or an explicit unavailable/insufficient-evidence outcome with a bounded reason. It never returns a partially validated quiz as usable.

## Tool Concepts

### `ToolDefinition`

A registry entry describing a stable tool name, capability purpose, typed input/output contracts, required context, fixed Unit 1/2 dispatcher target, and expected status/issue outcomes. It exposes no arbitrary endpoint or code execution field to the model.

### `ToolCallRequest`

A model-proposed registered tool name and raw argument payload. Before dispatch it is validated against the corresponding Unit 1/2 request type and bounded domain rules. Invalid or unknown calls become typed dispatch findings and are not executed.

### `ToolCallResult`

Contains the registered tool identity, typed result or typed failure, completion status, source citations, issues, uncertainty, and any returned deterministic findings. It may preserve valid partial records alongside issues and never fabricates missing content.

## Advisory Review Concepts

### `PlanEvidenceReviewRequest`

Contains only a completed proposed plan, Unit 2 deterministic validation findings, and relevant Unit 1 roster/catalog evidence and citations. It excludes unrelated conversation/profile content, identifiers, review text, and tool instructions.

### `PlanEvidenceReviewFinding`

A bounded advisory concern or evidence gap with a category, concise explanation, reference to supplied evidence/citations or an explicit uncertainty flag, and an affected plan/course/requirement locator when available. It is not a deterministic finding and does not change plan status.

### `PlanEvidenceReviewResult`

Contains zero or more advisory findings and a status such as completed, inconclusive, or unavailable, plus a bounded reason when not completed. It is returned separately from Unit 2 deterministic validation and retains its local-model provenance/status.

### `PlanReviewConversationOutcome`

Combines the unchanged deterministic result with separately labeled reviewer findings/status and the student's next choice. If the student agrees to address a concern, the next explicit plan generation/refinement operation produces a new plan version with fresh deterministic validation and review; the prior result remains distinguishable for explanation.

## Relationships and Lifecycle

Unit 1 is complete and supplies the typed source adapters, records, queries, and curated repository. Unit 3 composes the relevant Unit 1 and Unit 2 functions into the fixed task-specific tool set exposed to the agent; it owns tool selection/wiring and evidence flow, not Unit 1 source behavior.

0. Unit 3 retrieves relevant Unit 1 sequence evidence and generates/validates the quiz and hidden key/rubric through local Ollama. Unit 4 renders questions and holds the packet/answers in session memory. Unit 2 receives a completed packet and answers for deterministic scoring.

1. Unit 4 owns the active conversation/session lifecycle and supplies transient context to Unit 3.
2. A conversation turn may request zero or more validated fixed tools; each call returns a typed result or issue.
3. Unit 3 combines results into a response while preserving source evidence, uncertainty, and deterministic/advisory separation.
4. A completed plan review creates one `PlanEvidenceReviewRequest` and one `PlanEvidenceReviewResult`. The original conversation agent presents any concern; no plan mutation occurs until the student agrees to a new planning attempt.
5. All turn, call, plan, and reviewer content is transient and excluded from logs/persistent storage. Only non-sensitive operational status/timing metadata may be logged.

## Extension Compliance

| Extension / rule | Status | Rationale |
|---|---|---|
| Security Baseline (limited prototype scope) | Compliant | Concepts enforce typed allowlists, evidence provenance, no arbitrary network/code execution, and transient student content. |
| Resiliency Baseline | N/A | Disabled by the team's recorded decision. |
| Property-Based Testing (partial) | Applicable in implementation | Registry validation and result-preservation invariants can inform selective tests; model output is evaluated by scenarios. |
