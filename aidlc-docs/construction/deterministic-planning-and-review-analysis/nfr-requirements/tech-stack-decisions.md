# Technology Stack Decisions: Deterministic Planning and Review Analysis

## Decisions

| Area | Decision | Rationale and constraints |
|---|---|---|
| Language and runtime | Python 3.12+ | Required by the approved Technical Environment and already used by Unit 1. |
| Typed domain validation | Pydantic 2.12 | Existing approved dependency; use for bounded Unit 2 request/result contracts, including separate deterministic and advisory review result types. |
| Deterministic domain logic | Standard Python with injected Unit 1 contracts/repositories | Mapping, rule checks, placement scoring, plan assembly, and sentiment categorization remain local deterministic or explicitly derived code. Do not add an optimizer or matching package without team approval. |
| Local model review | Existing local Ollama service, orchestrated by Unit 3 | Use a dedicated Plan Evidence Review Agent role with a separate evidence-bounded request. No hosted model SDK, separate deployment, network access, or tool dispatch is added. Unit 2 itself does not invoke Ollama. |
| Unit and integration tests | pytest 9.2 | Existing required test runner; use fixtures and mock Ollama/source adapters at integration boundaries. |
| Property-based tests | Hypothesis 6.148.2, existing approved development dependency | Already team-approved and pinned in the repository; use selectively for pure invariants with domain strategies, shrinking, and reproducible seeds. No dependency addition is required. |
| Dependency management | uv, `pyproject.toml`, committed `uv.lock` | Existing project standard; preserve lockfile consistency if any future approved dependency change is made. |

## No New Dependency Decision

Unit 2 requires no new package. Unit 3's backup reviewer uses the existing local Ollama integration and fixed in-process contracts. Any later need for a solver, NLP package, or new model/runtime package must follow the approved majority dependency-review process and may not introduce API keys, paid tiers, or cloud accounts.

## Deferred Implementation Details

The specific deterministic requirement matching rules and placement assessment rubric remain those accepted in Unit 2 Functional Design; this document makes no new matching or academic policy decision. The backup reviewer prompt/schema and scenario fixtures are implementation work for Unit 3, while Unit 2 owns only the deterministic result and typed interface boundary.
