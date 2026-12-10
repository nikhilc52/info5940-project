# Unit 1 NFR Requirements Questions

Please answer each question by entering the option letter after `[Answer]:`. Choose X and describe a different preference if needed.

## Question 1
What timeout and retry policy should Unit 1 use for read-only public source requests? The overall project targets simple lookups under 30 seconds; the policy should leave time for local processing and clear failure disclosure.

A) Use a 10-second total request timeout and do not retry automatically; return an unavailable/partial result with a source issue.

B) Use a 10-second attempt timeout and allow one retry only for transient connection errors, HTTP 429 (respecting `Retry-After`), or HTTP 5xx, while staying within the 30-second simple-lookup target.

X) Other (please describe after [Answer]: tag below)

[Answer]: B. Use a 10-second attempt timeout and allow one retry only for transient connection errors, HTTP 429 (respecting `Retry-After`), or HTTP 5xx, while staying within the 30-second simple-lookup target. Respect web scraping policies.

## Question 2
The approved Functional Design identifies invariants for selected property-based tests. Which Python framework should the team use? The Technical Environment requires majority approval before adding an unlisted library.

A) Hypothesis, with the team approving its addition as a development dependency alongside pytest.

B) Another framework already approved by the team; name it after the answer tag.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Hypothesis, with the team approving its addition as a development dependency alongside pytest.
