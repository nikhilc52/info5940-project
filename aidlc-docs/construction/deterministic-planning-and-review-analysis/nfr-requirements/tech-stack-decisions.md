# Technology Stack Decisions: Deterministic Planning and Review Analysis

## Decisions

| Area | Decision | Rationale and constraints |
|---|---|---|
| Language and runtime | Python 3.12+ | Required by the approved Technical Environment and already used by Unit 1. |
| Typed domain validation | Pydantic 2.12 | Existing approved dependency; use for bounded Unit 2 request/result contracts and deterministic validation findings. |
| Deterministic domain logic | Standard Python with injected Unit 1 contracts/repositories | Mapping, rule checks, placement scoring, plan assembly, and sentiment categorization remain local deterministic or explicitly derived code. Do not add an optimizer or matching package without team approval. |
| Unit and integration tests | pytest 9.2 | Existing required test runner; use fixtures and mock Ollama/source adapters at integration boundaries. |
| Property-based tests | Hypothesis 6.148.2, existing approved development dependency | Already team-approved and pinned in the repository; use selectively for pure invariants with domain strategies, shrinking, and reproducible seeds. No dependency addition is required. |
| Dependency management | uv, `pyproject.toml`, committed `uv.lock` | Existing project standard; preserve lockfile consistency if any future approved dependency change is made. |

## No New Dependency Decision

Unit 2 requires no new package. Any later need for a solver, NLP package, or new model/runtime package must follow the approved majority dependency-review process. The already-approved Ollama Cloud API key is configured server-side for Unit 3 conversation and quiz generation; any other service credentials or paid tiers require separate team review.

## Deferred Implementation Details

The specific deterministic requirement matching rules and placement assessment rubric remain those accepted in Unit 2 Functional Design; this document makes no new matching or academic policy decision. Unit 2 owns deterministic results and typed interface boundaries.
