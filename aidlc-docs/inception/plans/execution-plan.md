# Execution Plan: Course AIdvisor

## Detailed Analysis Summary

### Scope
- **Project type**: Greenfield; the approved application has since been implemented and verified.
- **Delivered scope**: A locally run conversational academic planning assistant, including its FastAPI-served local web interface, agent orchestration, data-source tools, requirement mapping, plan validation, and test suite.
- **Affected components**: New application components only. No existing package or deployment stack requires migration.

### Change Impact Assessment
- **User-facing changes**: Yes. This creates a chat experience for student profiling, course exploration, planning, and advising handoff.
- **Structural changes**: Yes. The application needs coordinated UI, orchestration, tool, and deterministic planning components.
- **Data model changes**: Yes. Student session state, course/review records, curated program requirements, and plans need typed representations.
- **API changes**: Yes. The application will call approved public Cornell roster and CU Reviews endpoints; program requirements will be sourced from the Cornell Programs Catalog.
- **NFR impact**: High relevance. Grounding, citations, local-only student data, input validation, privacy, performance, and evaluation targets shape design and implementation.

### Risk Assessment
- **Risk level**: High. Incorrect prerequisite or requirement advice could mislead students; public data gaps and hosted model uncertainty require citations, disclosure, and deterministic checks.
- **Rollback complexity**: Easy for a local prototype; changes can be reverted without production migration.
- **Testing complexity**: Complex. Requires deterministic validation and mocked integrations plus a hosted Gemma scenario inventory and manual usability/performance checks. The inventory is not an automated hosted-model evaluator; reported manual results are identified as user-reported.

## Workflow Visualization

### Mermaid Diagram
```mermaid
flowchart TD
    Start(["Requirements approved"])
    WD["Workspace Detection<br/>COMPLETED"]
    RE["Reverse Engineering<br/>SKIP: greenfield"]
    RA["Requirements Analysis<br/>COMPLETED"]
    US["User Stories<br/>COMPLETED"]
    WP["Workflow Planning<br/>COMPLETED"]
    AD["Application Design<br/>COMPLETED"]
    UG["Units Generation<br/>COMPLETED"]
    FD["Functional Design<br/>COMPLETED"]
    NR["NFR Requirements<br/>COMPLETED"]
    ND["NFR Design<br/>COMPLETED"]
    ID["Infrastructure Design<br/>SKIPPED: local prototype"]
    CG["Code Generation<br/>COMPLETED"]
    BT["Build and Test<br/>COMPLETED and APPROVED"]
    OPS["Operations<br/>INTENTIONALLY NOT STARTED"]
    End(["Complete"])
    Start --> WD --> RA --> US --> WP --> AD --> UG --> FD --> NR --> ND --> CG --> BT --> End
    RE -.-> RA
    ID -.-> CG
    BT -.-> OPS
    style Start fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000
    style WD fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style RE fill:#BDBDBD,stroke:#424242,stroke-width:2px,stroke-dasharray: 5 5,color:#000
    style RA fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style US fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style WP fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style AD fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style UG fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style FD fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style NR fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style ND fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style ID fill:#BDBDBD,stroke:#424242,stroke-width:2px,stroke-dasharray: 5 5,color:#000
    style CG fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style BT fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style OPS fill:#BDBDBD,stroke:#424242,stroke-width:2px,stroke-dasharray: 5 5,color:#000
    style End fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000
```

### Text Alternative
1. INCEPTION: workspace detection, requirements analysis, user stories, workflow planning, application design, and units generation completed; reverse engineering skipped because this is greenfield.
2. CONSTRUCTION: The original Functional Design, NFR Requirements, NFR Design, Code Generation, and Build and Test stages are complete; Build and Test was explicitly approved. Approval of the hosted Gemma revisions to Unit 3 NFR Requirements and NFR Design is reconciled: on 2026-12-12 the team confirmed that prior approval had been omitted from the AI-DLC record and explicitly reaffirmed approval. Infrastructure Design was skipped because deployment is local and no infrastructure changes were required.
3. OPERATIONS: intentionally not started at the user's direction; deployment and monitoring remain outside the approved work.

## Phases to Execute

### INCEPTION
- [x] Workspace Detection (completed)
- [x] Reverse Engineering (assessed and skipped at project start: no pre-existing application code)
- [x] Requirements Analysis (completed with explicit approval)
- [x] User Stories — **COMPLETED**. Personas and stories, including revised Economics major-change and ORIE graduation-preparation outcomes, explicitly approved on 2026-11-21.
- [x] Workflow Planning — **COMPLETED**. This execution plan was explicitly approved on 2026-11-21.
- [x] Application Design — **COMPLETED**. Approved design artifacts define the UI, orchestration, data access, planning components, and their contracts.
- [x] Units Generation — **COMPLETED**. Approved artifacts define dependency-ordered units, story coverage, and code organization.

### CONSTRUCTION
- [x] Functional Design — **COMPLETED** for all four units; approved design artifacts are recorded under `aidlc-docs/construction/`.
- [x] NFR Requirements — **COMPLETED** for the original four-unit baselines; approved requirements and stack decisions are recorded under `aidlc-docs/construction/`.
- [x] Unit 3 hosted `gemma4:31b` NFR Requirements revision — prior approval confirmed by the team and current approval recorded on 2026-12-12; see `aidlc-docs/construction/plans/hosted-unit3-nfr-approval-questions.md`.
- [x] NFR Design — **COMPLETED** for the original four-unit baselines; approved logical components and patterns are recorded under `aidlc-docs/construction/`.
- [x] Unit 3 hosted `gemma4:31b` NFR Design revision — prior approval confirmed by the team and current approval recorded on 2026-12-12; see `aidlc-docs/construction/plans/hosted-unit3-nfr-approval-questions.md`.
- [x] Infrastructure Design — **SKIPPED**. The prototype runs as local processes and has no cloud, container, or deployment infrastructure to design.
- [x] Code Generation — **COMPLETED** for all four units; generated code was reviewed and approved.
- [x] Build and Test — **COMPLETED and APPROVED**. See `aidlc-docs/construction/build-and-test/build-and-test-summary.md` for results and limits.

### OPERATIONS
- [ ] Operations — **INTENTIONALLY NOT STARTED** at the user's direction. Deployment and monitoring remain outside MVP scope.

## Extension Applicability

- **Security Baseline**: Enabled at limited prototype-standard scope. Apply relevant controls in design and construction, including validated inputs, fixed endpoint allow-lists, safe handling of untrusted review text, and local data handling. Current automated checks cover input validation and credential/error redaction; documented manual checks cover web boundaries and data handling. No dedicated prompt-injection test or repository secret scanner is present.
- **Resiliency Baseline**: Disabled by the team; not applicable and not loaded.
- **Property-Based Testing**: Partially enabled. Use selectively where example-based tests are difficult to create; ask the team when test style is uncertain. Apply configured PBT rules only where relevant.

## Estimated Timeline

- **Original target completion date**: December 16, 2026; all approved inception and construction work completed on December 12, 2026.
- **Available effort**: Approximately 5 team hours per week.
- **Planning window**: November 21 through December 16, 2026 (about 3.5 weeks, or approximately 17.5 team hours).
- **Total planned stages**: The inception plan covered the initial project lifecycle; all approved inception and construction work is now complete, while Operations remains intentionally unstarted.
- **Schedule assumption at plan approval**: This was a compressed estimate based on roughly 17.5 available team hours. The approved inception and construction work is now complete; any future Operations work is outside this plan and requires a new direction.

## Success Criteria

- **Primary goal**: Deliver a locally run student advising prototype grounded in approved public and curated data sources.
- **Key deliverables**: Approved user stories and design artifacts; dependency-ordered units; working local chat, source tools, requirement mapping, and plan validation; build and test instructions and results.
- **Quality gates**: Preserve the approved grounding, plan validity, citation, tool-use, responsiveness, usability, local-data, coverage, and security targets. The LLM scenarios are maintained as a checklist; current manual hosted-model smoke results are user-reported and do not provide per-scenario metric scores. Disclose limitations and hand off unsupported decisions to Cornell advising.
