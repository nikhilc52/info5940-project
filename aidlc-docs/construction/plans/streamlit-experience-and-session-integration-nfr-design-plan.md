# NFR Design Plan: Local FastAPI Web UI and Session Integration

> **Revision (2026-12-12):** The prior Streamlit NFR design is superseded. The revised FastAPI NFR Requirements and NFR Design were explicitly approved on 2026-12-12.

## Plan Status

Unit 4's original Functional Design and Streamlit NFR Requirements were approved on 2026-12-11. The revised FastAPI NFR Requirements and NFR Design were explicitly approved by the user on 2026-12-12. The design translates the FastAPI selection, local screenshot-guided frontend, privacy, concurrency, and accessibility constraints into logical patterns. Unit 4 remains in the local Python application process; the browser uses a loopback FastAPI boundary. This FastAPI NFR Design stage is approved and complete.

## Design Scope

- **Resilience:** Local UI/model failure behavior and session-safe error handling. Cloud HA, disaster recovery, retries, and multi-region resilience are N/A for this prototype; follow the existing Unit 3 failure contracts.
- **Scalability:** Single-user local sessions and no multi-user hosted deployment; horizontal scaling and shared session stores are N/A.
- **Performance:** No additional UI latency target. Preserve existing Unit 3 end-to-end budgets and prevent duplicate in-flight requests per session.
- **Security:** Trusted project-local HTML/CSS/vanilla JavaScript; safe text insertion for all dynamic content; no student-content logging/persistence; metadata-only diagnostics.
- **Logical components:** Two thin launch entry points sharing one UI/session implementation and one typed Unit 3 composition.

## Execution Steps

- [x] Read approved Unit 4 NFR and tech-stack decisions, Functional Design, security/privacy constraints, and existing Unit 3 NFR Design interfaces.
- [x] Evaluate resilience, scalability, performance, security, and logical component design categories; mark irrelevant cloud patterns N/A with rationale.
- [x] Create this plan and targeted clarification questions for any unresolved implementation boundaries.
- [x] Collect clarification answers and resolve ambiguity for the original Streamlit design. This historical decision is superseded: the revised FastAPI design uses a browser disabled state plus a process-wide server lock and safe rejection of overlapping requests.
- [x] Create `nfr-design-patterns.md` and `logical-components.md` in Unit 4 NFR Design.
- [x] Reconcile the design with the approved FastAPI NFR Requirements, Unit 4 Functional Design, Unit 3 typed boundary, and extension configuration; evaluate resilience, scalability, performance, security, and component boundaries. Existing approved requirements resolve all identified decisions, so no new clarification is needed.
- [x] Complete the patterns and component artifacts, evaluate applicable Security Baseline and partial PBT controls, and validate Markdown/table content.
- [x] Present this revised design and record explicit user approval on 2026-12-12.

## Extension Applicability

- **Security Baseline (limited):** Applicable to trusted static HTML/CSS, safe rendering, local-only state, diagnostics, and bounded errors.
- **Resiliency Baseline:** N/A; disabled.
- **Partial PBT:** Identify session/submission invariants for possible later selective tests; no design-stage property is mandated without a clear invariant.
- The original Streamlit NFR Design was approved on 2026-12-11; that approval is historical. The FastAPI revision received explicit user approval on 2026-12-12.
