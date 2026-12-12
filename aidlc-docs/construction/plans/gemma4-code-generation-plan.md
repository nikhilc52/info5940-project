# Code Generation Plan: Hosted Gemma 4 Model Integration

## Plan Status

Approved by the user on 2026-12-12. This plan covers implementation alignment for the selected hosted Ollama Cloud `gemma4:31b`. The existing Unit 3 client already targeted the hosted model when this plan was executed. At that point, Unit 4 FastAPI UI generation was outside the plan and awaiting its separate approvals; those approvals were later received and the FastAPI implementation and Build and Test are now complete.

## Scope

- Align the Unit 3 client and application composition with the current hosted Gemma decision and current approved NFR/design artifacts.
- Add or update configuration documentation/examples for `OLLAMA_API_KEY` without adding real credentials.
- Ensure the current student-facing interface discloses hosted processing before model interaction, following the approved Unit 4 design.
- Reconcile implementation summaries and state after implementation.
- Preserve fixed-host HTTPS calls, prompt-requested JSON with typed validation, no automatic retry/fallback, no student-content logging/persistence, and deterministic Unit 2 behavior.

## Generation Steps

- [x] Review the then-current Unit 3 and Unit 4 implementation, NFR/design approval status, `.env` handling, and user-visible disclosure requirements. At this plan's execution, Streamlit remained the runnable UI and the FastAPI revision awaited separate approvals; the later FastAPI implementation is complete and approved.
- [x] Confirm Unit 3 model configuration/client/composition match hosted Gemma contract; no transport changes were needed.
- [x] Add a visible hosted-processing disclosure to the current runnable UI; no replacement UI was generated.
- [x] Add a safe environment-variable reference and launch configuration guidance; no credential value was added.
- [x] Update the code-generation summary, this plan's checkboxes, `aidlc-state.md`, and append the outcome to `audit.md`.
- [x] Review the diff and whitespace. Tests were not run during this code-generation pass; the later Build and Test stage has since completed and been approved. See its summary for final results.

## Out of Scope

- Changing Unit 2 deterministic logic, adding model providers/fallbacks, transmitting more than task-relevant context, adding credential values, or proceeding without the required Unit 4 approvals.
- Treating this plan approval as approval of pending NFR/design artifacts.

## Approval Gate

The user explicitly approved this plan on 2026-12-12. The subsequent Unit 4 FastAPI NFR Requirements, NFR Design, and Code Generation Plan were approved, and FastAPI generation was completed and approved. Runtime feedback corrections and final verification are recorded in the Unit 4 code summary and Build and Test summary.

## Runtime Feedback Corrections

- [x] Preserve citations and source issues nested in composed tool results, suppress inline source placeholders/URLs in assistant answers, and show descriptive clickable links in the UI's source section.
- [x] Replace full-catalog model input with bounded local program title/ID search and exact record lookup.
- [x] For prerequisite questions, use Gemma synthesis to interpret the full roster description alongside explicit prerequisites; preserve both fields without truncation in the fallback.
- [x] Align quiz prompt/schema with the required rubric/embedded answer key, parse wrapped JSON, retain strict citation and sequence checks, and report model timeouts as unavailable rather than invalid output.
