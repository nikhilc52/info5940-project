# Unit 2 Code Generation Summary

## Package and Interfaces

Unit 2 is implemented in `src/aidvisor/planning/` and is included in the existing Hatch package configuration alongside Unit 1. It uses direct typed Python calls and imports Unit 1 course, catalog, review, citation, and source-issue contracts rather than duplicating them. No runtime or development dependency was added.

| Module | Responsibility |
|---|---|
| `contracts.py` | Immutable, bounded Pydantic requests/results, structured rules, findings, placement quiz/rubric packet, and the separate advisory plan-review result type. |
| `mapping.py` | Map explicit structured requirements or caller-confirmed matches; retain unsupported prose matches as unverified proposals. |
| `validation.py` | Check explicit prerequisite rules (all-of and any-of), forbidden overlaps, structured requirement thresholds, missing evidence, and offering uncertainty. |
| `planning.py` | Apply targeted add/remove refinements, validate a caller-supplied plan, disclose a partial horizon, and rank only passed alternatives with identical deterministic coverage/constraint signatures. |
| `sentiment.py` | Categorize all non-empty review text using a small transparent local polarity lexicon; return citations and sample count. |
| `placement.py` | Grade complete answers against a typed quiz and rubric packet supplied by Unit 3; return an evidence-cited suggested starting course or an unresolved outcome. |

## Deterministic and Advisory Boundaries

- A prose-based catalog proposal is not counted as a satisfied requirement. A group without a supported structured rule or explicit user/advisor confirmation remains unrepresented or uncertain, and advisory proposals are kept separate.
- Known prerequisite, overlap, or structured requirement violations produce failed validation. Missing or unparseable evidence produces indeterminate status. The advisory result type cannot override this status.
- Unit 2 does not call Ollama or generate the plan-review findings. Unit 3 owns the local evidence-review call and passes/returns the typed advisory result; Unit 4 owns presentation and active session state.
- Plan assembly operates on caller-supplied courses and constraints. Unit 2 does not invent offerings or run an optimizer. If the requested horizon exceeds the feasible bound, the result identifies omitted semesters and validates only the returned portion.
- Course alternatives are ranked by stated preferences only when every candidate has passed validation and has identical deterministic requirement and hard-constraint signatures.

## Placement Assessment Boundary

Unit 3 generates each quiz and its answer key/rubric together. Unit 4 retains the quiz interaction and answers in active session memory. Unit 2 receives the generated quiz, rubric, answers, and cited course-sequence records through `PlacementAssessmentRequest`; it validates the packet structure and evidence references, computes the weighted score, and applies the supplied score bands. An absent rubric, incomplete answer set, evidence mismatch, or suggested course outside the supplied sequence yields an unresolved result.

The evaluator is deterministic for a given quiz/rubric/answer/evidence packet. It cannot independently establish that model-generated questions or answer keys are academically correct; that quality belongs to Unit 3's quiz-generation design and evaluation. Results remain informational, not official placement or eligibility decisions.

## Sentiment and Privacy

Sentiment is a coarse category derived locally from all usable review text. The current implementation uses a small explicit word lexicon and a short negation window; it is intentionally simple and does not claim statistical confidence or source-rating equivalence. Every result includes the actual usable-review count and source citations; source ratings, difficulty, and workload are not transformed. Empty or whitespace-only review input returns insufficient data.

These functions do not persist or log student inputs, quiz answers, plans, review content, or reviewer prompt/response content. They make no public-source or model calls. Any Unit 3 logging must follow the approved rule that permits only non-sensitive status and timing metadata.

## Tests and Story Coverage

Generated tests are in `tests/unit2/` and use in-memory Unit 1 records, fixed fixtures, and selected deterministic Hypothesis strategies. Coverage includes contracts, structured/prose mapping boundaries, prerequisites, overlaps, requirement thresholds, partial plans, preference ties, sentiment sample sizes, and quiz/rubric grading. Tests were generated but not executed; execution belongs to Build and Test.

Unit 2 supports J1-S2 through J1-S5, J2-S1 through J2-S6, and the local review-sentiment contribution to J3-S1. Unit 3 quiz generation/conversation and evidence review, and Unit 4 UI/session presentation, remain outside this unit.

## Known Limits

- Prose requirements need a separate evidence-bounded advisory interpretation; they are not converted to deterministic satisfaction here.
- The polarity lexicon is intentionally small and may return mixed/neutral for text whose sentiment it does not recognize.
- Planning is bounded and caller-driven; it validates and refines supplied proposals rather than solving all possible course schedules.
- Performance targets (placement evaluation under 5 seconds and end-to-end planning under 180 seconds) still require measurement in Build and Test on a representative team laptop.
- No CI workflow currently exists; selected property-test CI integration remains later Build and Test work.
