"""
VPN Status Endpoint
GET /api/v1/vpn/status/{instance_id}
"""

from fastapi import APIRouter, Request, HTTPException, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from pydantic import BaseModel
import structlog
from datetime import datetime, timezone

from app.config import get_settings
from app.services.firestore import get_firestore_service

settings = get_settings()
logger = structlog.get_logger()
limiter = Limiter(key_func=get_remote_address)

router = APIRouter()


class StatusResponse(BaseModel):
    """VPN status response model"""

    status: str  # running, provisioning, failed, deleted
    instance_id: str
    external_ip: str
    created_at: str
    expires_at: str
    time_remaining_seconds: int
    region: str


@router.get("/vpn/status/{instance_id}", response_model=StatusResponse)
@limiter.limit(settings.rate_limit_status)
async def get_vpn_status(request: Request, instance_id: str):
    """
    Get VPN instance status.

    Rate limit: 60 requests per hour per IP address.

    Returns:
        - 200: Status retrieved successfully
        - 404: Instance not found
        - 429: Rate limit exceeded
    """
    logger.info("status_request_received", instance_id=instance_id)

    # Initialize Firestore service
    firestore = get_firestore_service()

    try:
        # Query Firestore for instance
        instance = await firestore.get_instance(instance_id)

        if not instance:
            logger.warning("instance_not_found", instance_id=instance_id)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"VPN instance '{instance_id}' not found",
            )

        # Calculate time remaining
        now = datetime.now(timezone.utc)
        expires_at = instance["expires_at"]

        # Handle both datetime objects and strings
        if isinstance(expires_at, str):
            from datetime import datetime
            expires_at = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))

        time_remaining_seconds = int((expires_at - now).total_seconds())

        # Ensure non-negative
        if time_remaining_seconds < 0:
            time_remaining_seconds = 0

        # Build response
        response = StatusResponse(
            status=instance["status"],
            instance_id=instance["instance_id"],
            external_ip=instance.get("external_ip", ""),
            created_at=instance["created_at"].isoformat() if hasattr(instance["created_at"], "isoformat") else str(instance["created_at"]),
            expires_at=instance["expires_at"].isoformat() if hasattr(instance["expires_at"], "isoformat") else str(instance["expires_at"]),
            time_remaining_seconds=time_remaining_seconds,
            region=instance["region"],
        )

        logger.info(
            "status_retrieved_successfully",
            instance_id=instance_id,
            status=instance["status"],
            time_remaining=time_remaining_seconds,
        )

        return response

    except HTTPException:
        # Re-raise HTTP exceptions
        raise

    except Exception as e:
        logger.error(
            "status_retrieval_failed",
            instance_id=instance_id,
            error=str(e),
            error_type=type(e).__name__,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve status: {str(e)}",
        )
