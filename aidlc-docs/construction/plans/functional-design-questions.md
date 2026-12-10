# Unit 1 Functional Design Questions

Please answer each question by entering the option letter after `[Answer]:`. Choose X and describe a different preference if needed.

## Question 1
When catalog parsing cannot confidently identify a requirement group or its current status, how should Unit 1 represent it?

A) Preserve the source text and context, mark the structured interpretation uncertain, and exclude it from definitive coverage claims.

B) Preserve the source text and context, omit the structured requirement, and report a parsing issue for human review.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Transparency is key, so we want to mark things as uncertain if they are so.

## Question 2
What should the catalog review step require before a candidate snapshot replaces the active curated snapshot?

A) A reviewer checks coverage gaps, duplicates, invalid records, and flagged legacy/uncertain requirements; replacement is allowed after those findings are resolved or explicitly accepted.

B) A reviewer checks only whether every listed program has a candidate record; requirement-level issues remain visible but do not block replacement.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. A reviewer should perform a light check over any issues with the catalog.

## Question 3
How should adapter results handle partially valid source responses?

A) Return validated records with per-record issues and an incomplete result status; discard malformed records without losing valid records.

B) Reject the whole response when any record is malformed, returning issues and no records.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. The adapter should discard any malformed data points. Again, transparency is key and we want to prevent hallucinations.

## Question 4
For citations on structured catalog requirements, which source granularity should the design preserve?

The choice affects how precisely a mapped requirement can point back to its evidence. With A, each requirement group carries its own source excerpt along with the page URL and retrieval time. That makes it easier to show or audit the exact catalog text supporting a particular mapping, but stores repeated excerpts and creates more detailed citation records. With B, requirement groups share the program page's URL and retrieval time; this is simpler and stores less repeated data, but the reader must locate the supporting wording on the page, and the citation does not identify which excerpt supported that group. Both retain a link to the source page and its retrieval time.

A) Program-page URL, retrieval time, and the relevant source text/excerpt for each requirement group.

B) Program-page URL and retrieval time at the whole-program record level; requirement groups reference that shared citation.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. We want to provide citation records.
