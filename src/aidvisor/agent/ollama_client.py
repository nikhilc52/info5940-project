"""Single-model localhost Ollama boundary; never logs request content."""

from __future__ import annotations

import json
from urllib.parse import urlsplit

import httpx


class OllamaError(RuntimeError):
    """Safe, content-free Ollama failure category."""

    def __init__(self, category: str):
        self.category = category
        super().__init__(category)


class OllamaClient:
    model = "qwen3:8b"

    def __init__(self, base_url: str = "http://127.0.0.1:11434", client: httpx.AsyncClient | None = None):
        parsed = urlsplit(base_url)
        if parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost", "::1"} or parsed.port != 11434:
            raise ValueError("Ollama must use the configured localhost service")
        self._url = base_url.rstrip("/") + "/api/generate"
        self._client = client

    async def generate(self, prompt: str, *, timeout: float, schema: dict | None = None) -> str:
        if timeout <= 0:
            raise OllamaError("timeout")
        payload = {"model": self.model, "prompt": prompt, "stream": False}
        if schema is not None:
            payload["format"] = schema
        try:
            if self._client is None:
                async with httpx.AsyncClient(timeout=timeout) as client:
                    response = await client.post(self._url, json=payload, timeout=timeout)
            else:
                response = await self._client.post(self._url, json=payload, timeout=timeout)
            response.raise_for_status()
            body = response.json()
            text = body.get("response")
            if not isinstance(text, str):
                raise OllamaError("malformed")
            return text
        except OllamaError:
            raise
        except httpx.TimeoutException as exc:
            raise OllamaError("timeout") from exc
        except (httpx.HTTPError, json.JSONDecodeError, ValueError, TypeError) as exc:
            raise OllamaError("unavailable") from exc
