"""Property checks for transient per-tab session invariants."""

import base64
from unittest.mock import patch

import pytest
from hypothesis import given, settings, strategies as st

from aidvisor.ui.web.sessions import InMemorySessionStore, SessionNotFound


session_tokens = st.binary(min_size=32, max_size=32).map(
    lambda raw: base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")
)


@given(tokens=st.lists(session_tokens, min_size=1, max_size=8, unique=True))
@settings(max_examples=40, derandomize=True)
def test_ending_a_session_preserves_other_generated_sessions(tokens):
    store = InMemorySessionStore()
    for token in tokens:
        store.start(token).context["owner"] = token

    for token in tokens:
        assert store.get(token).context["owner"] == token

    active = set(tokens)
    for removed in tokens:
        store.end(removed)
        active.remove(removed)
        with pytest.raises(SessionNotFound):
            store.get(removed)
        for remaining in active:
            assert store.get(remaining).context["owner"] == remaining


@given(token=session_tokens, ttl=st.floats(min_value=0.01, max_value=600, allow_nan=False, allow_infinity=False))
@settings(max_examples=40, derandomize=True)
def test_session_expires_at_its_idle_ttl(token, ttl):
    now = [100.0]
    with patch("aidvisor.ui.web.sessions.time.monotonic", lambda: now[0]):
        store = InMemorySessionStore(idle_ttl_seconds=ttl)
        session = store.start(token)
        session.last_activity = now[0]

        now[0] += ttl + 1
        with pytest.raises(SessionNotFound):
            store.get(token)


@given(tokens=st.lists(session_tokens, min_size=0, max_size=8, unique=True))
@settings(max_examples=40, derandomize=True)
def test_clear_removes_every_generated_session(tokens):
    store = InMemorySessionStore()
    for token in tokens:
        store.start(token)

    store.clear()

    for token in tokens:
        with pytest.raises(SessionNotFound):
            store.get(token)
