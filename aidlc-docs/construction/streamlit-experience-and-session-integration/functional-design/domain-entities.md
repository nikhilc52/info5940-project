# Domain Entities: Local FastAPI Web UI and Session Integration

## UI and Session Concepts

### DemoShellChoice

Launch-time presentation selection identifying either the Cornell Class Roster Fall 2026 Browse-inspired shell or the Cornell Programs of Study-inspired shell. It contains no model or domain behavior and is not changed within an active demo session.

### ActiveConversationView

Transient UI state containing the visible ordered transcript, minimal student-supplied academic context, current plan/result references, and any active quiz interaction needed to render the current session. It exists only in FastAPI process memory under an opaque random per-tab session token. The token itself exists only in the page instance's JavaScript memory; neither it nor student content is persisted or logged.

### PlacementQuizViewState

Transient form state linking the Unit 3 `PlacementQuiz` packet to student-selected answers. The complete question set is shown in one form; answers may be entered in any order. The answer key and rubric are never part of the rendered view model, though they remain in the private session packet needed for evaluation.

### RenderedAssistantResponse

Presentation of a typed Unit 3 response: readable assistant message, optional structured plan/placement result sections, expandable citations/source issues, collapsed elapsed-time work details, uncertainty, and a visible advising handoff when applicable. It preserves deterministic validation status and does not invent facts.

### DemoLaunch

One of two independent local demo entry points. Each selects one decorative shell and initializes a fresh anonymous session using the same application service composition and hosted model.

## Relationships and Lifecycle

1. `DemoLaunch` selects a `DemoShellChoice` and creates an empty `ActiveConversationView`.
2. A submitted message is appended once, dispatched with the minimum session snapshot to Unit 3, and paired with the typed response in the transcript.
3. A generated quiz creates `PlacementQuizViewState`; submission passes answers through Unit 3, which coordinates Unit 2 scoring. Unit 4 renders the outcome only.
4. `RenderedAssistantResponse` presents results without altering their typed meaning or provenance.
5. Explicit end/reset destroys all session entities. A different launch choice creates a new independent session.

## Extension Applicability

- Security: entities and lifecycle keep student content transient and separate hidden quiz key/rubric from the rendered view.
- Resiliency: N/A; disabled.
- Partial PBT: state lifecycle/result separation are candidates for later invariant testing where useful.
