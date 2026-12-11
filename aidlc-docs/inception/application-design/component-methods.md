# Component Methods: Course AIdvisor

Method signatures below are high-level contracts. Detailed matching algorithms, parsing rules, scheduling behavior, retries, and error policy are deferred to Functional Design. SourceResult[T] carries validated data or typed issues and applicable provenance.

## Shared Models

- SourceCitation: source_name, validated source URL, retrieval time, optional source excerpt.
- SourceResult[T]: optional data, citations, issues, and completeness indicator.
- SessionSnapshot: student profile, optional plan, and conversation turns; quiz answers remain in active session state only as needed for the interaction.
- PlacementAssessmentRequest: relevant course-sequence context and the student's submitted answers, with only the minimum student context needed for assessment.
- PlacementAssessmentResult: suggested starting course, rationale tied to submitted answers and available course-sequence evidence, and uncertainty or insufficiency issues.
- AssistantResponse: message, citations, uncertainty explanations, and optional plan findings or placement result.

Source URL validation is constrained to approved hosts in implementation. SessionSnapshot must not be serialized to persistent storage or logs.

## Streamlit UI and Session State

- render_chat() -> None: collect current message and render conversation.
- read_session_snapshot() -> SessionSnapshot: build a typed snapshot from local session memory only.
- render_response(response: AssistantResponse) -> None: display message, citations, uncertainty, and findings.
- clear_session() -> None: release profile and plan state when session ends or is reset.

## Agent Service and Tool Registry

- respond(snapshot: SessionSnapshot, message: str) -> AssistantResponse: call local Ollama, process bounded tool calls, and return cited typed response.
- list_tools() -> Sequence[ToolDefinition]: expose only fixed approved tool definitions.
- dispatch_tool(name: ToolName, arguments: Mapping[str, object]) -> ToolResult: validate tool and arguments, then dispatch; reject unknown tools and malformed arguments without network access.
- Plan Evidence Review Agent — review_plan_evidence(plan: ProposedPlan, deterministic_result: PlanValidationResult, evidence: Sequence[CourseRecord | RequirementGroup]) -> AdvisoryPlanReviewResult: make a separate local Ollama review using only supplied plan/check/evidence context; return cited concerns, uncertainty, or no additional concern. This logical agent role is advisory and cannot override deterministic validation; it has no tools or network access.

## Source Adapters

- search_courses(query: CourseQuery) -> SourceResult[Sequence[CourseRecord]]: return validated course facts and citations from fixed Cornell Roster host.
- resolve_course(query: CourseIdentityQuery) -> SourceResult[CourseReviewIdentity]: resolve a course through the approved CU Reviews endpoint.
- get_reviews(identity: CourseReviewIdentity) -> SourceResult[ReviewSummaryInput]: return review inputs with provenance and untrusted-content metadata.
- score_reviews(reviews: Sequence[ReviewRecord]) -> ReviewSentimentResult: derive a locally computed sentiment score from available review text, with review count, citations, and an insufficient-data indicator.

Adapters return explicit issues for unavailable or incomplete data and do not fabricate records.
Sentiment is a derived measure, separate from source-provided quality/difficulty ratings. Its scale and aggregation method are deferred to Functional Design.

## Catalog Scraper and Repository

- scrape_program_index() -> SourceResult[Sequence[ProgramIndexEntry]]: parse the catalog table of currently offered undergraduate programs; retain citation and retrieval time.
- parse_program_page(entry: ProgramIndexEntry) -> SourceResult[ProgramRequirementRecord]: extract requirements into structured fields and retain legacy remarks with source location and retrieval time.
- validate_catalog_snapshot(snapshot: CatalogSnapshot) -> CatalogValidationReport: compare parsed programs with index and report gaps, duplicates, invalid records, and transitional remarks requiring review.
- get_program(program_id: ProgramId) -> ProgramRequirementRecord | None; list_programs() -> Sequence[ProgramRequirementRecord]; coverage_report() -> CatalogCoverageReport.

The repository exposes structured curated records and coverage status only. Refresh is intermittent between semester transitions. Each re-scraped candidate is validated and then presented for a straightforward human review before it becomes active. The review does not require a heavyweight approval workflow; it checks the new structured requirements and any flagged legacy remarks.

## Domain Services

- map_progress(request: RequirementMappingRequest) -> RequirementMappingResult: report apparent requirement status, evidence, citations, unmatched items, and uncertainty.
- validate_plan(request: PlanValidationRequest) -> PlanValidationResult: return known violations and status; unresolved issues prevent a validated status.
- build_or_refine_plan(request: PlanningRequest) -> PlanningResult: orchestrate approved adapters/repositories, mapping, and validation for a new or revised plan.

The agent service invokes `review_plan_evidence` after deterministic validation for a new or revised plan and passes the separate result to the UI. If the local model call fails, the deterministic result is retained and the missing advisory review is disclosed.
- assess_placement(request: PlacementAssessmentRequest) -> PlacementAssessmentResult: evaluate placement quiz answers for a course sequence and return an explainable suggested starting point with uncertainty; this is informational, not an official placement decision.

## Placement Quiz Interaction

- begin_placement_assessment(context: PlacementContext) -> PlacementQuiz: prepare a 10–15 question multiple-choice quiz when prior knowledge is unclear; the quiz is designed to take about 10 minutes for someone experienced with the subject.
- submit_placement_answers(quiz_id: QuizId, answers: Sequence[PlacementAnswer]) -> PlacementAssessmentResult: pass the student's answers to the placement assessment capability and return its suggested starting point, rationale, and uncertainty.
- decline_placement_assessment(quiz_id: QuizId) -> PlacementOutcome: return an unresolved/uncertain outcome so the agent can ask for relevant background or explain the limitation instead of claiming verified placement.

Quiz state and answers are held only in active local session memory and are not logged, persisted, or sent to external data services. Detailed question generation, scoring, and course-sequence logic are deferred to Functional Design.

Results are informational, not official academic determinations.

## Dependency Injection

Construct adapters, repositories, local model client, clock, and service objects at application startup and inject them into the orchestrator and tool handlers. Boundaries use direct Python calls and typed models. No message broker, network service layer, arbitrary URL parameter, or student-data persistence adapter is included.
