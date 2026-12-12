# Component Dependencies and Data Flow: Course AIdvisor

## Dependency Matrix

| Component | Depends on | Provides to |
|---|---|---|
| FastAPI UI/API and session state | Browser static assets; agent service; typed models | Browser receives typed response data; agent receives current message and in-memory snapshot |
| Agent and fixed tool registry | hosted Ollama Cloud `gemma4:31b` client; tool handlers; typed models | FastAPI handler receives response, citations, uncertainty, findings |
| Planning orchestrator | Roster adapter; CU Reviews adapter; catalog repository; mapping; validation | Tool handlers with typed results |
| Roster adapter | httpx; fixed Cornell host; Pydantic models | Course discovery and planning |
| CU Reviews adapter | httpx; fixed CU Reviews hosts; Pydantic models | Course discovery and planning |
| Review sentiment scorer | Retrieved CU Reviews text; local scoring logic/model; typed models | Course discovery and planning |
| Catalog ingestion | httpx; fixed catalog host; parser; Pydantic; catalog index | Curated repository and coverage report |
| Curated repository | Validated public records | Requirement mapping and orchestrator (read-only) |
| Requirement mapping | Curated repository; course records; typed models | Orchestrator and fixed tools |
| Plan validation | Proposed plan; course records; curated requirements | Orchestrator and fixed tools |
| Placement quiz generation (Unit 3 agent) | Unit 1 course-sequence records and citations; hosted Ollama Cloud `gemma4:31b`; bounded quiz/rubric contracts | Unit 4 UI for question display and Unit 2 evaluator through the agent |
| Placement assessment (Unit 2) | Unit 3-generated quiz/key/rubric; student answers; cited course-sequence evidence | Agent service with suggested starting point, rationale, and uncertainty |
| Shared domain models | Pydantic | All application components |

## Communication Pattern

- Direct Python calls with typed request/response models and explicit dependency injection.
- No message broker, separately deployed service tier, or inter-service network APIs.
- FastAPI process memory is the only server-side holder of active student profile, plan, transcript, and quiz key/rubric; service calls receive typed snapshots and do not retain them beyond that session.
- For placement, Unit 3 retrieves relevant sequence evidence, sends only the required evidence and generation context to Ollama Cloud, validates the returned quiz/key/rubric, and orchestrates delivery. FastAPI returns only questions/choices for display and retains the key/rubric server-side; completed answers go through the typed Unit 2 evaluator. Quiz data is not persisted or sent to public-source adapters.
- External adapters perform read-only HTTPS calls to fixed approved hosts. Ollama calls use authenticated HTTPS to ollama.com.

## Data Flow

```mermaid
flowchart TD
    Student[Student browser] --> UI[FastAPI loopback UI and session memory]
    UI --> Agent[Agent service and fixed tool registry]
    Agent --> Ollama[hosted Ollama Cloud `gemma4:31b`]
    Agent --> Orchestrator[Planning orchestrator]
    Agent --> Placement[Placement assessment service]
    Placement --> Agent
    Orchestrator --> Roster[Roster adapter]
    Orchestrator --> Reviews[CU Reviews adapter]
    Reviews --> Sentiment[Local review sentiment scorer]
    Sentiment --> Orchestrator
    Orchestrator --> Mapper[Requirement mapping service]
    Orchestrator --> Validator[Plan validation service]
    Mapper --> Repository[Curated program repository]
    Validator --> Repository
    Roster --> CornellRoster[Cornell Roster over HTTPS]
    Reviews --> CUReviews[CU Reviews over HTTPS]
    Repository --> CatalogData[Validated curated catalog snapshot]
    Ingestion[Catalog scraper and validator] --> Catalog[Cornell Programs Catalog over HTTPS]
    Ingestion --> Repository
    Orchestrator --> Agent
    Agent --> UI
    UI --> Student
```

Text alternative: Student messages enter the local FastAPI endpoint and are passed with an in-memory snapshot to the agent. Unit 3 sends only task-relevant context to hosted Ollama Cloud `gemma4:31b`. For placement, it combines cited Unit 1 course-sequence records with the request to generate a bounded quiz, answer key, and rubric, then validates the response. FastAPI renders questions and captures answers without sending the hidden key/rubric to the browser; Unit 2 scores completed answers deterministically and returns a suggested starting course, rationale, and uncertainty. For other planning, the agent calls the fixed registry and orchestrator, which obtains roster and review data through dedicated adapters, scores review sentiment locally, and reads curated structured catalog requirements. Separate mapping and validation services return typed, cited findings. Catalog ingestion scrapes the undergraduate program index and requirement pages, structures requirement text, validates coverage and legacy remarks, and requests human review before updating the public curated snapshot. The final cited, uncertainty-aware response returns to the browser. Student profile, plan, and quiz answers do not enter ingestion or persistent catalog data.

## Trust and Data Boundaries

- Student data: Active session data remains in local memory and is not persisted or logged. Only task-relevant context is sent to Ollama Cloud for inference; public-source adapters receive only minimal lookup parameters.
- Public source data: Course, review, and catalog data is validated and carries source URLs and retrieval timing where available.
- Review sentiment: A derived score is based on retrieved review text, includes citations and review count, and is distinct from source-provided ratings.
- Catalog integrity: Structure requirement text into program and requirement records. Compare curated program IDs with the catalog's undergraduate program table. Flag missing/duplicate entries and ambiguous data. Preserve legacy remarks as potentially transitional context for straightforward human review on every re-scrape.
- LLM boundary: The model selects among fixed tools. Pydantic validates arguments; endpoint host/path is fixed by adapters. User and review content is untrusted.
- Response boundary: Every factual course, program requirement, or rating claim includes evidence or is labeled unverified. Known plan violations cannot be described as validated.

## Deployment and Process Boundary

The FastAPI app, Python services, adapters, and repository run locally in one application process. The browser connects only to `127.0.0.1`; model inference uses authenticated Ollama Cloud HTTPS. Approved Cornell and CU Reviews data is fetched over verified HTTPS. No cloud service beyond Ollama Cloud, student login/account, persistent student store, or public-facing app endpoint is introduced.
