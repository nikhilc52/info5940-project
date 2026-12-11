# Tech Stack Decisions: Agent Orchestration and Fixed Tools

## Scope and Status

Unit 3 reuses the approved local Python application stack. These decisions reflect the team's answers to the NFR clarification questions and were explicitly approved on 2026-12-11.

## Decisions

| Area | Decision | Rationale / constraint |
|---|---|---|
| Runtime | Python 3.12+ in the existing single-process application | Matches the approved project environment and in-process Unit 1/2/4 interfaces. |
| Model serving | Local Ollama with `qwen3:8b` as the only supported model | The team chose no automatic model switch. A model change requires revising the approved setup through the team process. No hosted model calls. |
| Typed contracts | Existing Pydantic 2.12 contracts and Unit 1/2 interfaces | Reuse `PlacementQuiz`, rubric, planning, tool, citation, issue, and result contracts; reject invalid model output. |
| Application/UI integration | Existing Streamlit interface and direct Python calls | Unit 3 orchestrates; Unit 4 owns UI/session state. No message broker or network service layer. |
| Dependency management | Existing uv, `pyproject.toml`, `.python-version`, and committed `uv.lock` | Add no dependency for Unit 3 without explicit team approval. |
| Testing | Existing pytest and pinned Hypothesis development dependency | Mock Ollama/HTTP in ordinary tests; use local-model scenarios separately; keep selected deterministic properties reproducible. |
| Local source access | Existing Unit 1 fixed-host, read-only HTTPS adapters only | Unit 3/model cannot choose hosts or issue arbitrary network requests. |

## Model Failure Policy

If `qwen3:8b` is unavailable, times out, or returns unusable output, Unit 3 does not switch models and does not automatically retry. It preserves completed typed results, reports incomplete work, keeps the conversation open, and allows a student-initiated retry in a later turn. This policy applies to quiz generation and Plan Evidence Review Agent calls.

## Extension Compliance

- **Security Baseline (limited prototype scope):** Compliant. The stack retains local-only inference, fixed tool/source boundaries, typed validation, and no student-content logging/persistence.
- **Resiliency Baseline:** N/A; disabled by the team's recorded decision.
- **Property-Based Testing (partial):** Compliant for PBT-09; the approved pinned Hypothesis framework is reused with no additional dependency.