# Unit 2 NFR Design Questions

> **Historical answers:** Reviewer-related questions below record earlier decisions and are superseded by the team's 2026-12-14 decision. Deterministic validation is the sole plan check; the reviewer timeout and invocation requirements no longer apply.

> **Current interpretation (2026-12-14):** The questions below preserve the earlier discussion. The secondary reviewer is retired; deterministic validation is the sole plan check.

Please answer each question by entering the option letter after `[Answer]:`. Choose X and describe another preference if none of the options fit.

## Question 1 — Resilience Patterns
If the local Ollama Plan Evidence Review Agent call fails, times out, or returns an unusable response, should Unit 3 retry it within the end-to-end plan budget? Either way, deterministic results remain available and the review state is disclosed.

A) Make one reviewer call only; return deterministic results with reviewer status `unavailable` or `inconclusive` on failure.

B) Allow one bounded retry for transient local-call failures if it fits the shared end-to-end deadline; otherwise return deterministic results with reviewer status `unavailable` or `inconclusive`.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Only one call should suffice.

## Question 2 — Scalability Patterns
If an explicitly requested plan horizon of up to eight semesters cannot be processed within the approved resource bounds, how should Unit 2 respond?

A) Return a typed infeasible/bounded-work outcome without silently shortening the requested horizon.

B) Return a clearly labeled partial plan for the feasible semesters and identify the unprocessed horizon and reason.

X) Other (please describe after [Answer]: tag below)

[Answer]: B. A partial plan is fine, as long as it is clear why it was presented.

## Question 3 — Performance Patterns
How should the reviewer call fit within the approved under-180-second end-to-end planning target?

A) Give the reviewer a fixed maximum of 30 seconds; if it exceeds that limit, disclose the timeout and preserve deterministic results.

B) Use one shared end-to-end deadline capped at 180 seconds, giving the reviewer only the time remaining after required planning/retrieval work.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. A maximum of 30 seconds should be enough.

## Question 4 — Security Patterns
What logging rule should apply to the local reviewer boundary for plan content, student-provided context, evidence excerpts, and reviewer responses?

A) Do not log prompt or response content at all; allow only non-sensitive operational status and timing metadata.

B) Permit content logging only after explicit redaction of student-provided details and evidence text, while retaining operational status and timing metadata.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. We want to protect privacy, so this is the best option.

## Question 5 — Logical Components
How should the separate Unit 3 Plan Evidence Review Agent be invoked after deterministic validation?

A) Invoke it automatically once per completed plan review; always return its separate completed, inconclusive, or unavailable status.

B) Invoke it only when the student or caller explicitly requests a second opinion; deterministic results remain available without it.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. That agent should be invoked automatically, and its status should be returned. That way, everything is transparent.
> **Model-change update (2026-12-12):** The local Ollama call referenced in this historical question is now hosted Ollama Cloud `gemma4:31b` in Unit 3. Unit 2 deterministic results remain independent of model availability.
