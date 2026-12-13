"""Executable security checks for the local FastAPI boundary."""

import asyncio
import base64

import httpx
import pytest

from aidvisor.ui.web.app import create_app


TOKEN = base64.urlsafe_b64encode(b"s" * 32).rstrip(b"=").decode("ascii")


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setattr("aidvisor.ui.web.app.create_agent_application", lambda: object())
    return create_app("class-roster")


def test_foreign_hosts_origins_and_oversize_bodies_are_rejected(app):
    async def check():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1:8765") as client:
            foreign_host = await client.post("/api/session/start", json={"session_token": TOKEN}, headers={"Host": "attacker.example"})
            assert foreign_host.status_code == 400
            assert foreign_host.headers["x-content-type-options"] == "nosniff"
            foreign_origin = await client.post("/api/session/start", json={"session_token": TOKEN}, headers={"Origin": "https://attacker.example"})
            assert foreign_origin.status_code == 403
            assert "access-control-allow-origin" not in foreign_origin.headers
            oversized = await client.post("/api/session/start", content=b"x" * (256 * 1024 + 1))
            assert oversized.status_code == 413
            assert app.state.sessions._sessions == {}
            allowed = await client.post("/api/session/start", json={"session_token": TOKEN}, headers={"Origin": "http://localhost:8765"})
            assert allowed.status_code == 200

    asyncio.run(check())


def test_schema_bounds_and_unknown_or_expired_sessions_fail_closed(app):
    async def check():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1:8765") as client:
            invalid_token = await client.post("/api/session/start", json={"session_token": "short"})
            assert invalid_token.status_code == 422
            assert "session_token" not in invalid_token.text
            await client.post("/api/session/start", json={"session_token": TOKEN})
            headers = {"X-Aidvisor-Session": TOKEN}
            long_message = await client.post("/api/chat", json={"message": "x" * 8001}, headers=headers)
            assert long_message.status_code == 422
            too_many_courses = await client.post("/api/quiz/start", json={
                "sequence_label": "Synthetic", "term": "FA26", "course_codes": ["CS 1110"] * 31,
            }, headers=headers)
            assert too_many_courses.status_code == 422
            unknown = await client.post("/api/chat", json={"message": "Hello"}, headers={"X-Aidvisor-Session": "u" * 43})
            assert unknown.status_code == 401
            app.state.sessions._sessions[TOKEN].last_activity -= 1801
            expired = await client.post("/api/chat", json={"message": "Hello"}, headers=headers)
            assert expired.status_code == 401
            assert TOKEN not in app.state.sessions._sessions

    asyncio.run(check())


def test_agent_lock_prevents_simultaneous_processing(app):
    async def check():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1:8765") as client:
            await client.post("/api/session/start", json={"session_token": TOKEN})
            async with app.state.agent_lock:
                blocked = await client.post("/api/chat", json={"message": "Hello"}, headers={"X-Aidvisor-Session": TOKEN})
            assert blocked.status_code == 409
            assert "already being processed" in blocked.json()["detail"]

    asyncio.run(check())


def test_local_launcher_uses_loopback_single_worker(monkeypatch):
    from aidvisor.ui.web import launcher

    launched = {}
    monkeypatch.setattr(launcher.threading, "Timer", lambda *args: type("NoTimer", (), {"start": lambda self: None})())
    monkeypatch.setattr(launcher, "create_app", lambda shell: shell)
    monkeypatch.setattr(launcher.uvicorn, "run", lambda app, **kwargs: launched.update(app=app, **kwargs))
    launcher.run_demo("class-roster")
    assert launched["host"] == "127.0.0.1"
    assert launched["workers"] == 1
    assert launched["access_log"] is False
