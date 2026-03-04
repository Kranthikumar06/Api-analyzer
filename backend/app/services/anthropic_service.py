"""
anthropic_service.py
--------------------
Handles all interactions with the Anthropic (Claude) API.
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

BASE_URL = "https://api.anthropic.com/v1"
ANTHROPIC_VERSION = "2023-06-01"
TIMEOUT = 20

KNOWN_MODELS: list[ModelInfo] = [
    ModelInfo(id="claude-3-5-sonnet-20241022", name="Claude 3.5 Sonnet", context_window=200000, capabilities=["chat", "vision", "analysis"]),
    ModelInfo(id="claude-3-5-haiku-20241022", name="Claude 3.5 Haiku", context_window=200000, capabilities=["chat", "fast"]),
    ModelInfo(id="claude-3-opus-20240229", name="Claude 3 Opus", context_window=200000, capabilities=["chat", "vision", "complex_reasoning"]),
    ModelInfo(id="claude-3-sonnet-20240229", name="Claude 3 Sonnet", context_window=200000, capabilities=["chat", "vision"]),
    ModelInfo(id="claude-3-haiku-20240307", name="Claude 3 Haiku", context_window=200000, capabilities=["chat", "fast"]),
]


def _headers(api_key: str) -> dict:
    return {
        "x-api-key": api_key,
        "anthropic-version": ANTHROPIC_VERSION,
        "content-type": "application/json",
    }


async def validate_key(api_key: str) -> tuple[HealthStatus, dict]:
    """Anthropic doesn't have a /models endpoint; use a minimal messages call."""
    start = time.perf_counter()
    payload = {
        "model": "claude-3-haiku-20240307",
        "max_tokens": 5,
        "messages": [{"role": "user", "content": "Hi"}],
    }
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            r = await client.post(f"{BASE_URL}/messages", headers=_headers(api_key), json=payload)
        latency_ms = (time.perf_counter() - start) * 1000

        if r.status_code in (200, 201):
            return (
                HealthStatus(is_valid=True, status_code=r.status_code, message="Anthropic API key is valid.", latency_ms=round(latency_ms, 2)),
                dict(r.headers),
            )
        elif r.status_code == 401:
            return (
                HealthStatus(is_valid=False, status_code=401, message="Invalid API key (401 Unauthorized).", latency_ms=round(latency_ms, 2)),
                dict(r.headers),
            )
        elif r.status_code == 429:
            return (
                HealthStatus(is_valid=True, status_code=429, message="Rate limited but key is valid.", latency_ms=round(latency_ms, 2)),
                dict(r.headers),
            )
        else:
            return (
                HealthStatus(is_valid=False, status_code=r.status_code, message=f"HTTP {r.status_code}", latency_ms=round(latency_ms, 2)),
                dict(r.headers),
            )
    except httpx.TimeoutException:
        latency_ms = (time.perf_counter() - start) * 1000
        return (HealthStatus(is_valid=False, message="Timeout.", latency_ms=round(latency_ms, 2)), {})
    except Exception as e:
        latency_ms = (time.perf_counter() - start) * 1000
        return (HealthStatus(is_valid=False, message=str(e), latency_ms=round(latency_ms, 2)), {})


async def list_models(api_key: str) -> list[ModelInfo]:
    """Return Claude models (static list as Anthropic's models API is limited)."""
    return KNOWN_MODELS


def parse_rate_limits(headers: dict) -> RateLimitInfo:
    def _int(k: str):
        v = headers.get(k)
        try:
            return int(v) if v else None
        except Exception:
            return None

    return RateLimitInfo(
        requests_per_minute=_int("anthropic-ratelimit-requests-limit"),
        tokens_per_minute=_int("anthropic-ratelimit-tokens-limit"),
        remaining_requests=_int("anthropic-ratelimit-requests-remaining"),
        remaining_tokens=_int("anthropic-ratelimit-tokens-remaining"),
        source="response_headers",
    )


async def test_prompt(api_key: str, prompt: str, model: str | None = None) -> PromptTestResult:
    chosen_model = model or "claude-3-haiku-20240307"
    payload = {
        "model": chosen_model,
        "max_tokens": 512,
        "messages": [{"role": "user", "content": prompt}],
    }
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(f"{BASE_URL}/messages", headers=_headers(api_key), json=payload)
        latency_ms = (time.perf_counter() - start) * 1000
        if r.status_code in (200, 201):
            body = r.json()
            content = body.get("content", [])
            text = " ".join(c.get("text", "") for c in content if c.get("type") == "text")
            usage = body.get("usage", {})
            return PromptTestResult(
                success=True,
                response_text=text,
                latency_ms=round(latency_ms, 2),
                model_used=body.get("model", chosen_model),
                token_usage=TokenUsage(
                    prompt_tokens=usage.get("input_tokens", 0),
                    completion_tokens=usage.get("output_tokens", 0),
                    total_tokens=usage.get("input_tokens", 0) + usage.get("output_tokens", 0),
                ),
            )
        else:
            err = r.json().get("error", {}).get("message", f"HTTP {r.status_code}")
            return PromptTestResult(success=False, latency_ms=round(latency_ms, 2), error=err)
    except Exception as e:
        latency_ms = (time.perf_counter() - start) * 1000
        return PromptTestResult(success=False, latency_ms=round(latency_ms, 2), error=str(e))
