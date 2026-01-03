"""
Regions Endpoint
GET /api/v1/vpn/regions
"""

from fastapi import APIRouter, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from pydantic import BaseModel
import structlog

from app.config import get_settings, REGION_MAPPING

settings = get_settings()
logger = structlog.get_logger()
limiter = Limiter(key_func=get_remote_address)

router = APIRouter()


class RegionInfo(BaseModel):
    """Region information model"""

    country: str
    country_code: str
    region: str
    city: str
    estimated_latency_ms: int | None = None
    available: bool = True


class RegionsResponse(BaseModel):
    """Regions list response model"""

    regions: list[RegionInfo]


@router.get("/vpn/regions", response_model=RegionsResponse)
@limiter.limit(settings.rate_limit_regions)
async def get_regions(request: Request):
    """
    Get list of available VPN regions.

    Rate limit: 100 requests per hour per IP address.

    Returns:
        - 200: Regions list retrieved successfully
        - 429: Rate limit exceeded
    """
    logger.info("regions_request_received")

    # Build regions list from configuration
    regions = []
    for country, info in REGION_MAPPING.items():
        regions.append(
            RegionInfo(
                country=country,
                country_code=info["country_code"],
                region=info["region"],
                city=info["city"],
                estimated_latency_ms=None,  # Could implement latency estimation later
                available=True,  # Could check actual availability
            )
        )

    return RegionsResponse(regions=regions)
