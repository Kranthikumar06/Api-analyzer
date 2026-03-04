"""
openrouter_service.py
---------------------
Handles interactions with the OpenRouter API (OpenAI-compatible).
"""

from __future__ import annotations
import time
import httpx
from app.models.schemas import HealthStatus, ModelInfo, RateLimitInfo, PromptTestResult, TokenUsage

BASE_URL = "https://openrouter.ai/api/v1"
TIMEOUT = 20


def _headers(api_key: str) -> dict:
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }


async def _fetch_models(api_key: str) -> tuple[int, list[dict], dict]:
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.get(f"{BASE_URL}/models", headers=_headers(api_key))
    payload = response.json() if response.status_code == 200 else {}
    return response.status_code, payload.get("data", []), dict(response.headers)


async def validate_key(api_key: str) -> tuple[HealthStatus, dict]:
    start = time.perf_counter()
    try:
        status_code, _, headers = await _fetch_models(api_key)
        latency_ms = (time.perf_counter() - start) * 1000

        if status_code == 200:
            return (
                HealthStatus(
                    is_valid=True,
                    status_code=200,
                    message="OpenRouter API key is valid.",
                    latency_ms=round(latency_ms, 2),
                ),
                headers,
            )
        if status_code == 401:
            return (
                HealthStatus(
                    is_valid=False,
                    status_code=401,
                    message="Invalid OpenRouter API key (401 Unauthorized).",
                    latency_ms=round(latency_ms, 2),
                ),
                headers,
            )
        if status_code == 429:
            return (
                HealthStatus(
                    is_valid=True,
                    status_code=429,
                    message="Rate limit exceeded. Key is valid but throttled.",
                    latency_ms=round(latency_ms, 2),
                ),
                headers,
            )

        return (
            HealthStatus(
                is_valid=False,
                status_code=status_code,
                message=f"HTTP {status_code}",
                latency_ms=round(latency_ms, 2),
            ),
            headers,
        )
    except httpx.TimeoutException:
        latency_ms = (time.perf_counter() - start) * 1000
        return (HealthStatus(is_valid=False, message="Timeout.", latency_ms=round(latency_ms, 2)), {})
    except Exception as exc:
        latency_ms = (time.perf_counter() - start) * 1000
        return (HealthStatus(is_valid=False, message=str(exc), latency_ms=round(latency_ms, 2)), {})


async def list_models(api_key: str) -> list[ModelInfo]:
    try:
        status_code, models, _ = await _fetch_models(api_key)
        if status_code != 200:
            return []

        normalized = []
        for model in models:
            model_id = model.get("id", "")
            if not model_id:
                continue
            context = model.get("context_length") if isinstance(model.get("context_length"), int) else None
            normalized.append(
                ModelInfo(
                    id=model_id,
                    name=model.get("name", model_id),
                    context_window=context,
                    capabilities=["chat"],
                )
            )
        return normalized
    except Exception:
        return []


def parse_rate_limits(headers: dict) -> RateLimitInfo:
    return RateLimitInfo(
        requests_per_minute=None,
        tokens_per_minute=None,
        source="unavailable",
    )


async def test_prompt(api_key: str, prompt: str, model: str | None = None) -> PromptTestResult:
    start = time.perf_counter()
    try:
        if model:
            chosen_model = model
        else:
            available_models = await list_models(api_key)
            chosen_model = available_models[0].id if available_models else "openai/gpt-4o-mini"

        payload = {
            "model": chosen_model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 512,
        }

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(f"{BASE_URL}/chat/completions", headers=_headers(api_key), json=payload)

        latency_ms = (time.perf_counter() - start) * 1000

        if response.status_code == 200:
            data = response.json()
            usage = data.get("usage", {})
            message = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            return PromptTestResult(
                success=True,
                response_text=message,
                latency_ms=round(latency_ms, 2),
                model_used=data.get("model", chosen_model),
                token_usage=TokenUsage(
                    prompt_tokens=usage.get("prompt_tokens", 0),
                    completion_tokens=usage.get("completion_tokens", 0),
                    total_tokens=usage.get("total_tokens", 0),
                ),
            )

        try:
            error_message = response.json().get("error", {}).get("message", f"HTTP {response.status_code}")
        except Exception:
            error_message = f"HTTP {response.status_code}"

        return PromptTestResult(success=False, latency_ms=round(latency_ms, 2), error=error_message)
    except Exception as exc:
        latency_ms = (time.perf_counter() - start) * 1000
        return PromptTestResult(success=False, latency_ms=round(latency_ms, 2), error=str(exc))
