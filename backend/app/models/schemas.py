"""
schemas.py
----------
Pydantic models for request validation and response serialization.
"""

from __future__ import annotations
from typing import Any, Optional
from pydantic import BaseModel, Field


# ─────────────────────────── Request Models ───────────────────────────────────

class ValidateKeyRequest(BaseModel):
    api_key: str = Field(..., min_length=5, description="The AI API key to validate")


class PromptTestRequest(BaseModel):
    api_key: str = Field(..., min_length=5)
    provider: str = Field(..., description="Provider slug: openai | google | anthropic | huggingface | groq | openrouter")
    model: Optional[str] = Field(None, description="Specific model override (optional)")
    prompt: str = Field(..., min_length=1, max_length=4000)


# ─────────────────────────── Sub-response Models ──────────────────────────────

class ProviderInfo(BaseModel):
    name: str
    slug: str
    logo: str
    color: str


class HealthStatus(BaseModel):
    is_valid: bool
    status_code: Optional[int] = None
    message: str
    latency_ms: float


class ModelInfo(BaseModel):
    id: str
    name: str
    context_window: Optional[int] = None
    capabilities: list[str] = []


class RateLimitInfo(BaseModel):
    requests_per_minute: Optional[int] = None
    tokens_per_minute: Optional[int] = None
    requests_per_day: Optional[int] = None
    remaining_requests: Optional[int] = None
    remaining_tokens: Optional[int] = None
    reset_in_seconds: Optional[int] = None
    source: str = "estimated"


class TokenUsage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class PromptTestResult(BaseModel):
    success: bool
    response_text: Optional[str] = None
    latency_ms: float = 0
    token_usage: TokenUsage = TokenUsage()
    model_used: Optional[str] = None
    error: Optional[str] = None


class StrengthScore(BaseModel):
    overall: float = Field(..., ge=0, le=100, description="Overall API strength score 0-100")
    latency: float = Field(..., ge=0, le=100)
    reliability: float = Field(..., ge=0, le=100)
    capability: float = Field(..., ge=0, le=100)
    quota: float = Field(..., ge=0, le=100)
    grade: str  # A+, A, B, C, D, F
    verdict: str


# ─────────────────────────── Top-level Response Models ────────────────────────

class ValidationResponse(BaseModel):
    provider: ProviderInfo
    health: HealthStatus
    models: list[ModelInfo] = []
    rate_limits: RateLimitInfo
    strength_score: StrengthScore
    raw_headers: dict[str, Any] = {}


class PromptTestResponse(BaseModel):
    result: PromptTestResult
    strength_score: StrengthScore


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
