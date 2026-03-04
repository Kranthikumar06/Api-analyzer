"""
prompt_test.py
--------------
Router: POST /api/prompt-test
Sends a user prompt to the selected provider and returns the response,
token usage, latency, and an updated Strength Score.
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import PromptTestRequest, PromptTestResponse, ErrorResponse
from app.utils.provider_detector import get_provider_info
from app.utils.score_calculator import calculate_strength_score, calculate_latency_score
from app.models.schemas import HealthStatus, RateLimitInfo
from app.services import api_service

router = APIRouter(prefix="/api", tags=["Prompt Testing"])


@router.post(
    "/prompt-test",
    response_model=PromptTestResponse,
    responses={400: {"model": ErrorResponse}},
    summary="Test a prompt against a provider",
    description="Sends the prompt to the AI provider and returns the response, token usage, latency, and strength score.",
)
async def test_prompt(body: PromptTestRequest):
    if get_provider_info(body.provider) is None:
        raise HTTPException(status_code=400, detail=f"Unknown provider: {body.provider}")

    result = await api_service.test_prompt(
        provider_slug=body.provider,
        api_key=body.api_key,
        prompt=body.prompt,
        model=body.model,
    )

    # Build a lightweight strength score from the prompt test result
    health = HealthStatus(
        is_valid=result.success,
        message="Prompt test successful." if result.success else (result.error or "Failed"),
        latency_ms=result.latency_ms,
    )
    strength = calculate_strength_score(
        health=health,
        latency_ms=result.latency_ms,
        model_count=1,
        rate_limits=RateLimitInfo(source="unavailable"),
    )

    return PromptTestResponse(result=result, strength_score=strength)
