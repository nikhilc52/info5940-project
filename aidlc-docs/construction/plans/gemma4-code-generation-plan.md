# Code Generation Plan: Hosted Gemma 4 Model Integration

## Plan Status

Approved by the user on 2026-12-12. This plan covers implementation alignment for the selected hosted Ollama Cloud `gemma4:31b`. The existing Unit 3 client already targets the hosted model. Unit 4 FastAPI UI generation remains outside this pass and gated by its revised NFR Requirements, NFR Design, and Code Generation Plan approvals.

## Scope

- Align the Unit 3 client and application composition with the current hosted Gemma decision and current approved NFR/design artifacts.
- Add or update configuration documentation/examples for `OLLAMA_API_KEY` without adding real credentials.
- Ensure the current student-facing interface discloses hosted processing before model interaction, following the approved Unit 4 design.
- Reconcile implementation summaries and state after implementation.
- Preserve fixed-host HTTPS calls, prompt-requested JSON with typed validation, no automatic retry/fallback, no student-content logging/persistence, and deterministic Unit 2 behavior.

## Generation Steps

- [x] Review current Unit 3 and Unit 4 implementation, active NFR/design approval status, `.env` handling, and user-visible disclosure requirements. The Unit 3 client already satisfies the hosted Gemma contract; the current Streamlit UI remains the runnable UI while the FastAPI revision is gated.
- [x] Confirm Unit 3 model configuration/client/composition match hosted Gemma contract; no transport changes were needed.
- [x] Add a visible hosted-processing disclosure to the current runnable UI; no replacement UI was generated.
- [x] Add a safe environment-variable reference and launch configuration guidance; no credential value was added.
- [x] Update the code-generation summary, this plan's checkboxes, `aidlc-state.md`, and append the outcome to `audit.md`.
- [x] Review the diff and whitespace. Tests were not run; Build and Test remains a later gated stage.

## Out of Scope

- Changing Unit 2 deterministic logic, adding model providers/fallbacks, transmitting more than task-relevant context, adding credential values, or bypassing the Unit 4 approval gates.
- Treating this plan approval as approval of pending NFR/design artifacts.

## Approval Gate

The user explicitly approved this plan on 2026-12-12. Unit 4 FastAPI generation remains gated by approval of its revised NFR Requirements, NFR Design, and Code Generation Plan. Runtime feedback corrections are tracked below and do not authorize the gated FastAPI generation.

## Runtime Feedback Corrections

- [x] Preserve citations and source issues nested in composed tool results, suppress inline source placeholders/URLs in assistant answers, and show descriptive clickable links in the UI's source section.
- [x] Replace full-catalog model input with bounded local program title/ID search and exact record lookup.
- [x] For prerequisite questions, use Gemma synthesis to interpret the full roster description alongside explicit prerequisites; preserve both fields without truncation in the fallback.
- [x] Align quiz prompt/schema with the required rubric/embedded answer key, parse wrapped JSON, retain strict citation and sequence checks, and report model timeouts as unavailable rather than invalid output.
