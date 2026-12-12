# Unit 4 NFR Design Questions

> **Revision (2026-12-12):** The Streamlit-only answers below are historical. The revised design uses a loopback FastAPI server, local HTML/CSS/vanilla JavaScript, typed same-origin requests, and an in-memory session store. The proposed response headers, Host/Origin checks, and session cleanup are documented in the revised Unit 4 NFR design; no new user input is currently pending.

Please answer each question by entering the option letter after `[Answer]:`. Choose X and describe a different preference if needed.

## Question 1 — Static Markup Trust Boundary
The approved shell uses local HTML/CSS while chat and forms stay in native Streamlit widgets. How should HTML/CSS be supplied?

A) Keep templates and styles as fixed, reviewed local assets/constants; never interpolate user, model, course, or source text into HTML. Render untrusted text only through native Streamlit text widgets.

B) Permit escaped dynamic data in the decorative HTML shell when needed to show page labels, while still rendering user/model/source text through native widgets.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. We can keep the HTML separate, it's purely decorative.

## Question 2 — Duplicate Submission Guard
How should Unit 4 ensure one agent request at a time per session?

A) Set a session-level in-flight flag before calling Unit 3, disable the chat submit control while pending, and clear the flag in a `finally`-style cleanup on success or failure.

B) Rely only on the disabled/busy UI control without a separate session-level in-flight guard.

X) Other (please describe after [Answer]: tag below)

[Answer]: B. Relying on the native busy UI control is fine, no need to complicate this.

## Question 3 — Operational Metadata Fields
Which content-free fields may diagnostics record?

A) Event category, success/failure status, and elapsed duration only; no session identifier, message/result data, exception text, or course/student identifiers.

B) The same fields plus a random per-process correlation token that cannot identify a student or connect sessions.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Those fields are all non-identifying, so they are valid.

## Question 4 — Shared Launch Composition
How should the two launch entry points share UI and model composition?

A) Each entry point sets a fixed shell identifier and delegates to the same shared `run_app(shell_id)` composition; keep session state isolated per running Streamlit app process.

B) Keep separate UI modules for each shell but import and call the same shared agent/session functions.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Each point should have their own shell. There's no need to share state between them.
