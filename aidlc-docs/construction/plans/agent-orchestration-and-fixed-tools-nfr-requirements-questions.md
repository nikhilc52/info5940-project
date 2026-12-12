# Unit 3 NFR Requirements Questions

> **Historical decision record (2026-12-12):** These questions and answers record the earlier local `qwen3:8b` decision and the then-current exclusion of hosted models. The user later selected hosted Ollama Cloud `gemma4:31b`; current requirements supersede those earlier assumptions without changing the recorded answers.

Please answer each question by entering the option letter after `[Answer]:`. Choose X and describe a different preference if needed.

## Question 1
What response-time target should apply to generating and validating a placement quiz after the relevant course-sequence evidence is available? The project target for simple lookups is under 30 seconds on a typical team laptop; student quiz-taking time is separate.

A) Apply the existing under-30-second target to quiz generation and validation; if it cannot be met, disclose that the quiz is unavailable rather than showing a partial/unvalidated packet.

B) Treat quiz generation as best-effort with no separate latency threshold; report delays or failure and provide a student retry path.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. The same 30-second target should apply here. The quiz is relatively short and it's multiple choice.

## Question 2
If the primary local Ollama model (`qwen3:8b`) is unavailable or fails, should the agent automatically try a configured larger local Ollama model? The Technical Environment allows a larger local model as a possible fallback; hosted models are out of scope.

A) Do not switch models automatically; report the failure and let the student retry in a later turn.

B) Automatically try the configured larger local model once, only on localhost and within the applicable response-time budget; if that also fails, disclose the failure and allow student retry.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Do not switch the local model. If we need to change this, we'll replace the entire thing. For your purposes, assume qwen3:8b is the only one available.

## Question 3
The team selected no fixed numeric tool-call cap. How should Unit 3 apply the existing end-to-end time targets to requests that require multiple ordinary tool calls?

A) Keep no numeric call-count cap, but use the existing under-30-second simple-lookup and under-180-second full-plan targets as end-to-end budgets; when a budget is reached, return available supported results and disclose what remains incomplete.

B) Keep no numeric call-count cap and apply those targets only to simple lookups/full plans respectively; other multi-tool conversational tasks have no fixed end-to-end time budget, but failures and inability to complete must be disclosed.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. This is exactly what we want. 180 second full-plan and 30-second quick lookups.
