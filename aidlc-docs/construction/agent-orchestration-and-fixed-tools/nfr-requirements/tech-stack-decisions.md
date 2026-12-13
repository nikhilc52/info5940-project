# Tech Stack Decisions: Agent Orchestration and Fixed Tools

## Scope and Status

Unit 3 reuses the approved local Python application stack and calls the team's selected hosted model, Ollama Cloud `gemma4:31b`. These decisions supersede the earlier local-model approval. The current application client already targets the hosted Gemma API; no model migration remains pending.

## Decisions

| Area | Decision | Rationale / constraint |
|---|---|---|
| Runtime | Python 3.12+ in the existing single-process application | Matches the approved project environment and in-process Unit 1/2/4 interfaces. |
| Model serving | Hosted Ollama Cloud `gemma4:31b` as the only supported model | Calls use HTTPS and server-side `OLLAMA_API_KEY`; no model switching or automatic fallback. |
| Typed contracts | Existing Pydantic 2.12 contracts and Unit 1/2 interfaces | Reuse `PlacementQuiz`, rubric, planning, tool, citation, issue, and result contracts; reject invalid model output. |
| Application/UI integration | FastAPI serves the Unit 4 browser UI on loopback; its request handler calls Unit 3 directly in-process | Unit 3 remains an internal typed interface and is not exposed as a separate network service. No message broker or remote service layer is introduced. |
| Dependency management | Existing uv, `pyproject.toml`, `.python-version`, and committed `uv.lock` | Add no dependency for Unit 3 without explicit team approval. |
| Testing | Existing pytest and pinned Hypothesis development dependency | Mock Ollama/HTTP in unit and dedicated integration tests so CI is deterministic and inexpensive; maintain a hosted-model scenario checklist and run targeted manual live-model smoke checks separately because calls consume the project's limited API budget and outputs vary. No automated live-model answer-quality evaluator is present. |
| Local source access | Existing Unit 1 fixed-host, read-only HTTPS adapters only | Unit 3/model cannot choose hosts or issue arbitrary network requests. |

## Model Failure Policy

If hosted `gemma4:31b` is unavailable, times out, or returns unusable output, Unit 3 does not switch models or automatically retry. It preserves completed typed results and allows a student retry in a later turn. Model JSON is requested in the prompt and validated against Pydantic contracts because Ollama Cloud does not support schema-constrained structured outputs; invalid output fails safely.

## Extension Compliance

- **Security Baseline (limited prototype scope):** Compliant. The stack uses the fixed hosted Ollama endpoint, fixed tool/source boundaries, typed validation, server-side API key handling, and no student-content logging/persistence.
- **Resiliency Baseline:** N/A; disabled by the team's recorded decision.
- **Property-Based Testing (partial):** Compliant for PBT-09; the approved pinned Hypothesis framework is reused with no additional dependency.
