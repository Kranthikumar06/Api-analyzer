"""
validate.py
-----------
Router: POST /api/validate
Validates an API key, detects provider, fetches models & rate limits,
and returns a full ValidationResponse with Strength Score.
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import ValidateKeyRequest, ValidationResponse, ErrorResponse
from app.utils.provider_detector import detect_provider, get_provider_info
from app.utils.score_calculator import calculate_strength_score
from app.services import api_service

router = APIRouter(prefix="/api", tags=["Validation"])


@router.post(
    "/validate",
    response_model=ValidationResponse,
    responses={400: {"model": ErrorResponse}},
    summary="Validate an AI API key",
    description="Detects provider, checks health, lists models, parses rate limits, and computes strength score.",
)
async def validate_api_key(body: ValidateKeyRequest):
    provider_meta = detect_provider(body.api_key)

    if provider_meta is None:
        raise HTTPException(
            status_code=400,
            detail="Unrecognized API key format. Supported providers: OpenAI, Google, Anthropic, Hugging Face.",
        )

    slug = provider_meta["slug"]
    provider_info = get_provider_info(slug)

    # Run health check
    health, raw_headers = await api_service.validate_key(slug, body.api_key)

    # Parallel: list models and parse rate limits (models only if key is valid)
    models = []
    if health.is_valid:
        models = await api_service.list_models(slug, body.api_key)

    rate_limits = api_service.parse_rate_limits(slug, raw_headers)

    # Compute strength score
    strength = calculate_strength_score(
        health=health,
        latency_ms=health.latency_ms,
        model_count=len(models),
        rate_limits=rate_limits,
    )

    return ValidationResponse(
        provider=provider_info,
        health=health,
        models=models,
        rate_limits=rate_limits,
        strength_score=strength,
        raw_headers={k: v for k, v in raw_headers.items() if "ratelimit" in k.lower() or "x-request" in k.lower()},
    )
