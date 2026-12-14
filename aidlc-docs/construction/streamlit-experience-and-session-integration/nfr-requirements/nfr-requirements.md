# NFR Requirements: Local FastAPI Web UI and Session Integration

## Scope and Basis

These requirements revise Unit 4's previously approved Streamlit implementation following the user's explicit selection of FastAPI and the expanded Class Roster screenshot. Product behavior, the Unit 3 typed facade, and the hosted Ollama Cloud `gemma4:31b` model remain unchanged. The user explicitly approved this revision on 2026-12-12.

## Performance and Interaction

- No separate UI-rendering latency target is imposed. Preserve the existing Unit 3 budgets: quick lookup and quiz generation under 30 seconds and full plan under 180 seconds.
- Permit at most one active agent request per FastAPI process. Disable the active submit control while pending; reject any duplicate or concurrent request safely. Show a visible busy state.
- Submit each new message once with the minimum required typed session context. Keep the full visible transcript in the active in-memory session; pass only the bounded context required by Unit 3.
- Keep the chat composer visible while the transcript scrolls independently. The Class Roster chat replaces the three notice boxes and fills the Browse area in the main content column; the term/search/filter sidebar remains visible and inert.

## Demo Launches and Presentation

- Provide two clearly named local commands: Class Roster Fall 2026 Browse and Programs of Study.
- Each command starts one FastAPI/Uvicorn process bound to `127.0.0.1` and opens the selected fixed-size page. Both commands use the same port, so run one demo at a time. Each launch starts a new independent session.
- FastAPI serves project-local HTML/CSS/JavaScript and same-origin typed endpoints. Use vanilla JavaScript only; no React/Vue, external assets, runtime Cornell page/content loading, or frontend build pipeline.
- Page links, search/filter controls, and navigation remain decorative and inert. No responsive-layout target is imposed. The wider Class Roster screenshot is zoomed out and guides proportions/content placement rather than apparent font size.
- Use semantic HTML controls for chat, quiz, reset, and result affordances.

## API, Session, and Security

- Bind the web server to loopback only; enforce an allowlisted Host/Origin for state-changing endpoints and leave CORS disabled. Do not expose the app to LAN/public interfaces.
- Validate JSON request bodies with Pydantic. Limit a new message to 8,000 characters, conversation history to the minimum bounded set, quiz/answer arrays to their typed limits, and total request body to 256 KiB.
- Give each page instance a fresh 256-bit opaque random session token using `crypto.getRandomValues`; encode the bytes as base64url. Open the in-memory session through a same-origin `POST /api/session/start`, then send the token in the `X-Aidvisor-Session` request header. Keep it only in that tab's JavaScript memory; do not use cookies, localStorage, sessionStorage, URLs, or other browser persistence. Store profile, transcript, plan, quiz packet/key/rubric, and answers only in FastAPI process memory. Never log the token or any session identifier.
- Explicit end/reset deletes the active session immediately; idle sessions expire after 30 minutes; process exit clears remaining state. Quiz keys and rubrics remain server-side and are never returned to the browser.
- Set restrictive `Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options`, `X-Frame-Options`, and `Referrer-Policy` headers on HTML responses. Disable directory listing and unused FastAPI API-documentation routes. Dynamic user/model/source text must be inserted as text, not interpreted as HTML.
- Never log student messages, prompts, history, profile, plans, model output, quiz content, identifiers, or secrets. Content-free operational status/timing metadata may be logged. User-facing failures remain bounded and omit internal details.

## Usability and Typed Result Presentation

- Preserve the project acceptance target: at least four of five teammates or test students complete a full advising session without help.
- Use clear labels, keyboard-operable controls, readable hierarchy, and visible waiting, submitted, validation, and error feedback. During chat requests, show concise task-specific progress based on approved fixed-tool activity, with only validated term/course identifiers and no hidden reasoning or raw tool arguments.
- Show a clear hosted-processing disclosure before the first model-powered interaction, identifying Ollama Cloud `gemma4:31b` and stating that only task-relevant academic context is sent for inference.
- Display all quiz questions in one form and allow answers in any order. Never expose the answer key/rubric.
- Place citations in a compact expandable section below the main response. Put tool and plan metadata in a separate collapsed work-details disclosure labeled with measured elapsed work time; keep specific uncertainty visible outside it. Show deterministic validation inside the work details and preserve typed partial results.
- Keep Unit 3 integration in-process through its typed `AgentApplication` facade. Unit 4's HTTP routes do not construct source/planning tools or make Cornell requests.

## Maintainability and Dependencies

- Use Python 3.12+, pinned FastAPI/Uvicorn, existing Pydantic/httpx/uv, and hosted Ollama Cloud `gemma4:31b`. Pin direct dependencies and commit the resolved lockfile during code generation.
- Keep two thin launch entry points, shared route/session code, shared CSS/JavaScript, and separate shell HTML files.
- Run Uvicorn with one worker so the in-process session store and process-wide request lock have a single owner. `tests/unit4/test_web_boundary.py` checks selected HTTP/session boundaries using ASGI transport; `tests/browser/` drives real Chromium through both page shells with a fake in-process agent. Targeted manual smoke checks remain for live hosted-model behavior.

## Extension Compliance

| Rule | Status | Rationale |
|---|---|---|
| Security Baseline (limited) | Compliant by design | Loopback-only server, same-origin API, Host/Origin checks, typed bounded requests, restrictive headers, opaque in-memory sessions, no student-content logging/persistence, and safe errors. |
| Resiliency Baseline | N/A | Disabled by team decision. |
| Partial PBT PBT-02 | N/A | No inverse/round-trip transformation is introduced. |
| Partial PBT PBT-03 | Applicable in implementation | Session expiry/clear, one-request, and result-separation invariants may receive selective property tests if requested. |
| Partial PBT PBT-07 | Applicable in implementation | Any selected generated tests use valid session/result contracts. |
| Partial PBT PBT-08 | Applicable in implementation | Selected Hypothesis tests use deterministic settings and shrinking. |
| Partial PBT PBT-09 | Compliant | Reuse the pinned existing Hypothesis dependency if selected. |
