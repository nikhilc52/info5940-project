import asyncio
import json

import httpx
import pytest

from aidvisor.agent.ollama_client import OllamaClient, OllamaError, _safe_provider_detail


def client_for(response):
    async def handler(request):
        return response

    return OllamaClient("test-secret", httpx.AsyncClient(transport=httpx.MockTransport(handler)))


def test_generate_returns_content_and_includes_schema_and_auth_header():
    captured = {}

    async def handler(request):
        captured["request"] = request
        return httpx.Response(200, json={"message": {"content": "answer"}})

    client = OllamaClient("test-secret", httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    result = asyncio.run(client.generate("prompt", timeout=2, schema={"type": "object"}))
    assert result == "answer"
    assert captured["request"].headers["Authorization"] == "Bearer test-secret"
    body = json.loads(captured["request"].read())
    assert '"type": "object"' in body["messages"][0]["content"]


def test_nonpositive_timeout_and_missing_credentials_are_rejected():
    with pytest.raises(ValueError):
        OllamaClient("")
    client = OllamaClient("test-secret")
    with pytest.raises(OllamaError, match="timeout"):
        asyncio.run(client.generate("prompt", timeout=0))


@pytest.mark.parametrize(("status", "detail", "category"), [
    (401, "bad", "unauthorized"), (403, "bad", "unauthorized"),
    (404, "missing", "model_unavailable"), (429, "later", "rate_limited"),
    (400, "add credits", "usage_credits_required"), (422, "invalid", "request_rejected"),
    (500, "down", "service_error"),
])
def test_provider_statuses_map_to_safe_categories(status, detail, category):
    client = client_for(httpx.Response(status, json={"error": detail}))
    with pytest.raises(OllamaError) as caught:
        asyncio.run(client.generate("prompt", timeout=2))
    assert caught.value.category == category


def test_malformed_success_and_transport_failures_are_categorized():
    client = client_for(httpx.Response(200, json={"message": {}}))
    with pytest.raises(OllamaError, match="malformed"):
        asyncio.run(client.generate("prompt", timeout=2))

    async def timeout_handler(request):
        raise httpx.ReadTimeout("late")

    timeout_client = OllamaClient("test-secret", httpx.AsyncClient(transport=httpx.MockTransport(timeout_handler)))
    with pytest.raises(OllamaError) as caught:
        asyncio.run(timeout_client.generate("prompt", timeout=2))
    assert caught.value.category == "timeout"


def test_provider_detail_redacts_credentials_and_bounds_output():
    detail = _safe_provider_detail(httpx.Response(400, json={
        "error": "Bearer abc api_key=secret " + "x" * 400,
    }))
    assert "abc" not in detail and "secret" not in detail
    assert len(detail) == 300
    assert _safe_provider_detail(httpx.Response(400, text="not-json")) is None
