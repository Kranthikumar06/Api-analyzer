"""
score_calculator.py
-------------------
Calculates the API Strength Score (0-100) and per-dimension scores
based on health, latency, model count, and rate-limit data.
"""

from __future__ import annotations
from app.models.schemas import StrengthScore, HealthStatus, RateLimitInfo


def _grade(score: float) -> str:
    if score >= 90:
        return "A+"
    elif score >= 80:
        return "A"
    elif score >= 70:
        return "B"
    elif score >= 60:
        return "C"
    elif score >= 40:
        return "D"
    else:
        return "F"


def _verdict(score: float) -> str:
    if score >= 90:
        return "Excellent – Production Ready"
    elif score >= 80:
        return "Very Good – Reliable for Most Workloads"
    elif score >= 70:
        return "Good – Suitable with Minor Caution"
    elif score >= 60:
        return "Fair – Usable but Monitor Closely"
    elif score >= 40:
        return "Poor – Limited Performance"
    else:
        return "Critical – Not Recommended"


def calculate_latency_score(latency_ms: float) -> float:
    """Convert latency in ms to a 0-100 score (lower is better)."""
    if latency_ms <= 0:
        return 0.0
    if latency_ms <= 200:
        return 100.0
    elif latency_ms <= 500:
        return 90.0
    elif latency_ms <= 1000:
        return 75.0
    elif latency_ms <= 2000:
        return 55.0
    elif latency_ms <= 4000:
        return 35.0
    else:
        return 15.0


def calculate_quota_score(rate_limits: RateLimitInfo) -> float:
    """Estimate quota health score from rate limit data."""
    score = 50.0  # baseline when no data available

    if rate_limits.requests_per_minute is not None:
        rpm = rate_limits.requests_per_minute
        if rpm >= 1000:
            score = 100.0
        elif rpm >= 500:
            score = 85.0
        elif rpm >= 60:
            score = 70.0
        elif rpm >= 20:
            score = 50.0
        else:
            score = 30.0

    # Adjust if remaining quota is known
    if rate_limits.remaining_requests is not None and rate_limits.requests_per_day is not None:
        if rate_limits.requests_per_day > 0:
            pct_remaining = rate_limits.remaining_requests / rate_limits.requests_per_day
            score = score * (0.4 + 0.6 * pct_remaining)

    return min(100.0, max(0.0, score))


def calculate_strength_score(
    health: HealthStatus,
    latency_ms: float,
    model_count: int,
    rate_limits: RateLimitInfo,
) -> StrengthScore:
    """Compute the full StrengthScore object."""

    # Reliability: simply based on key validity
    reliability = 100.0 if health.is_valid else 0.0

    # Latency score
    latency_score = calculate_latency_score(latency_ms) if health.is_valid else 0.0

    # Capability: based on number of available models
    if model_count >= 15:
        capability = 100.0
    elif model_count >= 8:
        capability = 85.0
    elif model_count >= 4:
        capability = 70.0
    elif model_count >= 1:
        capability = 55.0
    else:
        capability = 30.0 if health.is_valid else 0.0

    # Quota
    quota = calculate_quota_score(rate_limits) if health.is_valid else 0.0

    # Weighted overall score
    overall = (
        reliability * 0.30
        + latency_score * 0.25
        + capability * 0.25
        + quota * 0.20
    )
    overall = round(min(100.0, max(0.0, overall)), 1)

    return StrengthScore(
        overall=overall,
        latency=round(latency_score, 1),
        reliability=round(reliability, 1),
        capability=round(capability, 1),
        quota=round(quota, 1),
        grade=_grade(overall),
        verdict=_verdict(overall),
    )
