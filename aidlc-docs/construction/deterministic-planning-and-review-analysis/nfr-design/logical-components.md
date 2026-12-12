# Logical Components: Deterministic Planning and Review Analysis

## Design Status

NFR Design answers are incorporated and approved. The reviewer integration is approved cross-unit scope; its implementation belongs to Unit 3.

## Component View

The diagram shows the deterministic Unit 2 path and the automatically invoked, single-call Unit 3 Plan Evidence Review Agent. This cross-unit boundary was explicitly approved with the requirements/story and Functional Design revisions. Unit 3 will implement the reviewer; Unit 4 presents the outputs but does not recalculate them.

```mermaid
flowchart TD
    Inputs["Bounded student inputs and Unit 1 evidence"] --> Placement["Placement evaluator"]
    Inputs --> Mapping["Requirement mapper"]
    Inputs --> Planning["Plan assembly and refinement"]
    Planning --> Validation["Deterministic plan validator"]
    Mapping --> Planning
    Validation --> Deterministic["PlanValidationResult"]
    Validation -. "automatic; one call; max 30 sec" .-> Reviewer["Unit 3 Plan Evidence Review Agent"]
    Evidence["Supplied roster and catalog evidence"] --> Reviewer
    Deterministic --> Reviewer
    Reviewer --> Advisory["Separate advisory review result"]
    Deterministic --> Presentation["Unit 4 presentation"]
    Advisory --> Presentation
    Inputs --> Sentiment["Review sentiment aggregation"]
    Sentiment --> Presentation
    Placement --> Presentation
```

### Text Alternative

Bounded student inputs and validated Unit 1 evidence feed Unit 2's placement evaluator, requirement mapper, plan assembler/refiner, deterministic validator, and sentiment aggregation. Deterministic plan validation returns a typed status and evidence. The provisional Unit 3 reviewer is invoked automatically once per completed plan review and receives the plan, deterministic findings, and relevant supplied roster/catalog evidence. Its single call has a 30-second maximum within the 180-second operation cap; its advisory result remains distinct. Unit 4 presents available outputs without changing their status.

## Logical Components and Responsibilities

| Component | Responsibility | Independence and boundaries |
|---|---|---|
| Typed Request Boundary | Validate bounded plan, placement, mapping, and review requests; reject invalid sizes, horizons, and fields before work. | Pydantic contracts; no persistence, logging, or network access. |
| Unit 1 Evidence Provider | Supply validated course, catalog, review, citation, and coverage records already retrieved by Unit 1. | Read-only typed inputs; Unit 2 does not call public sources. |
| Requirement Mapper | Map course and program evidence to requirement groups, preserving satisfied/remaining/uncertain/unrepresented states and provenance. | Semantic prose ambiguity stays uncertain or explicitly unverified; deterministic mapping requires supported structured evidence. |
| Placement Evaluator | Score completed answers against the documented key/rubric and course-sequence evidence, returning suggestion, rationale, citations, or uncertainty. | Pure/local bounded operation targeting under 5 seconds once required inputs are available; no quiz delivery or session persistence. |
| Plan Assembler and Refiner | Assemble/refine a bounded plan and retain assumptions, preference rationale, constraints, and evidence state. | Bounded horizon; refinement changes only requested supported choices and revalidates affected outputs. If the requested horizon exceeds feasible work bounds, return a clearly labeled partial plan and explain each unprocessed portion; validate only the returned portion and do not imply full-horizon validation. |
| Deterministic Plan Validator | Evaluate explicit prerequisites, forbidden overlaps, and supported structured rules; return `PlanValidationResult` with status and evidence locators. | Independent of any model result; unknown rules/evidence yield indeterminate; known violations cannot pass. |
| Plan Evidence Review Agent (approved; Unit 3 implementation pending) | Review supplied plan, deterministic findings, and relevant roster/catalog evidence for possible semantic mismatches or unsupported claims. | Automatically invoked once per completed plan review through Unit 3 and hosted Ollama Cloud `gemma4:31b`. One call only, capped at 30 seconds and the remaining time under the 180-second end-to-end limit. No tool dispatch, arbitrary network access, or unrelated conversation; prompt/response content is never logged; only non-sensitive status/timing metadata may be logged. Typed advisory result only; cannot change deterministic status. |
| Review Sentiment Aggregator | Derive coarse local sentiment from all usable reviews and return citations plus sample count. | Source rating/difficulty/workload remain separate; zero usable text means insufficient data; no text is persisted. |
| Unit 4 Presentation Boundary | Display deterministic findings and any advisory reviewer state separately, preserving uncertainty, citations, assumptions, and sample counts. | Presentation only; does not recalculate validation, placement, or sentiment. |
| Test Harness | Exercise typed components with in-memory evidence, fixtures, mocks, scenario evaluations, and selected properties. | No routine live-source or hosted-service dependency; reviewer scenarios remain separate from deterministic assertions. |

## Result Flow and Failure Behavior

1. Validate and bound the request before evaluating it. Invalid requests return typed issues and do not enter processing. If feasible work cannot cover the requested horizon, return a labeled partial result, explain the unprocessed semesters and reason, and avoid claiming validation of the full horizon.
2. Preserve source citations, evidence completeness, and user-provided assumptions through mapping and planning.
3. Evaluate explicit rules deterministically. Return `passed`, `failed`, or `indeterminate`; retain the exact affected course/rule/evidence references.
4. Once the plan review completes, invoke the provisional reviewer automatically with only the scoped plan, deterministic result, and relevant supplied roster/catalog evidence. Make one call, with no retry, capped at 30 seconds and the remaining time before the 180-second operation deadline. Return `completed`, `inconclusive`, or `unavailable` separately. Any timeout/error does not discard or modify deterministic results.
5. Derive sentiment from all available usable reviews and attach the actual sample count. Missing usable text returns insufficient data.
6. Keep placement evaluation local and bounded. Missing evidence or incomplete answers return uncertainty; the 5-second measure starts after required inputs are available.
7. Unit 4 displays result types distinctly and preserves caveats. No output confers official academic status.

## Performance and Data Boundaries

- Placement answer evaluation: target under 5 seconds after completed answers and sequence evidence are available; quiz delivery and rendering are excluded.
- Full multi-semester planning: target under 180 seconds, including applicable Unit 1 retrieval and, provisionally, the separate reviewer call. The reviewer is automatically called once, capped at 30 seconds; timeout/failure is disclosed without retry while deterministic results remain available.
- Unit 2 consumes in-memory typed data, makes no public-source calls, and does not persist or log student inputs, answers, plans, or review text.
- Approved stack only; no solver, NLP package, hosted model SDK, separate reviewer deployment, cache, or data store is introduced by this design.

## Extension Applicability

- **Security Baseline (limited prototype scope):** Compliant for applicable controls through bounded typed boundaries, evidence provenance, untrusted-content handling, no student-data persistence/logging, and no network/tool authority for the provisional reviewer. UI controls remain Unit 4's responsibility; deployment, IAM, and centralized monitoring are N/A here.
- **Resiliency Baseline:** N/A; disabled. Typed unavailable/inconclusive states preserve deterministic outcomes without adding infrastructure patterns.
- **Property-Based Testing (partial):** PBT-03, PBT-07, and PBT-08 apply to selected pure invariants and CI/test implementation; PBT-02 is N/A; PBT-09 is compliant with the already approved dependency. Model-review behavior is assessed separately with scenario-based evaluation.
