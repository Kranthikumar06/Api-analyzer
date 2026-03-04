"""
google_service.py
-----------------
Handles all interactions with the Google Gemini API.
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

BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
TIMEOUT = 20

KNOWN_MODELS: dict[str, dict] = {
    "gemini-1.5-pro": {"context_window": 1000000, "capabilities": ["chat", "vision", "long_context"]},
    "gemini-1.5-flash": {"context_window": 1000000, "capabilities": ["chat", "vision", "fast"]},
    "gemini-1.0-pro": {"context_window": 32768, "capabilities": ["chat"]},
    "gemini-pro-vision": {"context_window": 16384, "capabilities": ["chat", "vision"]},
    "embedding-001": {"context_window": 2048, "capabilities": ["embeddings"]},
    "text-bison-001": {"context_window": 8192, "capabilities": ["text_generation"]},
}


async def validate_key(api_key: str) -> tuple[HealthStatus, dict]:
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            r = await client.get(f"{BASE_URL}/models?key={api_key}")
        latency_ms = (time.perf_counter() - start) * 1000

        if r.status_code == 200:
            return (
                HealthStatus(
                    is_valid=True,
                    status_code=200,
                    message="Google Gemini API key is valid.",
                    latency_ms=round(latency_ms, 2),
                ),
                dict(r.headers),
            )
        elif r.status_code == 400:
            return (
                HealthStatus(
                    is_valid=False,
                    status_code=400,
                    message="Invalid or malformed API key.",
                    latency_ms=round(latency_ms, 2),
                ),
                dict(r.headers),
            )
        elif r.status_code == 403:
            return (
                HealthStatus(
                    is_valid=False,
                    status_code=403,
                    message="API key does not have permission (403 Forbidden).",
                    latency_ms=round(latency_ms, 2),
                ),
                dict(r.headers),
            )
        elif r.status_code == 429:
            return (
                HealthStatus(
                    is_valid=True,
                    status_code=429,
                    message="Rate limit exceeded. Key is valid but throttled.",
                    latency_ms=round(latency_ms, 2),
                ),
                dict(r.headers),
            )
        else:
            return (
                HealthStatus(
                    is_valid=False,
                    status_code=r.status_code,
                    message=f"Unexpected status: {r.status_code}",
                    latency_ms=round(latency_ms, 2),
                ),
                dict(r.headers),
            )
    except httpx.TimeoutException:
        latency_ms = (time.perf_counter() - start) * 1000
        return (
            HealthStatus(is_valid=False, message="Request timed out.", latency_ms=round(latency_ms, 2)),
            {},
        )
    except Exception as e:
        latency_ms = (time.perf_counter() - start) * 1000
        return (
            HealthStatus(is_valid=False, message=f"Connection error: {e}", latency_ms=round(latency_ms, 2)),
            {},
        )


async def list_models(api_key: str) -> list[ModelInfo]:
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            r = await client.get(f"{BASE_URL}/models?key={api_key}")
        if r.status_code != 200:
            return []
        data = r.json().get("models", [])
        models = []
        for m in data:
            mid = m.get("name", "").split("/")[-1]
            meta = KNOWN_MODELS.get(mid, {})
            models.append(
                ModelInfo(
                    id=mid,
                    name=m.get("displayName", mid),
                    context_window=meta.get("context_window"),
                    capabilities=meta.get("capabilities", ["chat"]),
                )
            )
        return models
    except Exception:
        return []


def parse_rate_limits(headers: dict) -> RateLimitInfo:
    # Google doesn't expose rate-limit headers directly; return estimates
    return RateLimitInfo(
        requests_per_minute=60,
        tokens_per_minute=32000,
        source="estimated",
    )


async def test_prompt(api_key: str, prompt: str, model: str | None = None) -> PromptTestResult:
    chosen_model = model or "gemini-1.5-flash"
    url = f"{BASE_URL}/models/{chosen_model}:generateContent?key={api_key}"
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(url, json=payload)
        latency_ms = (time.perf_counter() - start) * 1000
        if r.status_code == 200:
            body = r.json()
            candidates = body.get("candidates", [])
            text = ""
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                text = " ".join(p.get("text", "") for p in parts)
            usage = body.get("usageMetadata", {})
            return PromptTestResult(
                success=True,
                response_text=text,
                latency_ms=round(latency_ms, 2),
                model_used=chosen_model,
                token_usage=TokenUsage(
                    prompt_tokens=usage.get("promptTokenCount", 0),
                    completion_tokens=usage.get("candidatesTokenCount", 0),
                    total_tokens=usage.get("totalTokenCount", 0),
                ),
            )
        else:
            err = r.json().get("error", {}).get("message", f"HTTP {r.status_code}")
            return PromptTestResult(success=False, latency_ms=round(latency_ms, 2), error=err)
    except Exception as e:
        latency_ms = (time.perf_counter() - start) * 1000
        return PromptTestResult(success=False, latency_ms=round(latency_ms, 2), error=str(e))
