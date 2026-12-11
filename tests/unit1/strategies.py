"""Domain-valid Hypothesis strategies for selected Unit 1 invariants."""

from datetime import datetime, timezone

from hypothesis import strategies as st

from shared_contracts_and_public_data_foundations.catalog_models import (
    ProgramIndexEntry, ProgramRequirementRecord, RequirementGroup)
from shared_contracts_and_public_data_foundations.contracts import SourceCitation


@st.composite
def citations(draw):
    source = draw(st.sampled_from([
        ("cornell_roster", "https://classes.cornell.edu/browse/roster/FA26"),
        ("cu_reviews", "https://www.cureviews.org/api/courses/get-reviews"),
        ("cornell_programs_catalog", "https://catalog.cornell.edu/programs/sample/"),
    ]))
    return SourceCitation(source_name=source[0], url=source[1], retrieved_at=datetime.now(timezone.utc))


@st.composite
def program_records(draw, citation=None):
    citation = citation or draw(citations())
    program_id = draw(st.text(alphabet="abcdefghijklmnopqrstuvwxyz-", min_size=2, max_size=24))
    entry = ProgramIndexEntry(program_id=program_id, name="Program " + program_id,
        url="https://catalog.cornell.edu/programs/" + program_id + "/", citation=citation)
    groups = tuple(draw(st.lists(st.builds(RequirementGroup,
        group_id=st.text(alphabet="abcdef012345", min_size=3, max_size=12),
        heading=st.text(min_size=1, max_size=20), source_text=st.text(min_size=1, max_size=80),
        uncertain=st.booleans(), citation=st.just(citation)), min_size=1, max_size=4)))
    return ProgramRequirementRecord(entry=entry, groups=groups, retrieved_at=citation.retrieved_at)
