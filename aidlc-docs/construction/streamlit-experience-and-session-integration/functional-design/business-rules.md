# Business Rules: Local FastAPI Web UI and Session Integration

## Demo Shells

1. Provide two separate demo launch choices: Class Roster and Programs of Study.
2. Each launch opens the selected fixed-size local decorative shell and starts a fresh anonymous conversation session.
3. Both shells use the same chat textbox, Unit 3 typed interface, hosted model, and application services. Their differences are presentation only.
4. Page chrome, search affordances, and navigation shown for realism are inert. No links or live Cornell pages/data are loaded by the decorative shell. Responsive layout is outside this demo scope.
5. In the Class Roster shell, preserve the banner and right-side term/search/filter panel. Place the chat over the main content column, replacing the Enrollment, Checklist Reminder, and Course Details notices and filling the Browse area. The transcript scrolls independently; keep the composer visible at the bottom of the chat panel.

## Student Interaction and State

1. Permit conversational intake. Students may provide task-relevant context upfront, and Unit 3 may ask follow-up questions when needed. Do not require a profile form or request names, NetIDs, Cornell credentials, or passwords.
2. Keep the transcript, profile, plan, and quiz state in FastAPI process memory. Create a 256-bit opaque random base64url session token with `crypto.getRandomValues` per page instance, register it through `POST /api/session/start`, hold it only in that tab's JavaScript memory, and send it in the `X-Aidvisor-Session` request header; do not use cookies or browser persistence. Never log the token. Submit only the new user message plus the minimal context snapshot Unit 3 needs; do not duplicate prior turns as new messages.
3. Keep profile, conversation, plans, placement quiz/key/rubric, and answers in active in-memory session state only. Do not write student content to files, databases, browser storage, telemetry, or logs. Content-free status/timing operational logs are permitted; they must not contain message text, prompts, result payloads, quiz content/answers, identifiers, or secrets.
4. On explicit end/reset, delete all student/session state and show a clean start in the same selected shell. An unfinished quiz remains unresolved and is discarded; a new attempt can be initiated through the agent.
5. A browser `pagehide` event attempts to end the session; 30-minute idle expiry is the cleanup fallback. Process exit clears all remaining sessions. Do not restore state from persistent storage or browser local/session storage; a reload creates a clean page session.

## Quiz Interaction

1. Render all Unit 3-generated questions together in one form. Allow the student to answer in any order before submitting.
2. Never display the answer key or item-level rubric. Keep them only in active session state and pass them only through the typed Unit 3/Unit 2 evaluation path. After submission, show the weighted score, the minimum score for the target-course readiness recommendation, and all rubric score bands/rationales. Explain that this is an informational readiness criterion, not official placement or prerequisite clearance.
3. Validate required answers at submission according to the typed contract. If answers are incomplete, identify missing responses and preserve the in-session quiz so the student can finish or explicitly abandon it.
4. On reset/end, discard quiz data. Do not score incomplete/declined quizzes as completed assessments.

## Results, Citations, and Handoffs

1. Render the conversational response first. Place citations, source issues, and detailed supporting provenance in an expandable section beneath the answer to reduce visual clutter. Render each citation as a descriptive clickable link from the typed citation URL; do not rely on model-authored bracketed source labels or inline URLs.
2. Preserve citations, uncertainty, missing-data notes, and partial-result issues supplied by typed results. Never introduce unsourced course/requirement/rating facts in the UI.
3. Render deterministic plan validation and advisory Plan Evidence Review results in separate labeled sections. Show unavailable or inconclusive review status explicitly. Advisory findings never change deterministic status.
4. Display a clear, visible Cornell academic advising handoff when returned, with the boundary explanation and link together.
5. For failures/timeouts, preserve and show completed typed results; communicate bounded error/uncertainty and allow the user to continue or retry in a later turn without forcing session reset.

## Usability and Security

1. Use semantic HTML controls with clear labels, keyboard operation, readable hierarchy, and visible waiting/submission/error feedback.
2. Do not expose secrets, personal identifiers, stack traces, internal paths, or model prompts in user-visible errors.
3. Bind FastAPI/Uvicorn to `127.0.0.1` only. Validate requests with typed Pydantic models and bounded message/history sizes; validate Host/Origin for state-changing requests; keep CORS disabled. Insert dynamic student/model/source content as text, never as HTML. All model calls remain through the existing local Unit 3 agent.

## Extension Compliance

| Rule | Status | Rationale |
|---|---|---|
| SECURITY-01 | N/A | Unit 4 introduces no student-data persistence store. |
| SECURITY-02 | N/A | The local app serves only loopback traffic and is not an externally exposed intermediary. |
| SECURITY-03 | Compliant with privacy-specific logging boundary | Exclude student content; if operational events are logged, include only non-sensitive status/timing metadata. No centralized deployment logging service is introduced by this prototype. |
| SECURITY-04 | Applicable | FastAPI sets restrictive CSP, HSTS, nosniff, frame, and referrer-policy headers on HTML responses. |
| SECURITY-05 | Compliant | FastAPI validates bounded typed request bodies; dynamic content is rendered as text and decorative controls do not invoke arbitrary destinations. |
| SECURITY-06 | N/A | No IAM policy or cloud role is introduced. |
| SECURITY-07 | Compliant | The decorative shell makes no network requests; the existing model/source boundaries remain unchanged. |
| SECURITY-08 | Compliant | Each in-memory session is accessed only through its opaque random per-tab session token; tokens are not persisted or logged, and CORS is disabled. |
| SECURITY-09 | Compliant | Disable directory listing and API documentation endpoints in the demo; user-facing failures omit internal details. |
| SECURITY-10 | Compliant | FastAPI and Uvicorn are exactly pinned in project dependencies and lockfile during code generation. |
| SECURITY-11 | Compliant | Presentation state cannot alter tool allowlists or source endpoints. |
| SECURITY-12 | N/A | No user accounts or credentials are introduced; the opaque per-tab session token identifies only transient local state and is not an authentication credential. |
| SECURITY-13 | Compliant | Typed responses and citations are rendered from supplied results without mutation. |
| SECURITY-14 | N/A | No deployed monitoring/alerting infrastructure is added. |
| SECURITY-15 | Compliant | Errors preserve known results and fail without implying success. |
| Resiliency Baseline | N/A | Disabled. |
| PBT-02 | N/A | No encode/decode or inverse operation is introduced. |
| PBT-03 | Applicable later | Session-clearing and result-separation invariants are candidates for selective property tests; ordinary UI examples may be preferable for presentation behavior. |
| PBT-07 | Applicable later | Any selected generated tests should use valid domain session/result structures. |
| PBT-08 | Applicable later | Use deterministic Hypothesis settings if a property test is selected. |
| PBT-09 | Compliant | Reuse the pinned existing Hypothesis dependency if selected. |
