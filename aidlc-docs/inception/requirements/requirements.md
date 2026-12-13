# Requirements: Course AIdvisor

> **Revision note (2026-12-12):** The team selected hosted Ollama `gemma4:31b` through the Ollama API. Student context needed for model calls may be sent to Ollama Cloud; UI/session state, deterministic services, and source adapters remain local.

> **Design reconciliation note (2026-12-12):** Final unit designs were reviewed against requirements and stories. FR-04, FR-11–FR-13, and NFR-15 now state the approved evidence boundaries, catalog review gate, roster-confirmed plan policy, and quiz evaluation coverage.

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
- **FR-04** When prior knowledge is unclear for a course sequence, the system shall be able to offer a multiple-choice placement quiz of 10–15 questions, designed to take about 10 minutes for someone experienced with the subject, to assess readiness for a target course and explain how the result informs its suggested starting point. Quiz questions, answer choices, and scoring criteria shall use only supplied descriptions of prerequisite courses explicitly identified by the target course's prerequisite field; the target course description shall not be used to generate quiz content. If that evidence is missing or insufficient, the system shall not generate a partial or unsupported quiz and shall disclose the limitation. The result shall explain its score and readiness criteria without revealing the answer key or item-level rubric.
- **FR-05** Student profile and plan data shall remain in the active local application session and shall not persist across sessions.

### Course Discovery and Reviews

- **FR-06** The system shall retrieve course offerings from the Cornell Class Roster API for a specified semester and use retrieved data to filter or describe courses by subject, level, credits, semester, and time of day when those fields are available.
- **FR-07** Course descriptions shall include relevant retrieved details such as title, description, credits, instructor, meeting information, prerequisites, forbidden overlaps, and recent or typical offering terms when available. When instructor information is returned by the Cornell Class Roster API, the system shall display it to the student with the course information.
- **FR-08** The system shall retrieve CU Reviews course identifiers and review data through the approved public endpoints and summarize available quality, difficulty, workload, and instructor information.
- **FR-09** The system shall support ranking or filtering recommendations using review constraints, such as a maximum difficulty, when the source data is available.
- **FR-10** If an external source is unavailable or lacks the requested data, the system shall disclose the limitation and shall not fabricate a course, rating, offering, or requirement.

### Requirements and Planning

- **FR-11** The system shall use Cornell undergraduate major and minor requirements from the Cornell Programs Catalog, represented as curated requirement data for every undergraduate program listed in the catalog, to map courses to program requirements. Only a reviewed and activated catalog snapshot may support requirement mapping. Each represented requirement group shall retain its source citation and relevant source excerpt. The system shall report missing or uncertain program coverage and shall not imply the catalog is complete when it is not.
- **FR-12** The system shall compare a student's entered completed courses and proposed courses with the selected program requirements and identify requirements represented as satisfied and remaining. Only matches supported by explicit deterministic rules or an explicitly represented user/advisor confirmation may count as satisfied. Agent-proposed prose matches shall remain labeled unverified and shall not count as satisfied until supported by one of those bases.
- **FR-13** The system shall generate a semester-by-semester plan for up to four semesters (two years) for one or more majors and several minors, subject to available source data and the student's constraints. Every course scheduled in a generated plan shall have a validated roster record matching its planned term; user-proposed or assumed offerings without a matching record shall not be scheduled. If matching roster data is unavailable, the system shall leave the course unscheduled and disclose the limitation. Future offering patterns may be described separately as cited, explicitly labeled possibilities, not as scheduled courses or confirmed offerings.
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
- **NFR-12 Prototype security**: Apply standard prototype security practices, including validated tool inputs, fixed allow-listed endpoint hosts, safe handling of untrusted review text and user input, and automated checks for tool-input validation and credential/error redaction. The current test suite has no dedicated prompt-injection test or repository secret scanner; this statement records the implemented test scope and does not weaken the required safe handling of untrusted content. The security extension is enabled at the limited prototype-standard scope selected by the team.

### Maintainability and Testability

- **NFR-13 Test coverage**: Deterministic code shall target at least 80% line coverage and 70% branch coverage.
- **NFR-14 Test isolation**: Unit and integration tests shall mock external HTTP calls and the Ollama client; recorded fixtures shall contain public data only.
- **NFR-15 LLM scenario inventory**: Maintain at least 15 scenario descriptions mapped to course and requirement grounding, citations, tool use, out-of-scope handling, evidence-bounded plan-review behavior, and placement-quiz grounding and answer-key/rubric alignment. The current automated check verifies inventory size and representative categories only; it does not run hosted inference or score model responses. Automated tests use mocked model responses to keep CI deterministic and inexpensive. Targeted live-model smoke checks consume the project's limited API budget and can vary; their pass status is user-reported and verifies expected behavior without providing per-scenario answer-quality metrics.
- **NFR-16 Testing strategy**: Include unit tests, dedicated cross-module integration tests, automated browser workflows with a fake agent, and security checks as described in the Technical Environment. Local HTTP performance measurement is automated; hosted-operation timing and live-model end-to-end checks are targeted manual procedures. Apply property-based tests selectively to functions where example-based tests are difficult to create; when the appropriate test style is uncertain, the team will decide before writing those tests.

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

1. **Planning horizon detail**: A course may be scheduled only when its roster record matches the planned term. Future offering patterns may be shown separately as cited, labeled possibilities, but are not scheduled without matching roster evidence.
2. **Career goals versus requirements**: Prioritize progress toward graduation requirements. Show career-aligned alternatives when feasible, and prompt the student to consult an actual academic advisor when a significant conflict exists.
3. **Student struggling in a course**: Respond supportively and offer general alternative paths, while acknowledging that the assistant lacks the context for difficult individualized advice and recommending consultation with a human academic advisor.

The four-semester limit is the MVP requirement; extension to eight semesters is optional and feasibility-dependent. Source availability and accuracy may limit requirement mapping or future-term offerings, so the application must expose those limits rather than imply official or guaranteed outcomes.

## Extension Configuration and Applicability

- **Security Baseline**: Limited scope enabled, interpreted as standard prototype security practices. Applicable here to local data handling, public endpoint constraints, input validation, and safe handling of untrusted text. The current suite has no dedicated prompt-injection test or repository secret scanner, as recorded in NFR-12 and the Technical Environment.
- **Resiliency Baseline**: Disabled by the team for this prototype; not applied.
- **Property-Based Testing**: Partial scope selected. Apply selectively where example-based tests are difficult; the team's specific uncertainty rule is retained. PBT-02, PBT-03, PBT-07, PBT-08, and PBT-09 are the configured blocking rules when applicable during later testing/design stages; detailed applicability will be assessed then.

## Requirements Acceptance Criteria

The requirements, including the 2026-12-11 plan-review scope revision, were explicitly approved by the team. These criteria remain product targets; the Build and Test summary records measured build, automated-test, and coverage results, distinguishes user-reported manual checks, and documents that the hosted-model scenario inventory does not evaluate model quality and that the usability target was not independently measured. Stage authorization and completion are tracked in `aidlc-state.md`.
