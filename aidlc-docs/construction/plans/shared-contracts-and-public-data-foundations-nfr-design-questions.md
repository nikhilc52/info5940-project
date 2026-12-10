# Unit 1 NFR Design Questions

Please answer each question by entering the option letter after `[Answer]:`. Choose X and describe a different preference if needed.

## Question 1 — Resilience Patterns
Beyond the approved single retry for transient connection errors, HTTP 429, or HTTP 5xx, how should an adapter respond if a source continues to fail during the same local session?

A) Fail only the current operation with a typed source issue; do not add a circuit breaker or cooldown.

B) Add a short per-source cooldown after repeated failures, while keeping each failed operation's result explicit and unavailable/partial as appropriate.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Fail only the current operation with a typed source issue; do not add a circuit breaker or cooldown. If the approved one retry is applicable, it remains bounded to that operation.

## Question 2 — Scalability Patterns
What request concurrency model should Unit 1 use when one lookup needs independent public-source calls?

A) Keep calls sequential for the single local user; rely on bounded inputs and per-source pacing.

B) Allow bounded concurrency for independent sources, with per-host rate limits and the shared lookup time budget enforced.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Keep calls sequential for the single local user; rely on bounded inputs and per-source pacing.

## Question 3 — Performance Patterns
How should Unit 1 reuse repeated public-source results during a local session?

A) Do not cache across operations; deduplicate only identical calls within one operation to avoid stale data.

B) Use a bounded in-memory cache with an explicit short TTL, while preserving retrieval timestamps and source policy limits.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Do not cache across operations; deduplicate only identical calls within one operation to avoid stale data. Repeated operations may repeat source requests subject to source policies and rate limits.

## Question 4 — Security Patterns
How should the design handle a source whose published scraping/access policy is unclear or cannot be confirmed?

A) Use a manually reviewed per-source policy/endpoint allowlist; fail closed and pause that source if permission or limits are unclear.

B) Fetch and evaluate machine-readable policy guidance at runtime before requests, and fail closed when it cannot be interpreted.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Use a manually reviewed per-source policy/endpoint allowlist; fail closed and pause that source if permission or limits are unclear. The team confirms the small set of approved sources allows scraping.

## Question 5 — Logical Components
Where should shared timeout, retry-budget, per-host pacing, endpoint allowlisting, and policy checks live?

A) In a shared source-request policy component used by thin source-specific adapters.

B) Inside each source adapter independently, avoiding a shared policy component.

X) Other (please describe after [Answer]: tag below)

[Answer]: B. Keep timeout, retry-budget, pacing, endpoint allowlisting, and policy controls inside each source adapter so they can be adjusted independently. Preserve common typed data and result contracts.
