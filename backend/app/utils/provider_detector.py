"""
provider_detector.py
--------------------
Detects the AI provider from an API key prefix / pattern and returns
provider metadata used throughout the application.
"""

from __future__ import annotations
import re
from app.models.schemas import ProviderInfo

# Provider registry: order matters – more specific patterns first
_PROVIDERS: list[dict] = [
    {
        "slug": "openrouter",
        "name": "OpenRouter",
        "logo": "OR",
        "color": "#7c3aed",
        "patterns": [r"^sk-or-v1-[A-Za-z0-9_-]{20,}"],
        "base_url": "https://openrouter.ai/api/v1",
    },
    {
        "slug": "openai",
        "name": "OpenAI",
        "logo": "/chatgpt.png",
        "color": "#10a37f",
        "patterns": [r"^sk-proj-", r"^sk-[A-Za-z0-9]{32,}"],
        "base_url": "https://api.openai.com/v1",
    },
    {
        "slug": "anthropic",
        "name": "Anthropic (Claude)",
        "logo": "/generative-image.png",
        "color": "#c17217",
        "patterns": [r"^sk-ant-"],
        "base_url": "https://api.anthropic.com/v1",
    },
    {
        "slug": "google",
        "name": "Google Gemini",
        "logo": "/ai.png",
        "color": "#4285f4",
        "patterns": [r"^AIza[A-Za-z0-9_-]{35}"],
        "base_url": "https://generativelanguage.googleapis.com/v1beta",
    },
    {
        "slug": "huggingface",
        "name": "Hugging Face",
        "logo": "🤗",
        "color": "#ff9d00",
        "patterns": [r"^hf_[A-Za-z0-9]{30,}"],
        "base_url": "https://router.huggingface.co",
    },
    {
        "slug": "groq",
        "name": "Groq",
        "logo": "GQ",
        "color": "#f97316",
        "patterns": [r"^gsk_[A-Za-z0-9]{20,}"],
        "base_url": "https://api.groq.com/openai/v1",
    },
]


def detect_provider(api_key: str) -> dict | None:
    """Return the matching provider dict or None if unrecognized."""
    for provider in _PROVIDERS:
        for pattern in provider["patterns"]:
            if re.match(pattern, api_key):
                return provider
    return None


def get_provider_info(slug: str) -> ProviderInfo | None:
    """Return ProviderInfo for a given slug."""
    for p in _PROVIDERS:
        if p["slug"] == slug:
            return ProviderInfo(
                name=p["name"],
                slug=p["slug"],
                logo=p["logo"],
                color=p["color"],
            )
    return None


def list_providers() -> list[dict]:
    """Return all registered providers (without patterns)."""
    return [
        {k: v for k, v in p.items() if k != "patterns" and k != "base_url"}
        for p in _PROVIDERS
    ]
