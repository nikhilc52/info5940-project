# Unit 3 NFR Design Questions

Please answer each question by entering the option letter after `[Answer]:`. Choose X and describe a different preference if needed.

## Question 1
When the 30-second quick-lookup/quiz-generation budget or the 180-second full-plan budget expires while an Ollama/tool call is still running, how should Unit 3 enforce the end-to-end deadline?

A) Stop waiting for the in-flight call at the deadline, do not start further calls, return completed supported results, and disclose the unfinished operation. A later student retry is a new request.

B) Let the in-flight call finish even if it exceeds the budget, then return its result and report the overrun.

X) Other (please describe after [Answer]: tag below)

[Answer]: A

**Answer detail**: To maintain the 180-second budget, stop waiting when the allotted time expires.
