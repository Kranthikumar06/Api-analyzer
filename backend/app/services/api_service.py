"""
api_service.py
--------------
Central dispatcher that routes to the correct provider service
based on the detected provider slug.
"""

from __future__ import annotations
from app.models.schemas import (
    HealthStatus,
    ModelInfo,
    RateLimitInfo,
    PromptTestResult,
)
from app.services import (
    openai_service,
    google_service,
    anthropic_service,
    huggingface_service,
    groq_service,
    openrouter_service,
)

# Map provider slug → service module
_SERVICE_MAP = {
    "openai": openai_service,
    "google": google_service,
    "anthropic": anthropic_service,
    "huggingface": huggingface_service,
    "groq": groq_service,
    "openrouter": openrouter_service,
}


def _get_service(slug: str):
    svc = _SERVICE_MAP.get(slug)
    if svc is None:
        raise ValueError(f"No service registered for provider: '{slug}'")
    return svc


async def validate_key(provider_slug: str, api_key: str) -> tuple[HealthStatus, dict]:
    """Validate key for the given provider. Returns (HealthStatus, raw_headers)."""
    return await _get_service(provider_slug).validate_key(api_key)


async def list_models(provider_slug: str, api_key: str) -> list[ModelInfo]:
    """List available models for the provider."""
    return await _get_service(provider_slug).list_models(api_key)


def parse_rate_limits(provider_slug: str, headers: dict) -> RateLimitInfo:
    """Parse rate-limit data from response headers."""
    return _get_service(provider_slug).parse_rate_limits(headers)


async def test_prompt(provider_slug: str, api_key: str, prompt: str, model: str | None = None) -> PromptTestResult:
    """Run a prompt test for the given provider."""
    return await _get_service(provider_slug).test_prompt(api_key, prompt, model)
