"""Local ASGI latency measurement; excludes source retrieval and hosted inference."""

import asyncio
import base64
import statistics
import time

import httpx
import pytest

from aidvisor.agent.contracts import ConversationTurnResult
from aidvisor.ui.web.app import create_app


@pytest.mark.performance
def test_local_chat_boundary_latency(monkeypatch, record_property):
    class ImmediateAgent:
        async def respond(self, snapshot, message, *, on_progress=None):
            return ConversationTurnResult(status="completed", response="Synthetic response")

    monkeypatch.setattr("aidvisor.ui.web.app.create_agent_application", ImmediateAgent)
    app = create_app("class-roster")
    token = base64.urlsafe_b64encode(b"p" * 32).rstrip(b"=").decode("ascii")

    async def measure():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1:8765") as client:
            assert (await client.post("/api/session/start", json={"session_token": token})).status_code == 200
            headers = {"X-Aidvisor-Session": token}
            samples = []
            for _ in range(30):
                start = time.perf_counter()
                response = await client.post("/api/chat", json={"message": "Synthetic lookup"}, headers=headers)
                samples.append((time.perf_counter() - start) * 1000)
                assert response.status_code == 200
                assert response.json()["response"] == "Synthetic response"
            return samples

    samples = asyncio.run(measure())
    median_ms = statistics.median(samples)
    p95_ms = sorted(samples)[int(0.95 * (len(samples) - 1))]
    record_property("local_http_median_ms", round(median_ms, 2))
    record_property("local_http_p95_ms", round(p95_ms, 2))
    print(f"local chat boundary: median={median_ms:.2f} ms, p95={p95_ms:.2f} ms, n={len(samples)}")
