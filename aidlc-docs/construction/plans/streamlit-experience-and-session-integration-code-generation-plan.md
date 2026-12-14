# Revised Code Generation Plan: Local FastAPI Web UI and Session Integration

> **Revision (2026-12-12):** This plan supersedes the approved Streamlit implementation plan after the user selected FastAPI. Unit 4 FastAPI NFR Requirements and NFR Design were explicitly approved on 2026-12-12. This detailed Code Generation Plan is now presented for its own approval.

> **Later UI follow-up (2026-12-14):** The original no-progress-label decision below records the approved generation plan at that time. The team subsequently requested one task-specific waiting label driven by safe fixed-tool progress events. There is still no separate activity area or raw tool-argument display.

> **Later result-display follow-up (2026-12-14):** The team subsequently requested tool and plan details in a collapsed disclosure with measured work time. This changes the current display while preserving the historical generation steps below.

## Plan Status

Approved by the user on 2026-12-12. This plan covers replacing the superseded Streamlit UI with the approved local FastAPI design. Code generation is authorized under this plan.

## Unit Context

- **Unit:** Unit 4 — Local FastAPI Web UI and Session Integration (documentation directory retains its original historical name).
- **Stories:** J1-S1 through J1-S6, J2-S1 through J2-S6, J3-S1 through J3-S4. Student-visible chat, quiz, privacy, citation, planning, and advising-handoff outcomes remain unchanged.
- **Dependencies:** Unit 1 shared Pydantic records and source citations; Unit 2 results through Unit 3; Unit 3 `AgentApplication` typed facade, hosted Ollama Cloud `gemma4:31b`, quiz/assessment methods, and fixed tools.
- **Architecture:** One local FastAPI/Uvicorn process with exactly one worker on `127.0.0.1:8765`; browser assets are same-origin. Unit 4 routes call Unit 3 directly in-process. Two clearly named launch commands use the same port; only one demo runs at a time.
- **Session:** FastAPI process-memory store keyed by a fresh 256-bit opaque random base64url token per page instance, generated with `crypto.getRandomValues` and registered through `POST /api/session/start`. The token is held only in that tab's JavaScript memory and sent in `X-Aidvisor-Session`; no cookies or browser persistence. No student content in browser storage, files, databases, or logs. Reset/pagehide clears state; 30-minute idle expiry and process exit are cleanup fallbacks.
- **Approved UI direction:** Local HTML/CSS/vanilla JavaScript; no React/Vue, npm build, remote assets, responsive requirement, live Cornell page loads, or clickable decorative navigation.
- **Class Roster composition:** Keep the banner and right-side term/search/filter sidebar. Replace the Enrollment, Checklist Reminder, and Course Details boxes and fill the Browse area with the chatbot. Keep the transcript independently scrollable and the composer visible.
- **Programs of Study composition:** Use the saved Programs screenshot; preserve registrar header/sidebar decoration and use the primary content region for the shared chatbot.

## Exact Locations

- **Application code:** `src/aidvisor/ui/web/` (FastAPI app, session store, routes, HTML, CSS, and JavaScript); thin launch modules under `src/aidvisor/ui/`.
- **Visual references:** `aidlc-docs/construction/streamlit-experience-and-session-integration/references/class-roster-fa26-expanded.png`, the earlier `class-roster-fa26.png`, and `programs-of-study.png`.
- **Runtime configuration:** `pyproject.toml` and `uv.lock`; add direct pins for FastAPI 0.167.0 and Uvicorn 0.56.0, then remove the replaced Streamlit dependency.
- **Existing files to replace/retire:** Modify the two launch modules; replace `src/aidvisor/ui/app.py` and `shells.py` behavior with the FastAPI implementation, then remove the superseded Streamlit modules once no imports remain.
- **Testing constraint:** No test files are added or tests run in this pass under the active instruction. The later Build and Test stage remains separately planned.
- **Summary:** `aidlc-docs/construction/streamlit-experience-and-session-integration/code/code-generation-summary.md`.

## Story Traceability

| Stories | Unit 4 generation contribution |
|---|---|
| J1-S1, J1-S6 | Chat/session flow, minimal context, per-tab memory, reset/expiry, privacy disclosure, and no student-content persistence/logging. |
| J1-S2 | Safe quiz question delivery, server-only key/rubric, all-at-once answer form, assessment submission, and score/criteria rendering. |
| J1-S3, J3-S1, J3-S2 | Course exploration, citation/source presentation, review and sentiment result separation, and interest-aware conversation rendering. |
| J1-S4, J1-S5, J2-S1–J2-S6 | Typed plan and requirement result presentation, plan state across turns, refinement, uncertainty, and deterministic validation. |
| J3-S3, J3-S4 | Visible advising handoff, bounded supportive result presentation, and safe partial/error outcomes. |

## Approved Contracts and Boundaries

- Serve `POST /api/session/start`, chat, quiz generation, assessment, and session-end routes from the same-origin FastAPI app. Chat, quiz, assessment, and end routes require `X-Aidvisor-Session`; state-changing routes enforce the approved Host/Origin allowlist with CORS disabled.
- A browser page generates a fresh 256-bit base64url token with `crypto.getRandomValues`, registers it at session start, and holds it only in JavaScript memory. The process-local store owns transcript, minimal academic context, plan workflow, quiz packet/key/rubric, and answers; reset, 30-minute idle expiry, `pagehide`, and process exit clear state as specified.
- The chat route appends exactly one new user turn, constructs the minimum `ConversationSnapshot`, and invokes `AgentApplication.respond` once. The visible transcript remains complete in session state; only bounded task context is passed to Unit 3.
- Do not expose hidden reasoning or tool activity in the student UI. The current user preference is to omit the activity area and progress labels; the regular request-in-progress status remains.
- Keep `PlacementQuiz` keys and rubrics server-side. Serialize only a quiz view containing safe question/choice fields to the browser; the assessment route retrieves answers and the hidden packet from the session and calls Unit 3's deterministic assessment interface.
- The HTTP boundary uses bounded Pydantic request/response contracts, an enforced 256 KiB body cap before JSON parsing, one process-wide active-agent lock, and generic top-level errors. Cleanup always releases the lock. Logs, if any, contain only event category, status, and elapsed duration.
- HTML uses a self-only CSP without inline/eval, required HSTS/nosniff/frame/referrer headers, safe text insertion, validated citation URLs, no docs/OpenAPI routes, and no static directory listing. Bind Uvicorn to `127.0.0.1` with one worker.
- Unit 4 calls Unit 3 in-process and does not access Cornell sources, construct tools, alter planning policy, or expose separate service boundaries.

## Generation Steps

- [x] **Step 1 — Reconfirm existing interfaces and assets.** Checked Unit 3 `ConversationSnapshot`, `AgentApplication`, typed result/quiz contracts, existing superseded Streamlit UI, both screenshots, launch/dependency files, and approved design. Modify existing modules in place where appropriate; do not create parallel copies of old UI modules.
- [x] **Step 2 — Add bounded HTTP contracts and session store.** Created FastAPI request/response schemas and an in-memory per-tab session model under `src/aidvisor/ui/web/`. Added bounded transcript/message/context contracts, 30-minute idle expiry, explicit reset, pagehide cleanup, process-exit cleanup, and server-only quiz key/rubric/answers.
- [x] **Step 3 — Build FastAPI app and request guard.** Added the shell-parameterized app factory, static/template serving, disabled docs/OpenAPI/listing, 256 KiB pre-parse body cap, Host/Origin checks, per-session token validation, a process-wide async admission lock, lazy expiry, and bounded generic top-level exception handling.
- [x] **Step 4 — Implement session and chat routes.** Added session start/end and chat endpoints. The route appends one user message, retains transcript in active memory, constructs the bounded Unit 3 snapshot, calls `AgentApplication.respond` once, retains plan state/quiz packets and partial results, and returns typed safe response data.
- [x] **Step 5 — Implement quiz and assessment routes.** Added panel sequence/term quiz generation and conversational quiz packet handling. The full quiz/key/rubric/sequence/answers stay server-side; the browser receives only questions/choices and safe readiness criteria/score bands. Complete answers are validated and assessed through Unit 3's deterministic interface. Later chat responses omit a quiz after answers have been submitted; a newly generated quiz is returned normally.
- [x] **Step 6 — Build the Class Roster shell.** Added the Fall 2026 page with the masthead and right-side filters, assistant in the main Browse area, independently scrolling transcript, and visible composer. Decorative roster controls remain inert.
- [x] **Step 7 — Build the Programs of Study shell.** Added the registrar header and left navigation decoration, with the shared chat experience in the primary content area. Decorative navigation remains inert.
- [x] **Step 8 — Implement shared browser behavior and presentation.** Added Web Crypto 32-byte per-tab token generation, same-origin API calls, animated task-specific progress and duplicate-submit disablement, transcript/result/citation rendering, chat and panel quiz flows, source issues, deterministic plan results, reset/pagehide cleanup, and safe `textContent` insertion. Added stable `data-testid` attributes. Applied the user's review refinements: safe Markdown rendering, collapsed source disclosures, collapsed work details with elapsed time, bounded scrolling quiz panel, and a modern local visual layer.
- [x] **Step 9 — Apply approved web security and accessibility design.** Added CSP, HSTS, nosniff, frame, and referrer headers; no remote assets or Cornell browser requests; citation host validation; semantic labeled controls and keyboard access; bounded generic errors and no content logging.
- [x] **Step 10 — Replace the Streamlit launch/dependency path.** Modified both launch modules for one-worker Uvicorn at `127.0.0.1:8765` and browser launch. Pinned FastAPI `0.167.0` and Uvicorn `0.56.0`, removed Streamlit, regenerated `uv.lock`, and retired the superseded Streamlit app/shell modules after checking imports.
- [x] **Step 11 — Update user launch/configuration documentation.** Replaced the README's Streamlit run command with both `uv run --env-file .env python -m ...` commands; retained `.env.example` and server-side `OLLAMA_API_KEY` setup; documented one-demo-at-a-time port use.
- [x] **Step 12 — Reconcile implementation summary and workflow state.** Updated the Unit 4 code-generation summary, plan checkboxes, `aidlc-state.md`, and append-only `audit.md`; recorded implementation paths, approval status, and no-test constraint.
- [x] **Step 13 — Perform generation-scope review.** Reviewed planned paths and imports; confirmed application code is under `src/`, checked request/session bounds, Host/Origin rules, headers, safe DOM insertion, source URL allowlisting, and server-only quiz keys/rubric. Re-ran the final Python AST, JavaScript syntax, HTML parsing, source/security scan, and `git diff --check` after applying the user's UI review refinements. No tests were added or run. Prepared the updated code-generation review package for user approval.

## Out of Scope

- No changes to Unit 1/2 business logic, Unit 3 agent/model policy, public-source adapters, or course-planning behavior.
- No React/Vue or npm toolchain, remote assets, live Cornell page/content loading from the browser UI, accounts, persistence, cloud hosting, or responsive-layout work.
- No test files were added and no tests were run during this code-generation pass. The later Build and Test stage added boundary/session tests, completed the full suite, and was explicitly approved; see its summary for final results.

## Security and Extension Applicability

- **Security Baseline (limited):** Applicable to loopback binding, Host/Origin checks, typed API bounds, session ownership, safe dynamic rendering, response headers, and content-free logs. Verify the implementation before presenting code-generation completion.
- **Resiliency Baseline:** N/A; disabled.
- **Partial PBT:** PBT-03/07/08 may apply to later tests of expiry, reset, and concurrency; no property tests are added in this plan pass. PBT-02 is N/A; PBT-09 reuses the existing dependency if selected later.

## Code Generation Planning Checklist

- [x] Read the approved Unit 4 requirements, Functional Design, NFR Design, Unit 3 facade/contracts, repository, screenshots, and current launch/dependency files.
- [x] Reconcile story coverage, exact code/doc paths, session/privacy boundary, typed quiz handling, screenshot behavior, and replacement of Streamlit with FastAPI.
- [x] Prepare this sequential generation plan. No application code or tests were generated during planning.
- [x] Receive explicit user approval of this complete plan on 2026-12-12 before starting Step 1.

## Approval Gate

Unit 4 FastAPI NFR Requirements and NFR Design were explicitly approved on 2026-12-12. This revised plan supersedes the earlier approved Streamlit plan. The plan itself requires explicit approval before code generation. No FastAPI application code is generated during Code Generation Planning.
> **Model-change update (2026-12-12):** This earlier plan's local Ollama dependency is superseded by hosted Ollama Cloud `gemma4:31b`; the current Unit 4 design includes a visible hosted-processing disclosure and transient local session handling.

