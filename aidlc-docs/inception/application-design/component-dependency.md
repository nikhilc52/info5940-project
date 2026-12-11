# Component Dependencies and Data Flow: Course AIdvisor

## Dependency Matrix

| Component | Depends on | Provides to |
|---|---|---|
| Streamlit UI and session state | Agent service; typed models | Agent with current message and in-memory snapshot |
| Agent and fixed tool registry | Local Ollama client; tool handlers; typed models | Streamlit with response, citations, uncertainty, findings |
| Planning orchestrator | Roster adapter; CU Reviews adapter; catalog repository; mapping; validation | Tool handlers with typed results |
| Roster adapter | httpx; fixed Cornell host; Pydantic models | Course discovery and planning |
| CU Reviews adapter | httpx; fixed CU Reviews hosts; Pydantic models | Course discovery and planning |
| Review sentiment scorer | Retrieved CU Reviews text; local scoring logic/model; typed models | Course discovery and planning |
| Catalog ingestion | httpx; fixed catalog host; parser; Pydantic; catalog index | Curated repository and coverage report |
| Curated repository | Validated public records | Requirement mapping and orchestrator (read-only) |
| Requirement mapping | Curated repository; course records; typed models | Orchestrator and fixed tools |
| Plan validation | Proposed plan; course records; curated requirements | Orchestrator and fixed tools |
| Placement quiz generation (Unit 3 agent) | Unit 1 course-sequence records and citations; local Ollama; bounded quiz/rubric contracts | Unit 4 UI for question display and Unit 2 evaluator through the agent |
| Placement assessment (Unit 2) | Unit 3-generated quiz/key/rubric; student answers; cited course-sequence evidence | Agent service with suggested starting point, rationale, and uncertainty |
| Shared domain models | Pydantic | All application components |

## Communication Pattern

- Direct Python calls with typed request/response models and explicit dependency injection.
- No message broker, separately deployed service tier, or inter-service network APIs.
- Streamlit session state is the only holder of active student profile and plan state; service calls receive snapshots and do not retain them.
- For placement, Unit 3 retrieves relevant sequence evidence, generates and validates the quiz/key/rubric locally, and orchestrates delivery. Streamlit presents questions and holds the quiz packet and answers in active session memory; the agent routes completed answers through the typed Unit 2 evaluator, which returns the suggested starting point and uncertainty. Quiz data is not persisted or sent to external data services.
- External adapters perform read-only HTTPS calls to fixed approved hosts. Ollama calls stay on localhost.

## Data Flow

```mermaid
flowchart TD
    Student[Student] --> UI[Streamlit UI and session memory]
    UI --> Agent[Agent service and fixed tool registry]
    Agent --> Ollama[Local Ollama]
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

Text alternative: Student messages enter Streamlit and are passed with an in-memory snapshot to the agent. For placement, Unit 3 uses local Ollama and cited Unit 1 course-sequence records to generate and validate a bounded quiz, answer key, and rubric. Streamlit renders questions and captures answers in active session memory without showing the key/rubric; Unit 2 scores completed answers deterministically and returns a suggested starting course, rationale, and uncertainty. For other planning, the agent calls the fixed registry and orchestrator, which obtains roster and review data through dedicated adapters, scores review sentiment locally, and reads curated structured catalog requirements. Separate mapping and validation services return typed, cited findings. Catalog ingestion scrapes the undergraduate program index and requirement pages, structures requirement text, validates coverage and legacy remarks, and requests human review before updating the public curated snapshot. The final cited, uncertainty-aware response returns to Streamlit. Student profile, plan, and quiz answers do not enter ingestion or persistent catalog data.

## Trust and Data Boundaries

- Student data: Local session memory only; not persisted, logged, or sent to external sources. Only minimal lookup parameters are sent to public endpoints.
- Public source data: Course, review, and catalog data is validated and carries source URLs and retrieval timing where available.
- Review sentiment: A derived score is based on retrieved review text, includes citations and review count, and is distinct from source-provided ratings.
- Catalog integrity: Structure requirement text into program and requirement records. Compare curated program IDs with the catalog's undergraduate program table. Flag missing/duplicate entries and ambiguous data. Preserve legacy remarks as potentially transitional context for straightforward human review on every re-scrape.
- LLM boundary: The model selects among fixed tools. Pydantic validates arguments; endpoint host/path is fixed by adapters. User and review content is untrusted.
- Response boundary: Every factual course, program requirement, or rating claim includes evidence or is labeled unverified. Known plan violations cannot be described as validated.

## Deployment and Process Boundary

The Streamlit app, Python services, adapters, and repository run locally in one application process. Ollama is a local process reachable only through localhost. Approved Cornell and CU Reviews data is fetched over verified HTTPS. No cloud service, account, persistent student store, or new external service is introduced.
