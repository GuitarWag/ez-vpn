"""
Health Check Endpoint
For Cloud Run readiness/liveness probes
"""

from fastapi import APIRouter, status
from pydantic import BaseModel
from datetime import datetime
import structlog
import time

from app.services.firestore import get_firestore_service
from app.services.compute import get_compute_service
from app.services.secrets import get_secrets_service

# Track application start time
APP_START_TIME = time.time()

logger = structlog.get_logger()

router = APIRouter()


class HealthCheckResponse(BaseModel):
    """Health check response model"""

    status: str  # "healthy" or "unhealthy"
    checks: dict[str, str]
    version: str
    uptime_seconds: int


class UnhealthyResponse(BaseModel):
    """Unhealthy response model"""

    status: str
    checks: dict[str, str]
    degraded_since: str


@router.get("/health", response_model=HealthCheckResponse, status_code=status.HTTP_200_OK)
async def health_check():
    """
    Health check endpoint for Cloud Run readiness/liveness probes.

    Returns:
        - 200: Service is healthy, all dependencies operational
        - 503: Service is unhealthy, one or more dependencies degraded
    """
    checks = {}
    all_healthy = True

    # Check Firestore connection
    try:
        firestore = get_firestore_service()
        is_healthy = await firestore.check_health()
        checks["firestore"] = "connected" if is_healthy else "timeout"
        if not is_healthy:
            all_healthy = False
    except Exception as e:
        logger.error("firestore_health_check_failed", error=str(e))
        checks["firestore"] = "timeout"
        all_healthy = False

    # Check Compute Engine API
    try:
        compute = get_compute_service()
        is_healthy = await compute.check_health()
        checks["compute_api"] = "available" if is_healthy else "unavailable"
        if not is_healthy:
            all_healthy = False
    except Exception as e:
        logger.error("compute_api_health_check_failed", error=str(e))
        checks["compute_api"] = "unavailable"
        all_healthy = False

    # Check Secret Manager
    try:
        secrets = get_secrets_service()
        is_healthy = await secrets.check_health()
        checks["secret_manager"] = "available" if is_healthy else "unavailable"
        if not is_healthy:
            all_healthy = False
    except Exception as e:
        logger.error("secret_manager_health_check_failed", error=str(e))
        checks["secret_manager"] = "unavailable"
        all_healthy = False

    uptime = int(time.time() - APP_START_TIME)

    if all_healthy:
        logger.info("health_check_passed", uptime=uptime)
        return HealthCheckResponse(
            status="healthy",
            checks=checks,
            version="1.0.0",
            uptime_seconds=uptime,
        )
    else:
        # Return 503 if unhealthy
        logger.warning("health_check_failed", checks=checks)
        from fastapi.responses import JSONResponse

        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "checks": checks,
                "degraded_since": datetime.utcnow().isoformat() + "Z",
            },
        )
