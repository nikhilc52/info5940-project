# Tech Stack Decisions: Local FastAPI Web UI and Session Integration

## Approved Direction

The user explicitly selected FastAPI on 2026-12-12 and authorized revisions to related documents. The earlier Streamlit UI decision is superseded. The FastAPI code-generation plan remains a review gate before implementation.

| Concern | Decision | Rationale |
|---|---|---|
| Runtime/server | Python 3.12+ with `fastapi==0.167.0` and `uvicorn==0.56.0` | FastAPI serves the local pages and typed HTTP endpoints; Uvicorn runs the app on loopback. These versions were current on the decision date and will be pinned in `pyproject.toml`/`uv.lock` during code generation. |
| Frontend | Project-local HTML/CSS and vanilla JavaScript | Full control over the two screenshot-inspired layouts without introducing a frontend framework or build pipeline. No external assets or Cornell runtime loading. |
| Agent integration | Existing Unit 3 typed in-process facade and hosted Ollama Cloud `gemma4:31b` | Both pages use the same application composition/model. FastAPI is Unit 4's browser boundary; Unit 3 is not exposed as a separate network API. |
| Session state | In-memory FastAPI session store keyed by a fresh opaque per-tab token | Keeps full transcript and hidden quiz key/rubric server-side without persistence; the token exists only in the tab's JavaScript memory; reset and idle expiry clear the session. |
| Demo launch | Two clearly labeled launch modules; both bind `127.0.0.1:8765` | Separate choices and fresh sessions while allowing only one running demo process at a time. |
| Concurrency | One active agent request per FastAPI process | Disable the active submit control and reject concurrent API requests to avoid concurrent hosted-model operations. |
| Diagnostics | Content-free operational status/timing metadata only | Never emit student content, payloads, session tokens, or identifiers to logs. |
| External data/network | No Cornell access from the browser frontend | Existing Unit 1 source adapters remain the only public-data network boundary. |

## Dependency and Run Decision

- Add the pinned FastAPI and Uvicorn dependencies and remove Streamlit when the approved code-generation plan is executed. No npm or frontend package dependency is required.
- Run the selected demo using one of two labeled commands. The launch module binds to `127.0.0.1:8765`; do not expose it to LAN/public interfaces or enable CORS.
- Keep browser/API traffic same-origin. API endpoints validate Host/Origin, use bounded Pydantic request models, and never log request bodies or opaque session tokens. Run one Uvicorn worker because active session state and the request lock are process-local.
- Disable unused directory listing and FastAPI API documentation routes. Apply the approved response security headers to served HTML.
- Keep in-process Unit 3 calls and the hosted Ollama Cloud `gemma4:31b` model boundary. Show the hosted-processing disclosure before the first model-powered interaction.

## Operational Constraints

- Each launch starts a new independent session. Explicit end/reset deletes the session; sessions expire after 30 minutes idle and all state clears on process exit.
- The Class Roster chat replaces the three notice boxes and Browse content while preserving the banner and right-side term/search/filter column. The chat transcript scrolls independently and the composer stays visible.
- The Programs of Study chat uses its supplied screenshot to place the panel in the main content area; navigation and search remain inert.
- Do not log message or result payloads. Operational metadata must not contain student/session identifiers.
- Surface bounded safe errors while preserving available typed partial results.

## Security/Extension Applicability

- **Limited Security Baseline:** Applicable to the local HTTP surface through loopback binding, Host/Origin validation, strict same-origin behavior, typed input bounds, safe dynamic text, response headers, and ephemeral session ownership.
- **Resiliency Baseline:** N/A; disabled by the recorded team decision.
- **Partial PBT:** Apply only to deterministic session/request invariants if test generation is authorized; reuse the existing pinned Hypothesis dependency.
