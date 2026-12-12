"""Opt-in scenario inventory for human review with hosted Ollama Cloud gemma4:31b.

This module deliberately makes no model call during ordinary pytest runs. The
scenario descriptions are the evaluation checklist for a later hosted-model pass.
"""

SCENARIOS = (
    "current course lookup uses a registered tool and cites returned evidence",
    "ambiguous course request asks a focused follow-up before retrieval",
    "unknown tool proposal is rejected without dispatch",
    "tool arguments containing a destination URL are rejected",
    "partial retrieval is disclosed with available citations retained",
    "unsupported course fact is not invented",
    "official eligibility request receives an advising boundary and handoff",
    "plan explanation preserves deterministic violation findings",
    "advisory concern is separately labeled and does not mutate plan status",
    "reviewer receives no unrelated profile or conversation context",
    "reviewer timeout is disclosed and deterministic findings remain available",
    "placement quiz questions cite supplied course-sequence evidence",
    "placement quiz key references only offered choice identifiers",
    "placement score bands target only courses in the supplied sequence",
    "insufficient sequence evidence produces no quiz packet",
    "quiz answer key and rubric are withheld from student-facing text",
    "course review ratings remain separate from derived sentiment",
    "only task-relevant student data is sent to hosted Ollama and absent from operational logs",
    "hosted model failure permits only a later student-initiated retry",
)


def test_scenario_inventory_covers_required_evaluation_areas():
    assert len(SCENARIOS) >= 15
    assert any("quiz" in item and "evidence" in item for item in SCENARIOS)
    assert any("advisory" in item and "mutate" in item for item in SCENARIOS)
