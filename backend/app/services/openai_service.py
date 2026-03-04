"""
openai_service.py
-----------------
Handles all interactions with the OpenAI API:
  - Key validation & health check
  - Model listing
  - Rate-limit header parsing
  - Prompt testing
"""

from __future__ import annotations
import time
import httpx
from app.models.schemas import (
    HealthStatus,
    ModelInfo,
    RateLimitInfo,
    PromptTestResult,
    TokenUsage,
)

BASE_URL = "https://api.openai.com/v1"
TIMEOUT = 20


def _auth_headers(api_key: str) -> dict:
    return {"Authorization": f"Bearer {api_key}"}


async def validate_key(api_key: str) -> tuple[HealthStatus, dict]:
    """Ping /models to validate key. Returns (HealthStatus, raw_headers)."""
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            r = await client.get(f"{BASE_URL}/models", headers=_auth_headers(api_key))
        latency_ms = (time.perf_counter() - start) * 1000

        if r.status_code == 200:
            return (
                HealthStatus(
                    is_valid=True,
                    status_code=200,
                    message="API key is valid. Authentication successful.",
                    latency_ms=round(latency_ms, 2),
                ),
                dict(r.headers),
            )
        elif r.status_code == 401:
            return (
                HealthStatus(
                    is_valid=False,
                    status_code=401,
                    message="Invalid API key. Authentication failed.",
                    latency_ms=round(latency_ms, 2),
                ),
                dict(r.headers),
            )
        elif r.status_code == 429:
            return (
                HealthStatus(
                    is_valid=True,
                    status_code=429,
                    message="Rate limit exceeded. Key is valid but temporarily throttled.",
                    latency_ms=round(latency_ms, 2),
                ),
                dict(r.headers),
            )
        else:
            return (
                HealthStatus(
                    is_valid=False,
                    status_code=r.status_code,
                    message=f"Unexpected response: {r.status_code}",
                    latency_ms=round(latency_ms, 2),
                ),
                dict(r.headers),
            )
    except httpx.TimeoutException:
        latency_ms = (time.perf_counter() - start) * 1000
        return (
            HealthStatus(
                is_valid=False,
                status_code=None,
                message="Request timed out. OpenAI endpoint unreachable.",
                latency_ms=round(latency_ms, 2),
            ),
            {},
        )
    except Exception as e:
        latency_ms = (time.perf_counter() - start) * 1000
        return (
            HealthStatus(
                is_valid=False,
                status_code=None,
                message=f"Connection error: {str(e)}",
                latency_ms=round(latency_ms, 2),
            ),
            {},
        )


async def list_models(api_key: str) -> list[ModelInfo]:
    """Fetch and return available models."""
    MODEL_META: dict[str, dict] = {
        "gpt-4o": {"context_window": 128000, "capabilities": ["chat", "vision", "function_calling"]},
        "gpt-4-turbo": {"context_window": 128000, "capabilities": ["chat", "vision", "function_calling"]},
        "gpt-4": {"context_window": 8192, "capabilities": ["chat", "function_calling"]},
        "gpt-3.5-turbo": {"context_window": 16385, "capabilities": ["chat", "function_calling"]},
        "text-embedding-3-large": {"context_window": 8191, "capabilities": ["embeddings"]},
        "text-embedding-3-small": {"context_window": 8191, "capabilities": ["embeddings"]},
        "whisper-1": {"context_window": None, "capabilities": ["audio", "transcription"]},
        "dall-e-3": {"context_window": None, "capabilities": ["image_generation"]},
        "dall-e-2": {"context_window": None, "capabilities": ["image_generation"]},
        "tts-1": {"context_window": None, "capabilities": ["text_to_speech"]},
    }

    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            r = await client.get(f"{BASE_URL}/models", headers=_auth_headers(api_key))
        if r.status_code != 200:
            return []
        data = r.json().get("data", [])
        models = []
        for m in sorted(data, key=lambda x: x.get("id", "")):
            mid = m.get("id", "")
            meta = MODEL_META.get(mid, {})
            models.append(
                ModelInfo(
                    id=mid,
                    name=mid.replace("-", " ").title(),
                    context_window=meta.get("context_window"),
                    capabilities=meta.get("capabilities", ["chat"]),
                )
            )
        return models
    except Exception:
        return []


def parse_rate_limits(headers: dict) -> RateLimitInfo:
    """Parse OpenAI rate-limit headers."""
    def _int(key: str) -> int | None:
        v = headers.get(key)
        if v is None:
            return None
        try:
            return int(str(v).replace(",", ""))
        except Exception:
            return None

    return RateLimitInfo(
        requests_per_minute=_int("x-ratelimit-limit-requests"),
        tokens_per_minute=_int("x-ratelimit-limit-tokens"),
        remaining_requests=_int("x-ratelimit-remaining-requests"),
        remaining_tokens=_int("x-ratelimit-remaining-tokens"),
        source="response_headers",
    )


async def test_prompt(api_key: str, prompt: str, model: str | None = None) -> PromptTestResult:
    """Send a chat completion request and return the result."""
    chosen_model = model or "gpt-3.5-turbo"
    payload = {
        "model": chosen_model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 512,
    }
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(
                f"{BASE_URL}/chat/completions",
                headers={**_auth_headers(api_key), "Content-Type": "application/json"},
                json=payload,
            )
        latency_ms = (time.perf_counter() - start) * 1000
        if r.status_code == 200:
            body = r.json()
            choice = body.get("choices", [{}])[0]
            usage = body.get("usage", {})
            return PromptTestResult(
                success=True,
                response_text=choice.get("message", {}).get("content", ""),
                latency_ms=round(latency_ms, 2),
                model_used=body.get("model", chosen_model),
                token_usage=TokenUsage(
                    prompt_tokens=usage.get("prompt_tokens", 0),
                    completion_tokens=usage.get("completion_tokens", 0),
                    total_tokens=usage.get("total_tokens", 0),
                ),
            )
        else:
            return PromptTestResult(
                success=False,
                latency_ms=round(latency_ms, 2),
                error=r.json().get("error", {}).get("message", f"HTTP {r.status_code}"),
            )
    except Exception as e:
        latency_ms = (time.perf_counter() - start) * 1000
        return PromptTestResult(success=False, latency_ms=round(latency_ms, 2), error=str(e))
