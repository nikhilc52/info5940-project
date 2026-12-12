"""Hosted Ollama Cloud boundary; never logs credentials or request content."""

from __future__ import annotations

import json
import os
import re

import httpx


class OllamaError(RuntimeError):
    """Safe Ollama error category with an optional bounded provider detail."""

    def __init__(self, category: str, provider_detail: str | None = None):
        self.category = category
        self.provider_detail = provider_detail
        super().__init__(category)


def _safe_provider_detail(response: httpx.Response) -> str | None:
    """Extract only the short provider error field; redact credential-like values."""
    try:
        body = response.json()
    except (json.JSONDecodeError, ValueError):
        return None
    detail = body.get("error") if isinstance(body, dict) else None
    if not isinstance(detail, str):
        return None
    detail = re.sub(r"(?i)bearer\s+[^\s,;]+", "Bearer [redacted]", detail)
    detail = re.sub(
        r"(?i)(api[_ -]?key\s*[:=]\s*)[^\s,;]+",
        r"\1[redacted]",
        detail,
    )
    detail = " ".join(detail.split())[:300]
    return detail or None


class OllamaClient:
    model = "gemma4:31b"

    def __init__(self, api_key: str | None = None, client: httpx.AsyncClient | None = None):
        credential = api_key or os.environ.get("OLLAMA_API_KEY")
        if not credential:
            raise ValueError("OLLAMA_API_KEY must be configured in the server environment")
        self._api_key = credential
        self._url = "https://ollama.com/api/chat"
        self._client = client

    async def generate(self, prompt: str, *, timeout: float, schema: dict | None = None) -> str:
        if timeout <= 0:
            raise OllamaError("timeout")
        structured_prompt = prompt
        if schema is not None:
            structured_prompt += "\n\nReturn only a JSON object matching this schema. Do not include markdown or commentary:\n"
            structured_prompt += json.dumps(schema, ensure_ascii=False)
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": structured_prompt}],
            "stream": False,
        }
        headers = {"Authorization": f"Bearer {self._api_key}"}
        try:
            if self._client is None:
                async with httpx.AsyncClient(timeout=timeout) as client:
                    response = await client.post(self._url, json=payload, headers=headers, timeout=timeout)
            else:
                response = await self._client.post(self._url, json=payload, headers=headers, timeout=timeout)
            response.raise_for_status()
            body = response.json()
            message = body.get("message")
            text = message.get("content") if isinstance(message, dict) else None
            if not isinstance(text, str):
                raise OllamaError("malformed")
            return text
        except OllamaError:
            raise
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            provider_detail = _safe_provider_detail(exc.response)
            detail_lower = (provider_detail or "").lower()
            if status in (401, 403):
                category = "unauthorized"
            elif status == 404:
                category = "model_unavailable"
            elif status == 429:
                category = "rate_limited"
            elif status == 400 and any(term in detail_lower for term in ("usage credits", "add credits", "subscribe")):
                category = "usage_credits_required"
            elif 400 <= status < 500:
                category = "request_rejected"
            else:
                category = "service_error"
            raise OllamaError(category, provider_detail) from exc
        except httpx.TimeoutException as exc:
            raise OllamaError("timeout") from exc
        except (httpx.HTTPError, json.JSONDecodeError, ValueError, TypeError) as exc:
            raise OllamaError("unavailable") from exc
