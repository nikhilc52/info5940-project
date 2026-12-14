# Unit 4 Code Generation Summary

## Status

The approved FastAPI replacement for the prior Streamlit implementation has been generated, refined in response to the user's UI review, and explicitly approved. Markdown is rendered safely, there is no separate student-facing agent activity area, source lists are collapsed disclosures, and the quiz panel scrolls within the assistant card. All 13 original plan steps are complete. No tests were added or run during original code generation; subsequent Build and Test added Unit 4 boundary/session tests and the final full-suite results are recorded in `../build-and-test/build-and-test-summary.md`.

## Generated Application Paths

- `src/aidvisor/ui/web/app.py`: FastAPI factory, guarded HTTP boundary, ephemeral session/chat/quiz/assessment routes, safe typed result serialization, and security headers.
- `src/aidvisor/ui/web/schemas.py`: bounded request/response contracts; browser quiz views exclude answer keys and rubric items.
- `src/aidvisor/ui/web/sessions.py`: process-local session state with lazy 30-minute expiry and explicit clearing.
- `src/aidvisor/ui/web/launcher.py`: one-worker loopback Uvicorn launch and browser opening.
- `src/aidvisor/ui/web/templates/`: Class Roster and Programs of Study semantic HTML shells.
- `src/aidvisor/ui/web/static/`: local CSS/JavaScript, accessible chat and quiz behavior, and safe DOM rendering.
- `src/aidvisor/ui/class_roster_demo.py` and `programs_of_study_demo.py`: thin launch modules. Superseded `app.py` and `shells.py` were removed after checking for remaining imports.
- `pyproject.toml` and `uv.lock`: pinned FastAPI/Uvicorn; Streamlit removed.

## Behaviors and Boundaries

- The UI calls Unit 3's in-process `AgentApplication`. The chat route appends one new turn and supplies no more than 12 recent turns in its next snapshot.
- A fresh 256-bit browser-memory token identifies each tab. Active transcript, context, quiz packet/rubric, sequence, and answers stay in process memory; reset/pagehide, idle expiry, and process exit clear the data.
- State-changing requests enforce Host/Origin rules and a pre-parse request body limit. One process-wide async lock admits one agent call at a time. FastAPI docs/OpenAPI are disabled.
- The browser receives safe quiz question/choice data, readiness criteria, and non-key score bands. Assessment answers return through Unit 3 to deterministic scoring; the answer key and item rubric are not serialized. After submission, future chat responses omit the completed quiz so the panel is not reopened; starting a new quiz returns the new quiz normally.
- Both pages use local assets. Dynamic text is inserted with `textContent`; citation links are host-validated. Source links use their own collapsed disclosure. Tool outcomes and deterministic plan metadata use a second collapsed disclosure labeled with measured per-turn work time. Specific uncertainty remains visible. A single animated waiting label polls a session-scoped progress route and describes actual fixed-tool work, such as catalog lookup, term-specific roster search, or course reviews. No separate agent activity area, hidden reasoning, or raw tool arguments are shown.
- Assistant and user messages support headings, paragraphs, lists, emphasis, inline code, fenced code, blockquotes, and validated HTTPS links through a DOM-only Markdown renderer; model text is never injected as HTML. Source lists start collapsed, and placement quiz contents are bounded by a scrollable panel inside the assistant card.
- The README contains launch commands and hosted Gemma server-key configuration.

## Review Scope

- Final review completed: Python AST parsing passed for 8 UI Python files, JavaScript syntax check passed, both HTML templates parsed, and `git diff --check` passed. The source scan found no `unsafe-inline`, `unsafe-eval`, browser persistence, `innerHTML`, or obsolete Streamlit references in the active UI/launch/readme/dependency paths.
- Code generation added no tests and ran none, as directed at that stage. Build and Test has since completed and been approved; final automated and user-reported manual results are in `../build-and-test/build-and-test-summary.md`.
- Security Baseline is applicable to loopback binding, bounded requests, session ownership, safe rendering, headers, and content-free logging. Resiliency Baseline is disabled (N/A). Partial PBT guidance is deferred because no tests are authorized in this pass.

## Approved Replacement Direction

- One local FastAPI/Uvicorn process with one worker, bound to `127.0.0.1`, with same-origin typed routes calling Unit 3's in-process `AgentApplication` facade.
- Project-local HTML/CSS/vanilla JavaScript pages; no external assets, frontend framework, build pipeline, or Cornell page loading from the browser.
- The Class Roster chat replaces the three notices and Browse area while preserving the banner and right filter sidebar. Transcript scrolls independently; composer remains visible.
- The Programs of Study variant uses its saved screenshot and shares chat behavior/model/services.
- Active profile, transcript, plan, quiz packet/key/rubric, and answers remain only in FastAPI process memory. A 256-bit per-tab token exists only in page JavaScript memory. Reset/pagehide clears the session; 30-minute idle expiry and process exit are fallbacks. No student-content logging/persistence.
- Local visual references include `references/class-roster-fa26-expanded.png` and `references/programs-of-study.png`; the expanded roster screenshot guides placement and proportions.

See the revised [code-generation plan](../../plans/streamlit-experience-and-session-integration-code-generation-plan.md).
