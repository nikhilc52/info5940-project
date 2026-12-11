# Unit 1 Code Generation Clarification

The CU Reviews route definitions return HTTP 404 when `get-by-info` finds no course record or `get-reviews` finds no reviews. The approved source-result design treats a valid empty search as `complete`, while source failures are `unavailable`. How should the adapter represent these endpoint-level 404 no-match responses?

## Question 1 — CU Reviews No-Match Responses

A) Treat 404 as a valid no-match: return an empty `complete` result with a typed informational `not_found` issue. Do not imply that the Cornell course itself does not exist.

B) Treat 404 as an `unavailable` source result with a typed source issue, so downstream callers disclose the lookup as unavailable.

X) Other (please describe after [Answer]: tag below)

[Answer]: B. Treat 404 as an `unavailable` source result with a typed source issue, so downstream callers disclose the CU Reviews lookup as unavailable. The Cornell Class Roster remains the source of truth for whether a course exists.
