# NFR Design Patterns: Local FastAPI Web UI and Session Integration

> **FastAPI revision (2026-12-12):** Based on the explicitly approved NFR Requirements; this NFR Design was explicitly approved on 2026-12-12.

## Local Server and Page Assets

- Each clearly named launcher creates the shared FastAPI app with one fixed shell selection and runs one Uvicorn worker at `127.0.0.1:8765`. Only one demo process runs at a time.
- Serve the Class Roster and Programs of Study HTML pages, shared CSS, and shared JavaScript from project-local static assets. No external assets, page fetches, or frontend framework/build system are used.
- Use the expanded Class Roster screenshot to reproduce proportions at its zoomed-out scale. Retain its banner and right term/search/filter column; the chat panel replaces the notice boxes and occupies the Browse area. Keep its transcript independently scrollable with the composer visible.
- Use semantic HTML and safe DOM text insertion. Never interpolate student, model, course, or source text into HTML markup.

## HTTP and Agent Flow

- Same-origin `POST /api/chat`, placement, and session-end routes use bounded Pydantic request/response contracts. No CORS policy is enabled; the Host and Origin are checked before state-changing actions.
- `POST /api/session/start` registers a fresh 256-bit base64url token generated with `crypto.getRandomValues`. Route handlers validate the token in the `X-Aidvisor-Session` request header and retrieve in-memory state. The token is held only in that page instance's JavaScript memory, never in a cookie, URL, or browser persistence. The session store retains transcript, profile/context, plan, quiz packet/key/rubric, and answers only for the active local session.
- The chat endpoint calls `AgentApplication.respond(snapshot, message)` once per new message and receives status callbacks from fixed-tool activity. A token-scoped, no-store progress route returns the latest short label from the active in-memory session; the browser polls it only while the chat request is pending. Unit 3 remains an in-process typed boundary and continues to own the hosted model and fixed tools.
- A process-wide async lock permits one active agent call. The frontend disables submit while pending; the server rejects overlapping requests. Busy state clears on all success and failure paths.
- End/reset deletes server-side state immediately. A `pagehide` handler attempts a same-origin session-end request; an idle cleanup expires sessions after 30 minutes and process exit clears all remaining state. No content or session token is persisted to disk, browser storage, logs, or telemetry.

## Response Hardening and Diagnostics

- Set `Content-Security-Policy` (`default-src 'self'` with scripts/styles/connect restricted to self), `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: strict-origin-when-cross-origin` on HTML responses.
- Disable FastAPI docs/OpenAPI routes and static directory listing. Bind only to loopback; do not enable LAN access or external CORS.
- Enforce an 8,000-character message limit, at most 12 recent turns, typed quiz/answer limits, and a 256 KiB request-body cap. Render dynamic text using `textContent` and allow only validated source URLs in citation links. Require the bounded opaque token in a same-origin `X-Aidvisor-Session` header for session routes; use no cookie authentication.
- Return bounded generic errors without stack traces or internal paths. Preserve typed partial results and metadata-only status/duration logging; never log payloads, session tokens, or identifiers.

## Performance and Accessibility

- Add no separate UI response target; preserve Unit 3's approved response budgets.
- Use stable element IDs, explicit labels, keyboard access, visible busy/validation/error feedback, and a transcript region with accessible scrolling. The waiting label may name a validated roster term or course code when the matching fixed tool starts; it uses a subtle opacity animation and respects reduced-motion settings. It contains no raw tool arguments, model reasoning, or session identifiers.
- Keep source links in their own disclosure below the response. Put fixed-tool and deterministic plan metadata in a separate collapsed native `details` control with a measured `Worked for Xm XXs` summary. Store the duration in the safe assistant result so it survives transcript redraw; leave specific uncertainty visible outside the disclosure.

## Extension Compliance

| Rule | Status | Rationale |
|---|---|---|
| Security Baseline (limited) | Compliant by design | Loopback-only service, same-origin typed API, request bounds, safe text rendering, restrictive headers, ephemeral session memory, and content-free logs. |
| Resiliency Baseline | N/A | Disabled by the recorded team decision. |
| Partial PBT PBT-02 | N/A | No inverse/round-trip operation is introduced. |
| Partial PBT PBT-03 | Applicable later | Session clearing, expiry, one-active-request, and deterministic-result preservation are candidates for selective properties if authorized. |
| Partial PBT PBT-07 | Applicable later | Selected properties use valid session/result generators. |
| Partial PBT PBT-08 | Applicable later | Selected properties use deterministic Hypothesis settings. |
| Partial PBT PBT-09 | Compliant | Reuse the existing pinned Hypothesis dependency if selected. |

## FastAPI Request Guard and Lifecycle

- Apply the approved 256 KiB body cap before JSON/Pydantic parsing. Validate message, history, quiz, and answer limits before session mutation or Unit 3 dispatch.
- Enforce the 30-minute idle TTL on session access and opportunistically remove expired entries during session operations. Reset deletes immediately; process exit clears the rest. The one-worker app needs no distributed store or background scheduler.
- Session-start and static pages are anonymous local operations. Every session-scoped endpoint validates the high-entropy per-tab token from `X-Aidvisor-Session`; reject absent, unknown, or expired sessions. The token is a short-lived capability for that local session, not an account identity or reusable login credential.
- A process-wide async lock permits one active Unit 3 call. Disable the browser submit control while pending, reject concurrent requests at the server, and release the lock in `finally` cleanup.

## Response Headers and Exception Handling

- Emit `Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'` without `unsafe-inline` or `unsafe-eval`; `Strict-Transport-Security: max-age=31536000; includeSubDomains`; `X-Content-Type-Options: nosniff`; `X-Frame-Options: DENY`; and `Referrer-Policy: strict-origin-when-cross-origin` on HTML responses. Loopback binding and Host/Origin checks remain the local exposure boundary.
- Install a FastAPI top-level exception handler that returns a bounded generic 500 response. Always release the request lock and request-scoped resources in cleanup paths. Operational events may contain only event category, status, and elapsed duration; do not log exception text, content, or identifiers.
- Misuse cases include foreign Host/Origin, absent or stolen session capability, expired sessions, oversized/malformed bodies, XSS-like model/source text, and duplicate submissions. Apply origin checks, per-request capability validation, TTL expiry, body bounds, text-only rendering/validated citation links, request admission, and safe generic failures. Public API rate limiting is N/A because the app is loopback-only.

## Security Baseline Rule Review

| Rule | Status | Design rationale |
|---|---|---|
| SECURITY-01 | N/A | Unit 4 adds no persistent student-data store; the hosted model connection remains HTTPS under Unit 3. |
| SECURITY-02 | N/A | No external network intermediary such as a gateway, load balancer, or CDN is introduced. |
| SECURITY-03 | N/A | This local, non-deployed prototype has no centralized logging service; permitted diagnostics remain content-free and exclude identifiers. |
| SECURITY-04 | Compliant | HTML responses set the required CSP, one-year HSTS, nosniff, frame, and referrer headers; CSP excludes unsafe inline/eval directives. |
| SECURITY-05 | Compliant | Pydantic validation, explicit field bounds, and a pre-parse 256 KiB body cap apply to every API request; DOM text is not interpreted as HTML. |
| SECURITY-06 | N/A | No IAM policies, cloud roles, or privileged cloud resources are introduced. |
| SECURITY-07 | Compliant | Uvicorn binds only to `127.0.0.1`; the frontend makes no arbitrary external requests and CORS stays disabled. |
| SECURITY-08 | Compliant | Session routes validate the per-tab capability on every access; Host/Origin checks protect state changes and static/session-start routes are explicitly anonymous. |
| SECURITY-09 | Compliant | Disable docs/OpenAPI and directory listing; use pinned supported dependencies and bounded generic errors without internals. |
| SECURITY-10 | Compliant by design | Pin FastAPI/Uvicorn and commit `uv.lock`; Build and Test instructions must include a dependency vulnerability scan. SBOM and CI/CD integrity are N/A for this local prototype. |
| SECURITY-11 | Compliant | Fixed routes, one-request admission, body bounds, typed validation, and a documented misuse-case review provide defense in depth; public API rate limiting is N/A because the listener is loopback-only. |
| SECURITY-12 | N/A | There are no accounts or login credentials. The opaque token only grants access to its ephemeral local session and is never persisted. |
| SECURITY-13 | Compliant | Untrusted JSON is validated with Pydantic; dynamic content uses text insertion; no external scripts or persistent critical-data changes are added. |
| SECURITY-14 | N/A | No deployed monitoring, alerting, or persistent audit-log infrastructure exists in the prototype. |
| SECURITY-15 | Compliant | A top-level safe exception handler, bounded responses, cleanup paths, and partial-result preservation prevent unhandled errors from implying success. |

## Partial Property-Based Testing Review

| Rule | Status | Design rationale |
|---|---|---|
| PBT-02 | N/A | No inverse or round-trip transformation is introduced. |
| PBT-03 | Applicable in implementation | Session reset/expiry, one-active-request admission, and hidden-result separation are candidate state/contract invariants for later testing where authorized. |
| PBT-07 | Applicable if selected | Any selected property tests should use structured session/result generators and boundary values. |
| PBT-08 | Applicable if selected | Selected Hypothesis tests should retain shrinking and deterministic seed reproduction. |
| PBT-09 | Compliant | Reuse the existing pinned Hypothesis dependency if property tests are selected. |
