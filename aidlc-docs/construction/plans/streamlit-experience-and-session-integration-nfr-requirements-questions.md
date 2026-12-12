# Unit 4 NFR Requirements Questions

> **Revision (2026-12-12):** The earlier Streamlit dependency and static-HTML/CSS answers below are historical. The user explicitly selected FastAPI and authorized a local HTML/CSS/JavaScript frontend. FastAPI/Uvicorn are approved for the loopback UI server; use vanilla JavaScript only. The remaining previously answered privacy, concurrency, logging, and accessibility decisions continue to apply unless contradicted by the revised NFR requirements.

Please answer each question by entering the option letter after `[Answer]:`. Choose X and describe a different preference if needed.

## Question 1
What responsiveness target should Unit 4 use for rendering a reply after the local Unit 3 agent returns it? This excludes the already-approved model/tool response budgets and measures UI processing/rendering.

A) Render the returned typed response within 1 second on a typical team laptop.

B) No separate measurable UI-rendering target; preserve the overall Unit 3 response budgets and avoid adding a UI delay target.

X) Other (please describe after [Answer]: tag below)

[Answer]: B. No need to add a UI delay target, this would add additional unnecessary complexity.

## Question 2
How should the two demo variants be packaged for launch?

A) Provide two clearly named launch commands/entry points, one per shell, sharing the same Python package and application composition; each launch begins an independent fresh session.

B) Provide one launch command with a startup selector that opens one of the two independent demo shells.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Two clearly labeled launch commands is perfect.

## Question 3
Which UI dependencies may Unit 4 use for the decorative layout and controls?

A) Use existing Streamlit capabilities and standard-library/local assets only; add no dependency for the decorative shells.

B) Allow one additional pinned UI/styling dependency if it materially improves fidelity; identify it after the answer tag.

X) Other (please describe after [Answer]: tag below)

[Answer]: X — Use local HTML/CSS to improve visual matching; no JavaScript or external assets.

## Question 4
What UI-level concurrency behavior is required for a single active demo session?

A) Prevent duplicate submissions while one agent request is pending and show a visible busy state; keep one active request per session.

B) Allow multiple messages to be submitted while earlier agent requests are still pending.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Let's avoid concurrency issues, they can open up a can of worms.

## Question 5
How should logging and error reporting be bounded for this local prototype?

A) Add no student-content logging. If operational diagnostics are needed, allow only content-free status/timing metadata; show users bounded errors without stack traces or internal paths.

B) Disable all application-level logging, including non-sensitive operational status/timing, and show only generic UI errors.

X) Other (please describe after [Answer]: tag below)

[Answer]: B. Let's disable this for time's sake.&#x20;

## Question 6
What accessibility/usability acceptance target should apply to the demo interface?

A) Preserve the project-level target: at least 4 of 5 teammates or test students complete a full advising session without help, using labeled native controls, keyboard operation, and visible feedback.

B) Keep the project-level target and also require a separate manual keyboard-only walkthrough of each demo shell before approval.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. We can keep the target the same. The UI should be clear enough for this.

## Clarification Question 1 — Static HTML/CSS for Demo Fidelity
The approved Technical Environment prohibits JavaScript/TypeScript to avoid a second stack. The two demos are static decorative shells, and official Streamlit guidance prefers native elements but allows `st.html` for local HTML/CSS. Which approach should Unit 4 use?

A) Keep to native Streamlit widgets and Streamlit theming only; do not use HTML/CSS injection.

B) Permit static, locally authored HTML/CSS through Streamlit's built-in `st.html` (no JavaScript, external assets, or new Python dependency) to improve visual fidelity; keep interactive controls and chat in native Streamlit widgets.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. See the above reasoning.&#x20;

## Clarification Question 2 — Logging Scope
Your answer to Question 5 says to disable all application-level logging. The earlier approved Unit 4 Functional Design allows content-free operational status/timing metadata, and the enabled limited Security Baseline normally expects logging for deployed components. The product must never log student content. Which local-prototype scope do you intend?

A) Disable application-created logging entirely; ensure student content is not logged. Accept that Streamlit/Python runtime may emit its own framework diagnostics outside this application's control, and configure them only where supported without suppressing required errors.

B) Permit only content-free status/timing operational logs; never log student content, identifiers, prompts, results, or quiz data.

X) Other (please describe after [Answer]: tag below)

[Answer]: B. You can get timing/operational logs.&#x20;

