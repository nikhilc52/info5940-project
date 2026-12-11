# Unit 2 Functional Design Review Questions

Please answer each question by entering the option letter after `[Answer]:`. Choose X and describe a different preference if needed. These decisions affect Unit 2 implementation and will be incorporated into the design before code generation.

## Question 1
How should the system match student-entered courses to Cornell catalog requirement groups when the catalog provides requirement prose rather than explicit course-equivalency data?

A) Use only explicit course identifiers or course lists present in the curated requirement data; otherwise leave the match uncertain and ask for review.

B) Use deterministic rules based on clearly stated subject, course-number, or category constraints; retain citations and mark prose-only or ambiguous matches uncertain.

C) Use deterministic rules for explicit constraints and allow the local agent to propose additional matches, which must remain unverified until the student/advisor confirms them.

X) Other (please describe after [Answer]: tag below)

[Answer]: X. Since the requirements are prose-based, it's easier for the agent to assess whether or not a match is present given surrounding context. If you think deterministic rules can be applied, then use them, but the agent should help here.

## Question 2
What sentiment scale should Unit 2 use for its locally derived review-text sentiment score?

A) A normalized range from -1 (negative) through 0 (neutral) to +1 (positive).

B) A 0–100 scale, where higher values indicate more positive sentiment.

C) A small categorical result (negative, mixed/neutral, positive) with no numeric score.

X) Other (please describe after [Answer]: tag below)

[Answer]: C. Too detailed of a response may be incorrectly guided. A general sentiment is better

## Question 3
How much usable review text should be required before returning a sentiment result rather than “insufficient data”?

A) At least 3 usable reviews; below that, return insufficient data.

B) At least 5 usable reviews; below that, return insufficient data.

C) Return a result whenever at least 1 usable review exists, while clearly displaying the review count and a low-sample warning.

X) Other (please describe after [Answer]: tag below)

[Answer]: C. Any data is good data, for our purposes, but same size should *always* be given, regardless if theres a lot of reviews.

## Question 4
When multiple plans satisfy the hard requirements and constraints, how should the planner choose among them?

A) Prefer the plan that covers the most remaining selected-program requirements earliest, then use stated student interests and supported preferences as tie-breakers.

B) Prefer the plan that best matches stated student preferences, while keeping requirement coverage and validation findings visible for comparison.

C) Return a small set of feasible alternatives with their coverage and trade-offs, without declaring one plan the best.

X) Other (please describe after [Answer]: tag below)

[Answer]: B. We should match against the student's interests, provided two plans fulfill the same requirements.

## Question 5
For course sentiment summaries, what sample-size behavior do you intend?

A) Use the same number of usable reviews for every course within each comparison, bounded by the course with the fewest usable reviews; report that number every time.

B) Use one fixed review count for every comparison in the application; if any course has fewer reviews, return insufficient data for that comparison.

C) Use all available reviews for each course, but always display each sample size clearly.

X) Other (please describe after [Answer]: tag below)

[Answer]: C. Use all available reviews for each course, but always display each sample size clearly. (Clarified on 2026-12-11: “Ah, we meant *sample size*, not *same size*. So the answer to your question is C.”)
