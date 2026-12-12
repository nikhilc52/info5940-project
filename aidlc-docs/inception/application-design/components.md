# Application Components: Course AIdvisor

## Scope

The design describes a local FastAPI application process, static browser frontend, and in-process Python components. The browser reaches only the loopback UI/API; the agent and domain services remain in-process modules, not separately deployed services. Detailed matching, parsing, scheduling, and validation rules belong in Functional Design.

## Components

### FastAPI Web UI and Session State

- Purpose: Serve the local chat experience and hold the active student's profile, conversation, plan, and quiz secrets in process memory.
- Demo presentation: provide two fixed-size, purely local decorative shells, one modeled on the Cornell Class Roster Fall 2026 Browse page and one on the Cornell Programs of Study page. Both host the same chat textbox and use the same hosted model/application backend. Their page controls are static decoration; neither loads Cornell pages or data at runtime, and responsive layout is not required.
- Responsibilities: Collect goals and supported constraints; ask for missing information; render the Unit 3-generated placement quiz as a multi-turn interaction; capture answers in active session memory and show the resulting suggested starting point and rationale, citations, uncertainty, and advising handoffs; clear state when the session ends.
- The plan view displays deterministic validation and advisory model-review findings as distinct result sections, including whether the advisory review was unavailable or inconclusive.
- Interfaces: `GET /` serves the selected static page; `POST /api/chat` accepts a bounded typed message/context request and returns typed results; `POST /api/placement/*` serves the typed quiz/assessment interactions; `POST /api/session/end` clears the active session.
- Boundary: Bind only to `127.0.0.1`; browser requests are same-origin and host/origin-checked. Student profile and plan remain in local process memory, expire after 30 minutes idle, and are cleared on reset/end. Never write them to files, logs, databases, browser storage, or cross-session stores. Send only task-relevant context to Ollama Cloud for inference; public-source queries contain only minimum lookup parameters.

### Agent Service and Fixed Tool Registry

- Purpose: Coordinate the hosted Ollama Cloud `gemma4:31b` model, multi-turn conversation, and capability selection.
- Responsibilities: Build model context; offer a fixed registry of narrowly scoped tools; validate arguments with Pydantic; route calls through application services; generate evidence-grounded placement questions and a matching answer key/rubric through hosted Ollama Cloud `gemma4:31b`, validate the quiz packet, conduct its multi-turn delivery, and pass completed answers to the Unit 2 placement evaluator; make a separate hosted model-review pass over proposed plans using only the plan, deterministic findings, and supplied roster/catalog evidence; return structured advisory findings with evidence references; explain findings and limitations without overstating certainty; treat user and review text as untrusted.
- Interfaces: respond(snapshot: SessionSnapshot, message: str) -> AssistantResponse; list_tools() -> Sequence[ToolDefinition]; dispatch_tool(name: str, arguments: Mapping[str, object]) -> ToolResult.
- Boundary: Calls hosted Ollama Cloud `gemma4:31b` only. It does not decide official academic eligibility, override deterministic findings, or invent missing facts.

The Plan Evidence Review Agent is a dedicated logical reviewer role within Unit 3. Unit 3 sends its bounded request to hosted Ollama Cloud `gemma4:31b` through the fixed model client. Its semantic findings are advisory and separate from deterministic plan validation; it cannot override known violations or turn an uncertain requirement mapping into a satisfied result. The reviewer role has no tool dispatch or arbitrary network access.

### Cornell Roster Adapter

- Purpose: Retrieve course and term information from the approved Cornell Class Roster API.
- Responsibilities: Use fixed HTTPS host/path configuration, bounded query parameters, timeouts and rate limits; validate response shapes; produce typed records with provenance and source URLs.
- Interface: search_courses(query: CourseQuery) -> SourceResult[Sequence[CourseRecord]].

### CU Reviews Adapter

- Purpose: Retrieve public course identifiers and review data from approved endpoints.
- Responsibilities: Validate inputs and response shapes; mark review text as untrusted; preserve provenance; disclose unavailable or missing fields; provide review text to a local sentiment scorer.
- Interfaces: resolve_course(query: CourseIdentityQuery) -> SourceResult[CourseReviewIdentity]; get_reviews(identity: CourseReviewIdentity) -> SourceResult[ReviewSummaryInput].

### Review Sentiment Scorer

- Purpose: Produce a sentiment score from retrieved CU Reviews text for course comparison.
- Responsibilities: Score only available review text locally; return a bounded, typed score with review count and citations to source reviews; distinguish derived sentiment from CU Reviews' own ratings and disclose when there is insufficient text.
- Interface: score_reviews(reviews: Sequence[ReviewRecord]) -> ReviewSentimentResult.
- Boundary: Scoring method and aggregation are detailed in Functional Design. Do not send review text to a hosted service or present the derived score as an official CU Reviews rating.

### Cornell Catalog Scraper and Curated Program Repository

- Purpose: Maintain curated requirement records for every undergraduate program listed in the Cornell Programs Catalog.
- Responsibilities: Parse the catalog's undergraduate program table as the coverage inventory; extract program pages into structured requirement records; retain source URLs, retrieval time, and legacy remarks; validate records and compare repository coverage with the inventory; request a human review of each re-scraped catalog snapshot before accepting it. Keep that review lightweight because requirements are expected to be straightforward. Refresh intermittently between semester transitions.
- Interfaces: scrape_program_index() -> SourceResult[Sequence[ProgramIndexEntry]]; parse_program_page(entry: ProgramIndexEntry) -> SourceResult[ProgramRequirementRecord]; validate_catalog_snapshot(snapshot: CatalogSnapshot) -> CatalogValidationReport; repository get_program(program_id) -> ProgramRequirementRecord | None; search_programs(query, max_results) -> Sequence[ProgramRequirementRecord]; list_programs() -> Sequence[ProgramRequirementRecord]; coverage_report() -> CatalogCoverageReport. Agent-facing tools return title/ID search matches or exact matches, never the entire catalog.
- Boundary: Repository is read-only to application services and contains curated public catalog data in a structured form suitable for mapping (program identity, requirement groupings, requirement text, source provenance, and any applicable remarks). It never stores student profiles or plans. Every re-scraped candidate is reviewed by a person before replacing the active curated snapshot. Legacy remarks remain attributed context and are not silently interpreted as current requirements.

### Requirement Mapping Service

- Purpose: Compare manually entered completed/proposed courses with selected curated program requirements.
- Responsibilities: Produce apparent satisfied/remaining mappings, evidence and citations; mark uncertain or unrepresented requirements; distinguish informational matching from an official degree audit.
- Interface: map_progress(request: RequirementMappingRequest) -> RequirementMappingResult.

### Plan Validation Service

- Purpose: Deterministically check a proposed semester plan against available course and requirement data.
- Responsibilities: Check represented coverage, known prerequisites, forbidden overlaps, and other approved constraints supported by validated data; return findings and evidence; never label unresolved violations as validated.
- Boundary: Reports machine-checkable outcomes only. Semantic model-review findings are carried separately and never replace deterministic checks.
- Interface: validate_plan(request: PlanValidationRequest) -> PlanValidationResult.

### Planning Orchestrator

- Purpose: Assemble data and coordinate services for recommendations and refinement.
- Responsibilities: Request roster/review/catalog data; call mapping and validation; return typed evidence to the agent with source and uncertainty metadata.
- Interface: build_or_refine_plan(request: PlanningRequest) -> PlanningResult.

### Placement Assessment Service

- Purpose: Support a student's choice of a starting course in a sequence when prior knowledge is unclear.
- Responsibilities: Deterministically evaluate answers against the Unit 3-generated quiz key/rubric and relevant course-sequence evidence; return a suggested starting point with an explainable rationale and uncertainty. Do not generate quiz questions or treat the result as verified academic placement or official advice.
- Interface: assess_placement(request: PlacementAssessmentRequest) -> PlacementAssessmentResult.
- Boundary: Unit 2 owns deterministic answer scoring only; Unit 3 owns question, answer-choice, and matching key/rubric generation. The assessment capability does not make official eligibility or enrollment decisions.

### Shared Domain Models and Provenance

Shared Pydantic types include SessionSnapshot, CourseQuery, CourseRecord, ProgramIndexEntry, ProgramRequirementRecord, SourceCitation, SourceResult[T], RequirementMappingRequest, RequirementMappingResult, PlanValidationRequest, PlanValidationResult, PlacementQuestion, PlacementQuiz, PlacementRubric, PlacementAssessmentRequest, PlacementAssessmentResult, and AssistantResponse. Models validate shapes, bounds, identifiers, optionality, and provenance, and represent source failures and uncertainty as data.

## Cross-Cutting Constraints

- FastAPI/Uvicorn bind to loopback; the app also calls the fixed Ollama Cloud API and approved Cornell/CU Reviews sources over HTTPS.
- Student profile and plan are session-only and excluded from logs and persistent stores.
- Every factual course, requirement, or rating claim carries a source citation; uncertain/unavailable facts are labeled.
- The tool registry and endpoint allow-list are fixed; model and untrusted text never supply arbitrary URLs or executable instructions.
- Catalog coverage is checked against its undergraduate program table. Retrieval time is recorded. Transitional legacy remarks are surfaced for review.
- The product is informational, not an official degree audit or advising decision service.
