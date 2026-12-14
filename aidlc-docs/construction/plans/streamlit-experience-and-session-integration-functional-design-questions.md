# Unit 4 Functional Design Questions

> **Historical answers:** Any secondary reviewer presentation question below is superseded by the team's 2026-12-14 decision. The UI presents deterministic validation as the plan result.

> **Model-change update (2026-12-12):** The local-model references below are superseded by hosted Ollama Cloud `gemma4:31b`; the layout, interaction, and local session answers remain applicable.

> **Superseding design input (2026-12-12):** The user's FastAPI selection and new Class Roster screenshot supersede Streamlit-specific answers below. The chatbot replaces the three notice boxes and fills the Browse area; the banner and right-side term/search/filter panel remain. See the revised Unit 4 Functional Design artifacts. Prior answers remain in this file as historical team input.

Please answer each question by entering the option letter after `[Answer]:`. Choose X and describe a different preference if needed.

## Settled Demo Scope

The demo has two fixed-size, purely local decorative front-end variants: Cornell Class Roster Fall 2026 Browse and Cornell Programs of Study. Both use the same Course AIdvisor chat textbox, local model, and application services. Switching variants changes presentation only. Page controls are decorative; there is no runtime Cornell access or responsive-layout requirement. These decisions are settled and are not being asked again here.

## Question 1
What should happen when a student explicitly ends or resets the active session?

A) Provide a clear reset/end control that clears all student profile, conversation, plan, placement quiz/key/rubric, and answer state from Streamlit session state, then returns to a clean start.

B) Clear the conversational and quiz state but retain the profile and plan until the browser tab closes.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Clean-slate when the conversation ends, for privacy.

## Question 2
How should Unit 4 initialize student context for conversational intake?

A) Start with an empty, anonymous session and let the agent ask for needed academic context conversationally; do not require personal identifiers.

B) Present a structured profile form for major, minors, completed courses, goals, and preferences before enabling chat.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. The user may provide details upfront, if more are needed for their request, then the agent can ask followups. It should be conversational, to mimic an actual advisor.

## Question 3
How should Unit 4 display a generated placement quiz?

A) Display one question at a time, capture an answer before advancing, and keep question content and submitted answers in active session state; never display the key or rubric.

B) Display all questions together in one form, then submit the complete answer set; never display the key or rubric.

X) Other (please describe after [Answer]: tag below)

[Answer]: B. Display all the questions, so the user gets the gist of things. They may also skip around questions in this form.

## Question 4
If a student resets or refreshes the app while a placement quiz is incomplete, what should Unit 4 do?

A) Treat it as an incomplete quiz, clear its packet and answers on explicit reset/session end, and let the student start again through the agent if desired.

B) Preserve the quiz and answers across refreshes within the same browser session, while clearing them only on explicit end/reset.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. This is the easier option for a MVP version of the product.

## Question 5
How should Unit 4 manage Streamlit reruns and conversation presentation?

A) Keep the conversation transcript in active session state and render the full visible transcript on each rerun; submit only the newly entered message plus the minimal snapshot required by Unit 3.

B) Show only the latest user/assistant exchange, retaining any context required by Unit 3 in session state but not rendering prior turns.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. This would prevent duplicate conversations and be more beneficial to UX.

## Question 6
How should returned citations and source limitations appear in the UI?

A) Show citations next to the claims or result sections they support, with source links/labels and visible missing-data or uncertainty notes supplied by the typed result.

B) Put all citations and source issues in a compact expandable details section beneath each answer.

X) Other (please describe after [Answer]: tag below)

[Answer]: B. Citations might clutter the UI a bit if there's always presented alongside text. Putting them at the bottom is better.

## Question 7
How should deterministic plan validation and advisory Plan Evidence Review results be presented?

A) Show separate, clearly labeled sections: deterministic checks/status and advisory findings/review status. Never merge advisory concerns into deterministic status; show unavailable or inconclusive review explicitly.

B) Show one combined plan summary with deterministic and advisory findings interleaved, using labels on individual findings.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Having them separate and clearly labeled is good.

## Question 8
How should Unit 4 handle Unit 3 failures, timeouts, or partial responses?

A) Preserve and render any typed partial/deterministic results and their issues, show a bounded user-facing failure/uncertainty message, and allow the student to continue or retry in a later turn.

B) Replace the response with a generic error and require the student to restart the session.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. The more transparency the better, this description sufficies.

## Question 9
What student information should the UI request or retain in its active-session profile?

A) Request only academic context needed for supported tasks; do not request names, NetIDs, credentials, or passwords, and avoid retaining fields the student has not supplied or that are not needed.

B) Request a display name for a more personalized conversation, but no NetID or credentials.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Never ask for personal information beyond what is required for a task, especially identifying or private things like NetIDs or passwords.

## Question 10
How should Unit 4 ensure student content is not persisted or logged?

A) Keep profile, conversation, plans, quiz packet/key/rubric, and answers only in Streamlit active-session memory; do not write content to files, databases, browser storage, telemetry, or logs.

B) Allow an explicit user-controlled local export of the profile and plan, while keeping automatic persistence and logging disabled.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. As long as things are never written to a file, there shouldn't be any issues with not logging student content.

## Question 11
How should out-of-scope decisions and human advising handoffs be shown?

A) Render the agent's boundary explanation and approved Cornell academic advising link as a clear, visible handoff, preserving citations or uncertainty when returned.

B) Show the boundary explanation in chat, but place the advising link in a general help/about section.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Make the link visible and explain the handoff precisely.

## Question 12
What accessibility and interaction behavior should Unit 4 prioritize for chat, forms, and results?

A) Use Streamlit's semantic native widgets, clear labels/instructions, keyboard-operable controls, readable result hierarchy, and visible feedback for waiting, submitted, and error states; avoid custom widgets unless needed.

B) Prioritize a compact chat-first layout and rely on Streamlit defaults for keyboard and screen-reader behavior.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Making things look better with the native widgets is fine.

## Question 13
How should a demo user switch between the two decorative front-end variants?

A) Provide a simple visible selector in the demo (for example, a sidebar radio choice); changing it switches only the decorative shell and preserves the same active chat/model session.

B) Provide two separate launch choices, one for each shell; each launch starts an independent fresh chat session.

X) Other (please describe after [Answer]: tag below)

[Answer]: B. Providing two separate launch choices is preferred, since we'll use them as separate demos, with the chat information not needing to be preserved. This should be easier to implement.
