# Requirements: Course AIdvisor

> **Revision note (2026-12-12):** The team selected hosted Ollama `gemma4:31b` through the Ollama API. Student context needed for model calls may be sent to Ollama Cloud; UI/session state, deterministic services, and source adapters remain local.

## Intent Analysis

- **User request**: Develop the requirements document from the completed Vision and Technical Environment documents using the AI-DLC requirements analysis stage.
- **Request type**: New project requirements definition (greenfield).
- **Scope estimate**: System-wide product requirements spanning a local chat interface, agent orchestration, and public academic data sources.
- **Complexity estimate**: Complex. The product combines multi-turn advising, external data retrieval, requirement mapping, plan generation, validation, and LLM evaluation.
- **Requirements depth**: Comprehensive, based on the multiple user journeys, integrations, and measurable accuracy and privacy requirements already documented by the team.

## Summary

Course AIdvisor is a locally run conversational academic planning assistant for Cornell undergraduate students. It gathers a student's goals, academic background, and constraints; retrieves course, review, and program information; and produces cited recommendations and plans. It is an informational prototype, not an official degree audit or registration system. The provided Vision and Technical Environment documents are the source of the scope and technical decisions below.

## Stakeholders and Users

- **Primary users**: First- and second-year Cornell undergraduates planning future semesters, and third- and fourth-year students checking remaining requirements and planning toward graduation.
- **Supplemental stakeholders**: Cornell academic advisors, who may use the product as a preparation aid; the product must direct students to an advisor for decisions it cannot verify.
- **Project team**: Five student developers building and running the prototype locally.

## Functional Requirements

### Student Profile and Conversation

- **FR-01** The system shall conduct a conversational intake for a student's major, minors, interests, career goals, completed courses, prior knowledge, and course preferences.
- **FR-02** The system shall ask follow-up questions when information needed for a recommendation is missing or ambiguous.
- **FR-03** The system shall accept constraints including credit load, preferred time of day, and maximum review difficulty where the available source data supports them.
- **FR-04** When prior knowledge is unclear for a course sequence, the system shall be able to offer a multiple-choice placement quiz of 10–15 questions, designed to take about 10 minutes for someone experienced with the subject, to assess the student's familiarity with relevant subjects and explain how the result informs its suggested starting point.
- **FR-05** Student profile and plan data shall remain in the active local application session and shall not persist across sessions.

### Course Discovery and Reviews

- **FR-06** The system shall retrieve course offerings from the Cornell Class Roster API for a specified semester and use retrieved data to filter or describe courses by subject, level, credits, semester, and time of day when those fields are available.
- **FR-07** Course descriptions shall include relevant retrieved details such as title, description, credits, instructor, meeting information, prerequisites, forbidden overlaps, and recent or typical offering terms when available. When instructor information is returned by the Cornell Class Roster API, the system shall display it to the student with the course information.
- **FR-08** The system shall retrieve CU Reviews course identifiers and review data through the approved public endpoints and summarize available quality, difficulty, workload, and instructor information.
- **FR-09** The system shall support ranking or filtering recommendations using review constraints, such as a maximum difficulty, when the source data is available.
- **FR-10** If an external source is unavailable or lacks the requested data, the system shall disclose the limitation and shall not fabricate a course, rating, offering, or requirement.

### Requirements and Planning

- **FR-11** The system shall use Cornell undergraduate major and minor requirements from the Cornell Programs Catalog, represented as curated requirement data for every undergraduate program listed in the catalog, to map courses to program requirements. It shall report missing or uncertain program coverage and shall not imply the catalog is complete when it is not.
- **FR-12** The system shall compare a student's entered completed courses and proposed courses with the selected program requirements and identify requirements represented as satisfied and remaining.
- **FR-13** The system shall generate a semester-by-semester plan for up to four semesters (two years) for one or more majors and several minors, subject to available source data and the student's constraints. For the current or upcoming semester, it shall distinguish confirmed course offerings, instructors, and meeting times retrieved for that semester from uncertain information. For future semesters, it may make an offering assumption only when there is a reasonable basis, such as a consistent recent offering pattern; it shall label the assumption and explain its basis. It shall not present an assumed future offering, instructor, or meeting time as confirmed.
- **FR-14** The system shall deterministically check machine-checkable prerequisite problems, forbidden course overlaps, and explicitly represented requirement rules. It shall flag unresolved violations and shall not represent a plan as validated when such deterministic issues remain unresolved. Deterministic results shall be distinguished from the advisory model review in FR-24.
- **FR-24** The system shall invoke a dedicated Plan Evidence Review Agent within Unit 3 for each proposed or revised plan as an advisory check for semantic requirement-fit concerns or unsupported claims. It shall send only the plan, deterministic validation findings, and relevant retrieved/curated roster and catalog evidence to hosted Ollama Cloud `gemma4:31b`. The reviewer has no tool-dispatch authority or arbitrary network access. Its bounded, typed findings shall reference supplied evidence or be marked uncertain, and shall be displayed separately from deterministic validation. It shall not override deterministic violations, convert uncertain mappings to satisfied, or by itself establish that a plan is validated. If the review is unavailable or cannot support a conclusion from the provided evidence, the system shall disclose that limitation.
- **FR-15** The system shall explain the rationale for each recommendation, including relevant student goals, constraints, requirement coverage, course information, and review data when available. When career goals compete with major or minor graduation requirements, it shall prioritize graduation progress, show career-aligned alternatives when feasible, and prompt the student to consult an academic advisor when a significant conflict exists.
- **FR-16** The system shall allow conversational plan refinement, including swapping a course, changing a constraint, and asking why a course was recommended, and shall re-check the revised plan.
- **FR-17** The system may extend planning beyond four semesters, up to eight semesters, only if feasible; the four-semester plan is the defined MVP baseline.

### Grounding, Safety, and User Experience

- **FR-18** Every factual claim about a course, requirement, or rating shall be tied to retrieved or curated source data and include a source citation.
- **FR-19** The system shall label information it cannot verify as unverified.
- **FR-20** For out-of-scope requests, including official exception decisions or unavailable syllabi, the system shall state that it cannot answer and provide a link to Cornell academic advising.
- **FR-23** When a student reports struggling in a course, the system shall respond supportively and may present general planning alternatives, such as reviewing workload or considering available course alternatives. It shall explain that it lacks the context to make difficult individualized academic judgments and recommend that the student consult a human academic advisor.
- **FR-21** The system shall provide a local web chat interface supporting three MVP journeys: first-year planning, upperclassman requirement checking (including possible major-change and graduation-preparation scenarios), and course exploration with an advising handoff (including supportive general guidance when a student reports struggling in a course).
- **FR-22** The system shall not enroll students, check real-time seat availability, provide an official degree audit, or claim to make official advising decisions.

## Non-Functional Requirements

### Performance and Quality

- **NFR-01 Grounding**: 100% of courses named in a response shall exist in retrieved roster data.
- **NFR-02 Plan validity**: At least 95% of evaluated plans shall pass deterministic checks for machine-checkable prerequisite, forbidden-overlap, and explicitly represented requirement rules. These results shall be reported separately from the advisory model review; model-review output shall not be counted as deterministic validation or silently upgrade a plan's status.
- **NFR-03 Citations**: 100% of factual claims about courses, requirements, and ratings shall include a source.
- **NFR-04 Tool use**: The agent shall select and call the appropriate tool for at least 95% of evaluated test queries.
- **NFR-05 Responsiveness**: On a typical team laptop, simple lookups shall complete in under 30 seconds and full multi-semester plans in under 180 seconds.
- **NFR-06 Usability**: At least four of five teammates or test students shall complete a full advising session without help.

### Privacy and Security

- **NFR-07 Local application with hosted inference**: The app, UI, session state, deterministic services, and source adapters run locally. Task-relevant student context may be sent only to Ollama Cloud for `gemma4:31b` inference. The interface discloses hosted processing.
- **NFR-08 Data minimization**: The application shall not request or store names, NetIDs, Cornell credentials, or passwords. Students enter academic information manually; transcript import is out of scope.
- **NFR-09 Session handling**: Student profile and plan data shall remain in memory for the active session and be discarded when the session ends. The product shall have no accounts or cross-session profile storage.
- **NFR-10 Network security**: Requests to approved public Cornell and CU Reviews endpoints and Ollama Cloud shall use HTTPS with certificate verification enabled. The local app makes authenticated outbound requests only to the fixed Ollama Cloud API host; the FastAPI server binds to loopback and is not exposed to the network.
- **NFR-11 Secrets**: Supply the Ollama API key through server-side environment configuration or a git-ignored file. Never commit it, expose it to browser code, or log it.
- **NFR-12 Prototype security**: Apply standard prototype security practices, including validated tool inputs, fixed allow-listed endpoint hosts, safe handling of untrusted review text and user input, and tests for prompt injection and secret exposure. The security extension is enabled at the limited prototype-standard scope selected by the team.

### Maintainability and Testability

- **NFR-13 Test coverage**: Deterministic code shall target at least 80% line coverage and 70% branch coverage.
- **NFR-14 Test isolation**: Unit and integration tests shall mock external HTTP calls and the Ollama client; recorded fixtures shall contain public data only.
- **NFR-15 LLM evaluation**: Maintain at least 15 realistic scenarios mapped to grounding, citations, tool use, out-of-scope handling, and evidence-bounded plan-review behavior, evaluated with hosted `gemma4:31b` when configured. Review scenarios check citations, uncertainty, and non-interference with deterministic findings.
- **NFR-16 Testing strategy**: Include unit, integration, and security tests. End-to-end and performance tests are conditional as described in the Technical Environment. Apply property-based tests selectively to functions where example-based tests are difficult to create; when the appropriate test style is uncertain, the team will decide before writing those tests.

## Technical Constraints and Interfaces

- Python 3.12 or later is the application language; local FastAPI serves the UI/API and Unit 3 calls Ollama Cloud over HTTPS using `gemma4:31b` and a server-side key. The browser makes same-origin requests only to the loopback app.
- Use `uv` for dependency management, with `pyproject.toml`, a committed `uv.lock`, and `.python-version` as specified in the Technical Environment.
- Use Pydantic for validation, `httpx` for HTTP requests, and `pytest` for tests. New libraries require approval by a majority of the five-person team and must not require API keys, paid tiers, or cloud accounts.
- Approved public data sources are the Cornell Class Roster API, CU Reviews `get-by-info` and `get-reviews` endpoints, and the Cornell Programs Catalog. Respect source rate limits and use only public, unauthenticated access.
- The application runs locally. Cloud hosting, containers, Cornell login, and authenticated student data are outside scope; Ollama Cloud is the sole approved hosted inference service.

## MVP Scope Boundaries

In scope: conversational student profiling, placement quizzes, course discovery, course and instructor review summaries, undergraduate program requirement tracking, plans up to four semesters, conversational plan refinement, citations, and explicit handoff for unsupported questions.

Out of scope: Cornell login, transcript import, credentials, enrollment, registration, seat availability, detailed weekly timetable optimization, persistent accounts or plan history, other universities, and cloud deployment. The product provides informational planning assistance and is not an official degree audit.

## Open Decisions and Assumptions

The team resolved the pre-Construction clarification questions as follows:

1. **Planning horizon detail**: Present current or upcoming offerings, instructors, and timings as confirmed when retrieved for that semester. For future semesters, label assumptions and use them only with a reasonable explanation, such as a course's consistent offering in the same season over the last five years.
2. **Career goals versus requirements**: Prioritize progress toward graduation requirements. Show career-aligned alternatives when feasible, and prompt the student to consult an actual academic advisor when a significant conflict exists.
3. **Student struggling in a course**: Respond supportively and offer general alternative paths, while acknowledging that the assistant lacks the context for difficult individualized advice and recommending consultation with a human academic advisor.

The four-semester limit is the MVP requirement; extension to eight semesters is optional and feasibility-dependent. Source availability and accuracy may limit requirement mapping or future-term offerings, so the application must expose those limits rather than imply official or guaranteed outcomes.

## Extension Configuration and Applicability

- **Security Baseline**: Limited scope enabled, interpreted as standard prototype security practices. Applicable here to local data handling, public endpoint constraints, input validation, and prompt-injection considerations; implementation-specific checks remain for later design and code stages.
- **Resiliency Baseline**: Disabled by the team for this prototype; not applied.
- **Property-Based Testing**: Partial scope selected. Apply selectively where example-based tests are difficult; the team's specific uncertainty rule is retained. PBT-02, PBT-03, PBT-07, PBT-08, and PBT-09 are the configured blocking rules when applicable during later testing/design stages; detailed applicability will be assessed then.

## Requirements Acceptance Criteria

The 2026-12-11 plan-review scope revision was explicitly approved by the team.

The requirements, including the 2026-12-11 plan-review revision, were explicitly approved by the team. In later implementation review, the measurable success criteria above will be assessed with test scenarios and usability sessions. This document records requirements; stage authorization and completion are tracked in `aidlc-state.md`.
