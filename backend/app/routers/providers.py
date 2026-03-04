"""
providers.py
------------
Router: GET /api/providers
Returns static metadata about all supported AI providers.
"""

from fastapi import APIRouter
from app.utils.provider_detector import list_providers

router = APIRouter(prefix="/api", tags=["Providers"])


@router.get(
    "/providers",
    summary="List all supported providers",
    description="Returns metadata (name, slug, logo, color) for all supported AI providers.",
)
async def get_providers():
    return {"providers": list_providers()}
