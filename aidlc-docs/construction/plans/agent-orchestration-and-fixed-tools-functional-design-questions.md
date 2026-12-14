# Unit 3 Functional Design Questions

> **Historical answers:** Questions and answers about the secondary plan reviewer below record the 2026-12-11 discussion. The team's 2026-12-14 decision supersedes those answers. Deterministic validation is the sole plan check; no reviewer is invoked.

> **Model-change update (2026-12-12):** References below to a local Ollama model describe the former implementation. Current behavior uses hosted Ollama Cloud `gemma4:31b`; bounded failure, retry, tool, and evidence rules remain applicable.

Please answer each question by entering the option letter after `[Answer]:`. Choose X and describe a different preference if needed.

## Question 1
When should the conversation service call a tool rather than answer from the approved conversation context?

A) Call a tool whenever the response needs current course/review facts, requirement mapping, placement evaluation, plan assembly/refinement, or another capability owned by Units 1 or 2; otherwise respond conversationally or ask a follow-up.

B) Call tools only after the student explicitly asks for a lookup or plan; otherwise keep gathering context.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. We can be eager about tool calling -- that's what makes this product interesting!

## Question 2
How should the agent handle missing or ambiguous student context needed to fulfill a request?

A) Ask one focused follow-up for the highest-impact missing detail, then proceed with clearly labeled assumptions only where the underlying capability supports them.

B) Ask all required follow-ups before invoking tools, and do not proceed until the student resolves each ambiguity.

X) Other (please describe after [Answer]: tag below)

[Answer]: B. Ambiguities should be fully resolved before continuing. That way the tool call will be precise.

## Question 3
How should a response behave when a needed fixed tool fails, returns partial data, or reports uncertainty?

A) Preserve usable typed results and issues, explain what is unavailable or uncertain, and avoid claims unsupported by the returned evidence.

B) Withhold the recommendation whenever any requested tool is incomplete, while explaining the failure.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. It's ok if results are partial, as long as they can be explained.

## Question 4
What should the agent do when a request does not match a registered tool or asks for an unsupported/official decision?

A) Do not improvise a tool call; explain the product boundary, answer only supported general parts, and provide the approved Cornell advising handoff when relevant.

B) Try the nearest registered tool and let its result determine whether the request can be answered.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. We imagine most requests should be within the allotted tool calls, but if not, then we shouldn't pretend like there is one.

## Question 5
How should the Plan Evidence Review Agent be invoked for plan proposals and refinements?

A) Invoke it once automatically after each completed proposed or revised plan has deterministic findings and the relevant roster/catalog evidence assembled; do not invoke it for incomplete drafts that have not reached deterministic validation.

B) Invoke it only when the student explicitly asks for a second review.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. After a plan has been proposed, it should automatically be detached for another agent to review.

## Question 6
How should the plan reviewer express a concern when the supplied evidence does not establish whether a proposed course fits a prose requirement?

A) Return a bounded advisory concern that cites the supplied requirement/course evidence and explicitly labels the fit as uncertain; never turn it into a deterministic failure or confirmed match.

B) Omit the concern unless the reviewer can establish a definite mismatch from the supplied evidence.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. We'd like the original agent to know that there might be an issue, and then the original agent can decide what to do with it.

## Question 7
Which content may the Plan Evidence Review Agent receive?

A) Only the proposed plan, Unit 2 deterministic findings, and relevant retrieved/curated roster and catalog evidence, with student identifiers and unrelated conversation text excluded.

B) The full active conversation and student profile so it can infer the context behind each plan choice.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Let's keep the Review Agent's task simple. Giving the full context is overkill.

## Question 8
How should the system respond if local Ollama is unavailable, times out, or returns malformed/unusable output?

A) Return any completed fixed-tool or deterministic results, mark the conversational/reviewer portion unavailable or inconclusive, and provide a concise retry or advising path without inventing an answer.

B) Treat the whole request as failed and ask the student to retry after Ollama is available.

X) Other (please describe after [Answer]: tag below)

**Clarification:** Choosing option A means the current response reports the local Ollama failure or reviewer unavailability. It does not end the active conversation; the student may continue, retry, or ask something else. The conversation ends only through the normal session end/reset behavior owned by Unit 4.

[Answer]: A. A student retry is valid behavior after a failure.
