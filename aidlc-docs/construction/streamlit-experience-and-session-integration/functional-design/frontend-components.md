# Frontend Components: Local FastAPI Web UI and Session Integration

## Component Hierarchy

### Demo Entry Points

- Two separate launch choices: Class Roster demo and Programs of Study demo.
- Each entry point selects a static page and starts a fresh local FastAPI process using the same application/model services.
- Switching is done by launching the other demo; sessions and chat content are not shared.

### Decorative Shell

- Renders a fixed-size local approximation of the selected Cornell page from project-local HTML/CSS/JavaScript assets.
- The Class Roster demo preserves the screenshot's banner and right-term/search/filter column. The chatbot replaces the Enrollment, Checklist Reminder, and Course Details notices and fills the Browse area in the main column.
- The Programs of Study demo uses its supplied reference image and places the same chatbot in the main content area while retaining static registrar header/navigation decoration.
- The new Class Roster screenshot at `references/class-roster-fa26-expanded.png` is zoomed out; use it to guide proportions and content placement rather than treating apparent text size as the target.
- Hosts the Course AIdvisor chat content area.
- Links, search controls, and navigation are nonfunctional decoration; no Cornell page/content request is made.
- Responsive layout is not required for this demo.

### Conversation Panel

- Renders the full transcript from the active server-memory session.
- Provides an accessible HTML chat textbox and submit control. Keep the composer visible while the transcript scrolls independently inside the chat panel.
- Sends only the new message and minimum typed session context to Unit 3 through the same-origin FastAPI endpoint.
- Displays a clear hosted-processing disclosure before the first model-powered interaction: task-relevant academic context is processed by Ollama Cloud `gemma4:31b`.
- Shows animated, task-specific progress during an active request, prevents duplicate submissions, appends each response once, and preserves completed results after failures.

### Placement Quiz Form

- Displays all questions and choices together with stable labels.
- Supports answering questions in any order; validates required responses on submit.
- Does not expose answer key or rubric.
- Allows the student to complete missing answers or abandon the incomplete quiz.

### Result Presentation

- Displays the assistant message and structured results in a readable hierarchy.
- Provides an expandable citations/source-issues section beneath each response.
- Shows deterministic plan checks/status and tool activity in a collapsed work-details section labeled with measured elapsed time.
- Clearly presents uncertainty, partial results, unavailable data, and the Cornell advising handoff.

### Session End/Reset Control

- Clearly labeled control calls the session-end endpoint, which clears profile/context, transcript, plan, quiz packet/key/rubric, and answers from active memory.
- Returns the user to a clean start in the same shell.

## UI State

All student-specific state, including the hidden quiz key/rubric, remains in FastAPI process memory keyed by a 256-bit opaque random per-tab session token. JavaScript generates a base64url token with `crypto.getRandomValues`, registers the session through `POST /api/session/start`, and holds the token only in that page instance's memory. It does not persist the token or student content in cookies, localStorage, sessionStorage, or URLs. Do not write student state to files, databases, telemetry, or logs. Clear it on explicit reset/end, attempt cleanup on `pagehide`, and expire idle sessions after 30 minutes. A page reload begins a clean session. Content-free status/timing may be recorded without payloads or identifiers.

## Integration and Validation

- FastAPI validates a bounded request, resolves the opaque session token supplied in a dedicated request header, and calls Unit 3's `AgentApplication.respond(snapshot, message)` directly in-process. Unit 3 composes hosted Ollama Cloud `gemma4:31b` and the fixed typed tool registry; Unit 4 does not construct source or planning tools.
- Use existing typed shared/agent contracts for messages, quiz packets, answers, citations, result statuses, and issues; do not duplicate planning/source logic in UI code.
- Preserve partial structured results and bounded failure information returned by Unit 3.
- Keep secret/internal exception details out of rendered messages.

## Accessibility and Feedback

- Use semantic HTML controls, explicit labels/instructions, keyboard-operable interaction, and readable hierarchy.
- Provide visible waiting, submitted, validation, and error feedback.
- Keep citations available without forcing them inline in the main conversational text.
