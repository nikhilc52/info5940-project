# NFR Requirements Plan: Local FastAPI Web UI and Session Integration

## Plan Status

This plan is revised on 2026-12-12 after the user selected FastAPI and supplied an expanded Class Roster screenshot. It replaces the Streamlit-specific NFR decision and assesses the local FastAPI UI/API, server-memory session, screenshot fidelity, and two demo launches. Python 3.12+, hosted Ollama Cloud `gemma4:31b`, direct typed in-process Unit 3 calls, and task-relevant hosted inference with transient local state apply. The original Streamlit NFR approval remains historical; the user explicitly approved this FastAPI NFR Requirements package on 2026-12-12.

## Unit Context

- **Unit:** Unit 4 — Local FastAPI Web UI and Session Integration.
- **Scope:** Two separately launched fixed-size decorative shells, common chat/session presentation, quiz form, result rendering, and session reset.
- **Dependencies:** Unit 3 local agent; shared typed response/session/quiz contracts; FastAPI/Uvicorn and a transient in-memory session store.
- **Approved NFR context:** local UI/session handling with task-relevant hosted inference; no student-content persistence/logging; content-free operational metadata only if logged; native accessible widgets; full transcript with no duplicate submission; all-at-once quiz; expandable citations; deterministic validation results in collapsed work details; hosted-processing disclosure; bounded transparent error display.

## Execution Steps

- [x] Read approved Unit 4 Functional Design, project requirements and technical environment, NFR rules, and extension configuration.
- [x] Inventory applicable performance, usability/accessibility, privacy/security, maintainability, dependency, and operational needs for the two demo launches.
- [x] Identify unresolved measurable targets or implementation choices requiring team input; mark cloud scalability/HA and production deployment concerns N/A for this local demo.
- [x] Create this plan and a dedicated clarification question file.
- [x] Collect answers and resolve ambiguity or contradictions. All six primary answers and both clarifications are recorded inline; no unresolved contradictions remain.
- [x] Prepare `nfr-requirements.md` and `tech-stack-decisions.md` in the Unit 4 NFR Requirements directory.
- [x] Validate upstream NFR consistency, document extension compliance, and validate Markdown content. The earlier no-JavaScript constraint is superseded by the FastAPI decision; this revision uses local HTML/CSS/vanilla JavaScript and keeps logging content-free.
- [x] Present the original Streamlit artifacts and obtain explicit team approval (user approved on 2026-12-11; historical).
- [x] Present this FastAPI NFR Requirements revision and record explicit user approval on 2026-12-12.

## Extension Applicability

- **Security Baseline (limited prototype scope):** Applicable to session privacy, no student-content logs/persistence, typed inputs, safe errors, and local/network boundaries.
- **Resiliency Baseline:** N/A; disabled.
- **Property-Based Testing (partial):** Applicable only to selected deterministic state/contract invariants; honor PBT-02/03/07/08/09 applicability and use ordinary UI scenarios where more suitable.

