# Unit 3 Functional Design Clarification Questions

> **Historical answers:** Any secondary reviewer discussion below is superseded by the team's 2026-12-14 decision. Deterministic validation is the sole plan check.

Please answer each question by entering the option letter after `[Answer]:`. Choose X and describe a different preference if needed.

## Question 1
When the Plan Evidence Review Agent reports a possible issue, what should the original conversation agent do before presenting the result?

A) Treat the finding as advisory input: consider it when explaining the plan, but do not automatically modify the plan or run additional planning calls unless the student asks. Present the concern separately and let the student decide whether to revise.

B) Automatically propose a corrected plan when the finding suggests a supported correction, then rerun deterministic validation and the reviewer; show the original and revised outcomes distinctly.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. Let the student decide, and make them aware of the potential issue. If the student agrees, then the agent can retry the plan generation.

## Question 2
Is there a fixed maximum number of ordinary tool calls the conversation agent may make for one student request? No maximum is documented in the approved requirements or Unit 3 definition.

A) No fixed numeric cap; call only the necessary registered tools, resolve required ambiguity first, and report when the request cannot be completed with available capabilities/evidence.

B) Set a fixed maximum number of calls per student request; specify the number after the answer tag.

X) Other (please describe after [Answer]: tag below)

[Answer]: A. No fixed numeric cap -- any number of tool calls is fine, as long as it's reported when the agent's task cannot be completed.
