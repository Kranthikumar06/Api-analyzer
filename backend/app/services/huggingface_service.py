"""
huggingface_service.py
----------------------
Handles all interactions with the Hugging Face Inference API.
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

BASE_URL = "https://huggingface.co/api"
INFERENCE_URL = "https://router.huggingface.co/hf-inference/models"
CHAT_COMPLETIONS_URL = "https://router.huggingface.co/v1/chat/completions"
TIMEOUT = 20
WHOAMI_ENDPOINTS = ("whoami-v2", "whoami")
TEXT_PIPELINE_TAGS = ("text-generation", "text2text-generation", "conversational")
MODEL_DISCOVERY_LIMIT = 20

def _headers(api_key: str) -> dict:
    return {"Authorization": f"Bearer {api_key}"}


def _extract_context_window(config: dict) -> int | None:
    if not isinstance(config, dict):
        return None
    for key in ("max_position_embeddings", "n_positions", "max_sequence_length", "seq_length"):
        value = config.get(key)
        if isinstance(value, int) and value > 0:
            return value
    return None


def _extract_text_from_inference_response(body: object) -> str:
    if isinstance(body, list) and body:
        first = body[0]
        if isinstance(first, dict):
            return (
                first.get("generated_text")
                or first.get("summary_text")
                or first.get("translation_text")
                or str(first)
            )
    if isinstance(body, dict):
        return (
            body.get("generated_text")
            or body.get("summary_text")
            or body.get("translation_text")
            or body.get("answer")
            or str(body)
        )
    return str(body)


async def _discover_text_models(api_key: str, limit_per_tag: int = MODEL_DISCOVERY_LIMIT) -> list[ModelInfo]:
    discovered: dict[str, ModelInfo] = {}
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        for tag in TEXT_PIPELINE_TAGS:
            r = await client.get(
                f"{BASE_URL}/models",
                headers=_headers(api_key),
                params={
                    "pipeline_tag": tag,
                    "limit": limit_per_tag,
                    "sort": "downloads",
                    "direction": -1,
                    "inference": "warm",
                },
            )
            if r.status_code != 200:
                continue

            items = r.json() if isinstance(r.json(), list) else []
            for item in items:
                if not isinstance(item, dict):
                    continue
                model_id = item.get("id")
                if not model_id:
                    continue

                current = discovered.get(model_id)
                capabilities = set(current.capabilities) if current else set()
                capabilities.add(tag)

                context_window = _extract_context_window(item.get("config") or item.get("cardData") or {})
                discovered[model_id] = ModelInfo(
                    id=model_id,
                    name=item.get("modelId") or model_id,
                    context_window=context_window if context_window is not None else (current.context_window if current else None),
                    capabilities=sorted(capabilities),
                )

    return list(discovered.values())


async def validate_key(api_key: str) -> tuple[HealthStatus, dict]:
    """Verify the HF token by calling Hugging Face whoami endpoints."""
    start = time.perf_counter()
    try:
        responses: list[httpx.Response] = []
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            for endpoint in WHOAMI_ENDPOINTS:
                r = await client.get(f"{BASE_URL}/{endpoint}", headers=_headers(api_key))
                responses.append(r)
                if r.status_code == 200:
                    break

        latency_ms = (time.perf_counter() - start) * 1000
        r = responses[-1]

        if r.status_code == 200:
            info = r.json()
            name = (
                info.get("name")
                or info.get("fullname")
                or info.get("user", {}).get("name")
                or "unknown"
            )
            return (
                HealthStatus(
                    is_valid=True,
                    status_code=200,
                    message=f"Valid Hugging Face token. Logged in as: {name}",
                    latency_ms=round(latency_ms, 2),
                ),
                dict(r.headers),
            )
        elif r.status_code == 401:
            detail = ""
            try:
                payload = r.json()
                if isinstance(payload, dict):
                    detail = payload.get("error") or payload.get("message") or ""
            except Exception:
                detail = ""

            suffix = f" HF says: {detail}" if detail else ""
            return (
                HealthStatus(
                    is_valid=False,
                    status_code=401,
                    message=(
                        "Token rejected by Hugging Face. Use a User Access Token (hf_...), "
                        "ensure it is active, and grant at least Read scope."
                        f"{suffix}"
                    ),
                    latency_ms=round(latency_ms, 2),
                ),
                dict(r.headers),
            )
        elif r.status_code == 403:
            return (
                HealthStatus(
                    is_valid=False,
                    status_code=403,
                    message="Token is valid but missing required permissions/scopes for this endpoint.",
                    latency_ms=round(latency_ms, 2),
                ),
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
    try:
        return await _discover_text_models(api_key)
    except Exception:
        return []


def parse_rate_limits(headers: dict) -> RateLimitInfo:
    return RateLimitInfo(
        requests_per_minute=300,
        source="estimated",
    )


async def test_prompt(api_key: str, prompt: str, model: str | None = None) -> PromptTestResult:
    candidate_models: list[str] = []
    if model:
        candidate_models = [model]
    else:
        discovered = await _discover_text_models(api_key, limit_per_tag=10)
        candidate_models = [m.id for m in discovered]

    if not candidate_models:
        return PromptTestResult(
            success=False,
            latency_ms=0,
            error="No text-capable models discovered for this Hugging Face token.",
        )

    payload = {"inputs": prompt, "parameters": {"max_new_tokens": 256, "return_full_text": False}}

    start = time.perf_counter()
    last_error = "HTTP 404"

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            for candidate_model in candidate_models:
                url = f"{INFERENCE_URL}/{candidate_model}"
                r = await client.post(url, headers=_headers(api_key), json=payload)
                latency_ms = (time.perf_counter() - start) * 1000

                if r.status_code == 200:
                    body = r.json()
                    text = _extract_text_from_inference_response(body)
                    return PromptTestResult(
                        success=True,
                        response_text=text,
                        latency_ms=round(latency_ms, 2),
                        model_used=candidate_model,
                        token_usage=TokenUsage(),
                    )

                try:
                    response_payload = r.json()
                    response_error = response_payload.get("error") if isinstance(response_payload, dict) else None
                except Exception:
                    response_error = None

                if r.status_code in (404, 422):
                    chat_payload = {
                        "model": candidate_model,
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 256,
                    }
                    chat_r = await client.post(CHAT_COMPLETIONS_URL, headers=_headers(api_key), json=chat_payload)
                    latency_ms = (time.perf_counter() - start) * 1000

                    if chat_r.status_code == 200:
                        chat_body = chat_r.json() if isinstance(chat_r.json(), dict) else {}
                        choices = chat_body.get("choices", [])
                        text = ""
                        if choices and isinstance(choices[0], dict):
                            text = choices[0].get("message", {}).get("content", "")
                        usage = chat_body.get("usage", {})
                        return PromptTestResult(
                            success=True,
                            response_text=text,
                            latency_ms=round(latency_ms, 2),
                            model_used=candidate_model,
                            token_usage=TokenUsage(
                                prompt_tokens=usage.get("prompt_tokens", 0),
                                completion_tokens=usage.get("completion_tokens", 0),
                                total_tokens=usage.get("total_tokens", 0),
                            ),
                        )

                    try:
                        chat_payload_err = chat_r.json()
                        chat_error = chat_payload_err.get("error") if isinstance(chat_payload_err, dict) else None
                    except Exception:
                        chat_error = None

                    if chat_r.status_code in (401, 403):
                        return PromptTestResult(
                            success=False,
                            latency_ms=round(latency_ms, 2),
                            error=chat_error or f"HTTP {chat_r.status_code}",
                        )

                    last_error = chat_error or f"HTTP {chat_r.status_code}"
                    if model:
                        return PromptTestResult(success=False, latency_ms=round(latency_ms, 2), error=last_error)
                    continue

                if r.status_code in (401, 403):
                    return PromptTestResult(
                        success=False,
                        latency_ms=round(latency_ms, 2),
                        error=response_error or f"HTTP {r.status_code}",
                    )

                # For auto-select mode, skip transient/unavailable model endpoints and try the next discovered model.
                retryable_statuses = {400, 404, 409, 422, 423, 429, 500, 502, 503, 504}
                if r.status_code in retryable_statuses:
                    last_error = response_error or f"HTTP {r.status_code}"
                    if model:
                        return PromptTestResult(success=False, latency_ms=round(latency_ms, 2), error=last_error)
                    continue

                return PromptTestResult(
                    success=False,
                    latency_ms=round(latency_ms, 2),
                    error=response_error or f"HTTP {r.status_code}",
                )

        latency_ms = (time.perf_counter() - start) * 1000
        return PromptTestResult(
            success=False,
            latency_ms=round(latency_ms, 2),
            error=(
                "No discovered text model accepted this prompt request. "
                f"Last error: {last_error}"
            ),
        )
    except Exception as e:
        latency_ms = (time.perf_counter() - start) * 1000
        return PromptTestResult(success=False, latency_ms=round(latency_ms, 2), error=str(e))
