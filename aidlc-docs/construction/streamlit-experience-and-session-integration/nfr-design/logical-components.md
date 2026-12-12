# Logical Components: Local FastAPI Web UI and Session Integration

> **FastAPI revision (2026-12-12):** Based on the explicitly approved NFR Requirements; this NFR Design was explicitly approved on 2026-12-12.

## Component View

| Component | Responsibility | Boundary |
|---|---|---|
| Class Roster launcher | Starts the shared FastAPI composition with the roster shell. | Own process, fresh session; loopback only. |
| Programs launcher | Starts the shared FastAPI composition with the programs shell. | Own process, fresh session; loopback only. |
| Static browser frontend | Renders the selected screenshot-inspired shell, transcript, quiz, and typed results; submits same-origin requests. | Local HTML/CSS/vanilla JavaScript; no persisted browser storage. Holds only the current page's opaque session token in JavaScript memory. |
| FastAPI route layer | Serves pages and validates chat, quiz, assessment, and reset requests. | Pydantic-validated same-origin HTTP; no direct source access. |
| In-memory session store | Holds transcript, profile/context, plans, quiz packet/key/rubric, and answers. | Opaque per-tab token sent in a request header; no cookie, disk, or logging; explicit delete and 30-minute idle expiry. |
| Unit 3 agent boundary | Receives one new message plus minimum typed context and returns typed assistant results. | Direct Python call inside the same process; hosted model/source policy remains with Unit 3/adapters. |
| Result renderer | Displays answer, plan/placement outcomes, citations/issues, uncertainty, and handoffs. | Safe text rendering; does not mutate typed findings or invent evidence. |
| Operational diagnostics | Emits optional status and duration metadata. | No identifiers, payloads, cookies, exception text, or student data. |

## Request Sequence

1. One of two launch commands builds the shared FastAPI app with a fixed shell ID and starts one Uvicorn worker on `127.0.0.1:8765`.
2. The browser loads local static assets, creates a fresh 256-bit base64url token with `crypto.getRandomValues` for this page instance, and registers it through `POST /api/session/start`. It holds the token only in JavaScript memory; a reload starts a clean session.
3. A chat request is bounded and validated, checked for same-origin Host/Origin, and admitted only if no other agent call is active in the process.
4. The handler obtains the session snapshot and invokes Unit 3 once for the new message; hidden quiz key/rubric remain server-side.
5. Typed results return to the browser, which renders safe text, citations, source limitations, and separate deterministic/advisory sections.
6. Reset deletes the session; idle cleanup deletes sessions after 30 minutes; process exit clears all state.

## Security and Operational Boundaries

- Local HTML, CSS, and JavaScript are served from the repository. FastAPI is bound to loopback only; no CORS or LAN/public access is enabled.
- API request bodies use bounded Pydantic models. Host/Origin checks protect state-changing routes; dynamic text is never interpreted as markup.
- Unit 3 owns response generation and partial outcomes; the UI layer only calls its typed facade and renders the results.
- Default framework access logs may contain route/status/timing only; application-created logs never contain message/result bodies, session tokens, or identifiers.
- FastAPI security headers are applied to HTML responses; API docs, OpenAPI routes, and directory listing are disabled for the demo.

## Request Admission and Safe Failure Boundary

Before state mutation, reject requests with a foreign Host/Origin, an oversized body, invalid typed fields, or an absent/unknown/expired session token. Admit at most one agent call per process; overlapping calls receive a bounded conflict response. A top-level exception handler returns a generic response without stack traces, paths, exception text, or payload details. A `finally` path releases the process lock. Logs, if enabled, contain only event category, status, and elapsed duration.

The 30-minute idle TTL is enforced when sessions are accessed; session operations opportunistically remove expired entries. Reset deletes the active entry immediately, and process exit discards all remaining state. No background scheduler or cross-process session service is required for the one-worker local demo.

## Approved Security Header Values

HTML responses use a self-only CSP (`default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'`) without `unsafe-inline` or `unsafe-eval`, HSTS (`max-age=31536000; includeSubDomains`), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: strict-origin-when-cross-origin`. Loopback binding and Host/Origin validation remain the local exposure boundary.
