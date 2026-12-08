# Pre-Construction Requirements Clarifications

The setup and extension questions below were answered during Requirements Analysis and are retained for reference. The new questions focus on open product decisions already identified in `requirements.md`. Answer each new question by adding a letter after its `[Answer]:` tag; add details where requested. These answers will clarify approved requirements before Construction begins.

## Open question 1: Planning horizon detail

For a plan covering up to four semesters, how should the system present semesters beyond the current or upcoming term when course offerings or catalog information are less certain?

A) Present all semesters at the same level of detail, while clearly marking unavailable or uncertain source information.

B) Present the current or upcoming semester in detail and label later semesters as tentative, with less specific recommendations where data is uncertain.

X) Other (please describe after [Answer]: tag below).

[Answer]: B. Provide current or upcoming semesters in detail using confirmed course and instructor setups and timings. For future semesters, label assumptions and make them only when there is a reasonable explanation; for example, a course offered each Spring for five years may reasonably be expected next Spring.

## Open question 2: Career goals and program requirements

When a student's career goals suggest courses that compete for space with major or minor requirements, how should the system balance those goals?

A) Prioritize completing major and minor requirements; show career-aligned alternatives when feasible.

B) Balance requirement progress and career goals, explaining the trade-offs without applying a fixed priority.

C) Prioritize career goals when the student explicitly asks, while showing the effect on requirement progress.

X) Other (please describe after [Answer]: tag below).

[Answer]: A. Prioritize graduation requirements and show career-aligned alternatives when feasible. If a significant conflict exists, prompt the student to consult an actual advisor.

## Open question 3: Student reports struggling

When a student says they are struggling in a course, what should the system do within its informational, non-official advising scope?

A) Respond supportively, offer general planning options such as reviewing workload or considering available course alternatives, and recommend discussing individualized decisions with an academic advisor.

B) Provide only a supportive response and direct the student to an academic advisor; do not suggest course or workload changes.

X) Other (please describe after [Answer]: tag below).

[Answer]: A. Respond supportively and offer general alternative paths, but recognize that a chatbot lacks the context for difficult individualized advice and recommend that the student consult a human academic advisor.

## Previous setup and extension answers

These questions and answers are retained from the completed setup phase for traceability.

### Question 1: Document scope

How should these documents be developed from the starter templates?

A) Keep them as templates for the team to fill in.

B) Populate them together; include a project summary, target users, problem, main capabilities, and success criteria after the answer.

X) Other (please describe after [Answer]: tag below).

[Answer]: A. We have filled in the required documents that you should read from.

### Question 2: Technical decisions

What technical environment should be recorded?

A) Leave technology choices undecided until the project vision is established.

B) Record an existing agreed stack; list languages, frameworks, data services, hosting, required versions, and any course constraints after the answer.

X) Other (please describe after [Answer]: tag below).

[Answer]: A. Technology choices can now be seen in the technical-environment.md document.

### Question 3: Security Extensions

Should security extension rules be enforced for this project?

A) Yes - enforce all SECURITY rules as blocking constraints (recommended for production-grade applications).

B) No - skip all SECURITY rules (suitable for PoCs, prototypes, and experimental projects).

X) Other (please describe after [Answer]: tag below).

[Answer]: Other. Security rules should be standard for prototypes, which is what our MVP product is.

### Question 4: Resiliency Extensions

Should the resiliency baseline be applied to this project?

This extension provides directional design-time guidance derived from the AWS Well-Architected Reliability Pillar, covering fault tolerance, availability, observability, and recovery. It is a first draft of resiliency decisions, not a production-readiness certification or an availability, RTO, or RPO guarantee; it does not replace a formal review of the built system.

A) Yes - apply the resiliency baseline as directional best practices and design-time guidance, to be validated before go-live.

B) No - skip the resiliency baseline (suitable for PoCs, prototypes, and experimental projects).

X) Other (please describe after [Answer]: tag below).

[Answer]: B. Skip the baseline for now, since this is a prototype model.

### Question 5: Property-Based Testing Extension

Should property-based testing (PBT) rules be enforced for this project?

A) Yes - enforce all PBT rules as blocking constraints (recommended for business logic, data transformations, serialization, or stateful components).

B) Partial - enforce PBT rules only for pure functions and serialization round-trips.

C) No - skip all PBT rules (suitable for simple CRUD applications, UI-only projects, or thin integration layers).

X) Other (please describe after [Answer]: tag below).

[Answer]: B. Partial. PBT rules should only be introduced for certain function tests, where non-PBT tests might be difficult to create. When in doubt as to which style of test to write, ask before writing.
