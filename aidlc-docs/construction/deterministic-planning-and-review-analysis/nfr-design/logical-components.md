# Logical Components: Deterministic Planning and Review Analysis

## Design Status

NFR Design answers are incorporated and approved. The current plan-check path uses Unit 2 deterministic validation.

## Component View

The diagram shows the deterministic Unit 2 path. Unit 3 explains the typed results, and Unit 4 presents them without recalculating validation.

```mermaid
flowchart TD
    Inputs["Bounded student inputs and Unit 1 evidence"] --> Placement["Placement evaluator"]
    Inputs --> Mapping["Requirement mapper"]
    Inputs --> Planning["Plan assembly and refinement"]
    Planning --> Validation["Deterministic plan validator"]
    Mapping --> Planning
    Validation --> Deterministic["PlanValidationResult"]
    Deterministic --> Presentation["Unit 4 presentation"]
    Inputs --> Sentiment["Review sentiment aggregation"]
    Sentiment --> Presentation
    Placement --> Presentation
```

### Text Alternative

Bounded student inputs and validated Unit 1 evidence feed Unit 2's placement evaluator, requirement mapper, plan assembler/refiner, deterministic validator, and sentiment aggregation. Deterministic plan validation returns a typed status and evidence. Unit 3 may explain these results, and Unit 4 presents them without changing their status.

## Logical Components and Responsibilities

| Component | Responsibility | Independence and boundaries |
|---|---|---|
| Typed Request Boundary | Validate bounded plan, placement, and mapping requests; reject invalid sizes, horizons, and fields before work. | Pydantic contracts; no persistence, logging, or network access. |
| Unit 1 Evidence Provider | Supply validated course, catalog, review, citation, and coverage records already retrieved by Unit 1. | Read-only typed inputs; Unit 2 does not call public sources. |
| Requirement Mapper | Map course and program evidence to requirement groups, preserving satisfied/remaining/uncertain/unrepresented states and provenance. | Semantic prose ambiguity stays uncertain or explicitly unverified; deterministic mapping requires supported structured evidence. |
| Placement Evaluator | Score completed answers against the documented key/rubric and course-sequence evidence, returning suggestion, rationale, citations, or uncertainty. | Pure/local bounded operation targeting under 5 seconds once required inputs are available; no quiz delivery or session persistence. |
| Plan Assembler and Refiner | Assemble/refine a bounded plan and retain assumptions, preference rationale, constraints, and evidence state. | Bounded horizon; refinement changes only requested supported choices and revalidates affected outputs. If the requested horizon exceeds feasible work bounds, return a clearly labeled partial plan and explain each unprocessed portion; validate only the returned portion and do not imply full-horizon validation. |
| Deterministic Plan Validator | Evaluate explicit prerequisites, forbidden overlaps, and supported structured rules; return `PlanValidationResult` with status and evidence locators. | Independent of any model result; unknown rules/evidence yield indeterminate; known violations cannot pass. |
| Review Sentiment Aggregator | Derive coarse local sentiment from all usable reviews and return citations plus sample count. | Source rating/difficulty/workload remain separate; zero usable text means insufficient data; no text is persisted. |
| Unit 4 Presentation Boundary | Display deterministic findings, preserving uncertainty, citations, assumptions, and sample counts. | Presentation only; does not recalculate validation, placement, or sentiment. |
| Test Harness | Exercise typed components with in-memory evidence, fixtures, mocks, scenario evaluations, and selected properties. | No routine live-source or hosted-service dependency. |

## Result Flow and Failure Behavior

1. Validate and bound the request before evaluating it. Invalid requests return typed issues and do not enter processing. If feasible work cannot cover the requested horizon, return a labeled partial result, explain the unprocessed semesters and reason, and avoid claiming validation of the full horizon.
2. Preserve source citations, evidence completeness, and user-provided assumptions through mapping and planning.
3. Evaluate explicit rules deterministically. Return `passed`, `failed`, or `indeterminate`; retain the exact affected course/rule/evidence references.
4. Preserve deterministic status and findings when the agent explains the plan. Missing evidence remains indeterminate and cannot be promoted by narration.
5. Derive sentiment from all available usable reviews and attach the actual sample count. Missing usable text returns insufficient data.
6. Keep placement evaluation local and bounded. Missing evidence or incomplete answers return uncertainty; the 5-second measure starts after required inputs are available.
7. Unit 4 displays result types distinctly and preserves caveats. No output confers official academic status.

## Performance and Data Boundaries

- Placement answer evaluation: target under 5 seconds after completed answers and sequence evidence are available; quiz delivery and rendering are excluded.
- Full multi-semester planning: target under 180 seconds, including applicable Unit 1 retrieval and deterministic validation.
- Unit 2 consumes in-memory typed data, makes no public-source calls, and does not persist or log student inputs, answers, plans, or review text.
- Approved stack only; no solver, NLP package, hosted model SDK, cache, or data store is introduced by this design.

## Extension Applicability

- **Security Baseline (limited prototype scope):** Compliant for applicable controls through bounded typed boundaries, evidence provenance, untrusted-content handling, and no student-data persistence/logging. UI controls remain Unit 4's responsibility; deployment, IAM, and centralized monitoring are N/A here.
- **Resiliency Baseline:** N/A; disabled. Typed unavailable and indeterminate states preserve deterministic outcomes without adding infrastructure patterns.
- **Property-Based Testing (partial):** PBT-03, PBT-07, and PBT-08 apply to selected pure invariants and CI/test implementation; PBT-02 is N/A; PBT-09 is compliant with the already approved dependency.
