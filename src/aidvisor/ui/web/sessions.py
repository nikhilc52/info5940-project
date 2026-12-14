"""Ephemeral per-tab conversation and quiz state for the local UI."""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Any

from aidvisor.planning.contracts import PlacementAnswer, PlacementQuiz
from shared_contracts_and_public_data_foundations.course_models import CourseRecord

from .schemas import TranscriptEntry


_TOKEN_PATTERN = re.compile(r"^[A-Za-z0-9_-]{43}$")


class SessionNotFound(LookupError):
    """Raised when a page token is absent, unknown, or expired."""


@dataclass(slots=True)
class ActiveSession:
    """Mutable state owned by one active browser tab; the token is not stored here."""

    transcript: list[TranscriptEntry] = field(default_factory=list)
    context: dict[str, Any] = field(default_factory=dict)
    quiz: PlacementQuiz | None = None
    course_sequence: tuple[CourseRecord, ...] = ()
    answers: tuple[PlacementAnswer, ...] = ()
    progress_status: str | None = None
    last_activity: float = field(default_factory=time.monotonic)


class InMemorySessionStore:
    """Process-local session store with lazy 30-minute expiry and explicit deletion."""

    def __init__(self, idle_ttl_seconds: float = 30 * 60) -> None:
        if idle_ttl_seconds <= 0:
            raise ValueError("idle_ttl_seconds must be positive")
        self._idle_ttl_seconds = idle_ttl_seconds
        self._sessions: dict[str, ActiveSession] = {}

    def start(self, token: str) -> ActiveSession:
        self._validate_token(token)
        self._purge_expired()
        if token in self._sessions:
            raise ValueError("session token is already active")
        session = ActiveSession()
        self._sessions[token] = session
        return session

    def get(self, token: str) -> ActiveSession:
        self._validate_token(token)
        self._purge_expired()
        session = self._sessions.get(token)
        if session is None:
            raise SessionNotFound("session is unavailable")
        session.last_activity = time.monotonic()
        return session

    def end(self, token: str) -> None:
        self._validate_token(token)
        self._sessions.pop(token, None)
        self._purge_expired()

    def clear(self) -> None:
        """Drop all process-local state during application shutdown."""
        self._sessions.clear()

    def _purge_expired(self) -> None:
        cutoff = time.monotonic() - self._idle_ttl_seconds
        expired = [token for token, session in self._sessions.items() if session.last_activity <= cutoff]
        for token in expired:
            self._sessions.pop(token, None)

    @staticmethod
    def _validate_token(token: str) -> None:
        if not _TOKEN_PATTERN.fullmatch(token):
            raise SessionNotFound("session is unavailable")
