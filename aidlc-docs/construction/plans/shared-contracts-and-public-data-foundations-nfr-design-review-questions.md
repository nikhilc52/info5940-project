# Unit 1 NFR Design Review Clarification

The consistency review found one design gap, not a conflict among the answers: the project-wide simple-lookup target is under 30 seconds, while Unit 1 source calls are sequential and each source adapter owns its own request controls. The design should specify how the total lookup deadline is enforced across multiple adapter calls. Either option below preserves independent source controls and does not add a shared HTTP policy component.

## Question 1 — Simple-Lookup Deadline Ownership
How should the under-30-second budget for a complete simple lookup be enforced across sequential Unit 1 adapter calls?

A) The calling service creates one monotonic operation deadline and passes it to each adapter. Each adapter retains its own timeout, retry, and pacing controls and stops when the shared deadline is reached.

B) Each adapter applies its own per-call budgets, while the calling service places an overall under-30-second timeout around the sequential lookup and stops remaining work when the cap is reached.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. The calling service creates one monotonic operation deadline and passes it to each adapter. Each adapter retains its own timeout, retry, and pacing controls and stops when the shared deadline is reached.
