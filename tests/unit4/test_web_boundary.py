"""FastAPI boundary smoke tests without invoking hosted services."""

import asyncio
import base64

import httpx

from aidvisor.ui.web.app import create_app
from aidvisor.ui.web.schemas import AssistantPayload, SafeToolResult


def _token() -> str:
    return base64.urlsafe_b64encode(b"t" * 32).rstrip(b"=").decode("ascii")


def test_assistant_payload_accepts_more_than_100_completed_tool_results():
    tools = tuple(SafeToolResult(name="Search Courses", status="completed") for _ in range(101))
    payload = AssistantPayload(status="completed", tool_results=tools)
    assert len(payload.tool_results) == 101


def test_html_response_has_security_headers_and_docs_are_disabled(monkeypatch):
    monkeypatch.setattr("aidvisor.ui.web.app.create_agent_application", lambda: object())
    app = create_app("class-roster")

    async def check():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1:8765"
        ) as client:
            response = await client.get("/")
            assert response.status_code == 200
            assert "default-src 'self'" in response.headers["content-security-policy"]
            assert response.headers["strict-transport-security"] == "max-age=31536000; includeSubDomains"
            assert response.headers["x-content-type-options"] == "nosniff"
            assert response.headers["x-frame-options"] == "DENY"
            assert response.headers["referrer-policy"] == "strict-origin-when-cross-origin"
            assert (await client.get("/docs")).status_code == 404
            assert (await client.get("/openapi.json")).status_code == 404

    asyncio.run(check())


def test_chat_rejects_missing_session_and_foreign_origin(monkeypatch):
    monkeypatch.setattr("aidvisor.ui.web.app.create_agent_application", lambda: object())
    app = create_app("class-roster")

    async def check():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1:8765"
        ) as client:
            started = await client.post("/api/session/start", json={"session_token": _token()})
            assert started.status_code == 200

            unauthorized = await client.post("/api/chat", json={"message": "Show me INFO courses."})
            assert unauthorized.status_code == 401

            foreign_origin = await client.post(
                "/api/session/end",
                headers={"Origin": "https://example.com", "X-Aidvisor-Session": _token()},
            )
            assert foreign_origin.status_code == 403

    asyncio.run(check())
