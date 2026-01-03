"""
VPN Provisioning Endpoint
POST /api/v1/vpn/provision
"""

from fastapi import APIRouter, Request, HTTPException, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from pydantic import BaseModel, Field, validator
import structlog
import asyncio
from datetime import datetime, timezone

from app.config import get_settings, validate_country, REGION_MAPPING
from app.utils.wireguard import (
    generate_keypair,
    validate_public_key,
    generate_client_config,
    generate_qr_code_base64,
)
from app.services.firestore import get_firestore_service
from app.services.compute import get_compute_service
from app.services.secrets import get_secrets_service

settings = get_settings()
logger = structlog.get_logger()
limiter = Limiter(key_func=get_remote_address)

router = APIRouter()


class ProvisionRequest(BaseModel):
    """VPN provisioning request model"""

    country: str = Field(..., description="Country for VPN server location")
    client_public_key: str = Field(
        ...,
        description="WireGuard client public key (Curve25519, base64, 44 characters)",
        min_length=44,
        max_length=44,
    )

    @validator("client_public_key")
    def validate_public_key_format(cls, v):
        """Validate WireGuard public key format"""
        if not validate_public_key(v):
            raise ValueError("Invalid WireGuard public key format")
        return v

    @validator("country")
    def validate_country_supported(cls, v):
        """Validate country is supported"""
        if not validate_country(v):
            raise ValueError(f"Country '{v}' is not supported")
        return v


class ProvisionResponse(BaseModel):
    """VPN provisioning response model"""

    status: str
    instance_id: str
    config: dict
    config_file: str
    qr_code: str
    expires_at: str
    region_info: dict


@router.post("/vpn/provision", response_model=ProvisionResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit(settings.rate_limit_provisioning)
async def provision_vpn(request: Request, provision_request: ProvisionRequest):
    """
    Provision a new VPN instance.

    Rate limit: 5 requests per hour per IP address.

    Returns:
        - 201: VPN instance provisioned successfully
        - 400: Invalid country or public key
        - 429: Rate limit exceeded
        - 503: Provisioning failed (GCP issues)
    """
    logger.info(
        "provision_request_received",
        country=provision_request.country,
        client_ip=get_remote_address(request),
    )

    # Initialize services
    firestore = get_firestore_service()
    compute = get_compute_service()
    secrets = get_secrets_service()

    # Track resources for rollback
    instance_id = None
    firestore_created = False
    secret_created = False

    try:
        # 1. Check quota limits
        region_info = REGION_MAPPING[provision_request.country]
        region = region_info["region"]

        # Check regional quota
        regional_count = await firestore.get_active_instance_count(region=region)
        if regional_count >= settings.max_instances_per_region:
            logger.warning(
                "regional_quota_exceeded",
                region=region,
                count=regional_count,
                limit=settings.max_instances_per_region,
            )
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Region {provision_request.country} is at capacity. Please try another region.",
            )

        # Check global quota
        global_count = await firestore.get_active_instance_count()
        if global_count >= settings.max_instances_global:
            logger.warning(
                "global_quota_exceeded",
                count=global_count,
                limit=settings.max_instances_global,
            )
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Service is at maximum capacity. Please try again later.",
            )

        logger.info(
            "quota_check_passed",
            regional_count=regional_count,
            global_count=global_count,
        )

        # 2. Generate server WireGuard keypair
        server_keypair = generate_keypair()
        logger.info("server_keypair_generated")

        # 3. Generate unique instance name
        instance_name = compute.generate_instance_name(provision_request.country)
        instance_id = instance_name

        # 4. Create Firestore record (provisioning status)
        zone = region_info["zone"]
        instance_data = await firestore.create_instance(
            instance_id=instance_id,
            region=region,
            zone=zone,
            server_public_key=server_keypair.public_key,
            client_public_key=provision_request.client_public_key,
            client_ip=settings.wireguard_client_ip,
        )
        firestore_created = True
        logger.info("firestore_record_created", instance_id=instance_id)

        # 5. Store server private key in Secret Manager
        await secrets.store_server_private_key(
            instance_id=instance_id,
            private_key=server_keypair.private_key,
        )
        secret_created = True
        logger.info("server_key_stored_in_secrets", instance_id=instance_id)

        # 6. Generate startup script
        startup_script = compute.generate_startup_script(
            server_private_key=server_keypair.private_key,
            client_public_key=provision_request.client_public_key,
            wireguard_port=settings.wireguard_port,
            server_ip=settings.wireguard_server_ip,
            client_ip=settings.wireguard_client_ip,
        )
        logger.info("startup_script_generated")

        # 7. Provision Compute Engine instance
        logger.info("provisioning_compute_instance", instance_name=instance_name)
        instance = await compute.create_instance(
            instance_name=instance_name,
            country=provision_request.country,
            startup_script=startup_script,
        )
        logger.info("compute_instance_created", instance_name=instance_name)

        # 8. Wait for external IP (with retries)
        external_ip = None
        max_retries = 10
        retry_delay = 3  # seconds

        for attempt in range(max_retries):
            external_ip = await compute.get_instance_external_ip(
                instance_name=instance_name,
                zone=zone,
            )

            if external_ip:
                break

            if attempt < max_retries - 1:
                logger.info(
                    "waiting_for_external_ip",
                    instance_name=instance_name,
                    attempt=attempt + 1,
                )
                await asyncio.sleep(retry_delay)

        if not external_ip:
            raise Exception(f"Failed to retrieve external IP after {max_retries} attempts")

        logger.info("external_ip_retrieved", external_ip=external_ip)

        # 9. Update Firestore with external IP and running status
        await firestore.update_status(
            instance_id=instance_id,
            status="running",
            external_ip=external_ip,
        )
        logger.info("firestore_updated_with_ip", instance_id=instance_id)

        # 10. Generate client configuration
        client_config = generate_client_config(
            server_public_key=server_keypair.public_key,
            client_private_key="<CLIENT_PRIVATE_KEY>",  # Placeholder - client generates their own
            client_address=settings.wireguard_client_ip,
            server_endpoint=external_ip,
            server_port=settings.wireguard_port,
            dns_servers=settings.wireguard_dns,
        )
        logger.info("client_config_generated")

        # 11. Generate QR code
        qr_code_base64 = generate_qr_code_base64(client_config)
        logger.info("qr_code_generated")

        # 12. Build response
        response = ProvisionResponse(
            status="running",
            instance_id=instance_id,
            config={
                "server_public_key": server_keypair.public_key,
                "server_endpoint": external_ip,
                "server_port": settings.wireguard_port,
                "client_address": settings.wireguard_client_ip,
                "dns_servers": settings.wireguard_dns,
                "allowed_ips": "0.0.0.0/0, ::/0",
            },
            config_file=client_config,
            qr_code=qr_code_base64,
            expires_at=instance_data["expires_at"].isoformat(),
            region_info={
                "country": provision_request.country,
                "region": region,
                "city": region_info["city"],
            },
        )

        logger.info(
            "vpn_provisioned_successfully",
            instance_id=instance_id,
            external_ip=external_ip,
            country=provision_request.country,
        )

        return response

    except HTTPException:
        # Re-raise HTTP exceptions (quota errors, etc.)
        raise

    except Exception as e:
        logger.error(
            "provisioning_failed",
            instance_id=instance_id,
            error=str(e),
            error_type=type(e).__name__,
        )

        # Rollback: Clean up created resources
        if instance_id:
            logger.info("rolling_back_resources", instance_id=instance_id)

            try:
                # Delete compute instance
                if firestore_created:
                    # Check if instance exists in Firestore (means we got to that step)
                    zone = REGION_MAPPING[provision_request.country]["zone"]
                    await compute.delete_instance(instance_id, zone)
                    logger.info("rollback_compute_instance_deleted", instance_id=instance_id)
            except Exception as rollback_error:
                logger.error(
                    "rollback_compute_deletion_failed",
                    instance_id=instance_id,
                    error=str(rollback_error),
                )

            try:
                # Delete secret
                if secret_created:
                    await secrets.delete_server_private_key(instance_id)
                    logger.info("rollback_secret_deleted", instance_id=instance_id)
            except Exception as rollback_error:
                logger.error(
                    "rollback_secret_deletion_failed",
                    instance_id=instance_id,
                    error=str(rollback_error),
                )

            try:
                # Update Firestore status to failed
                if firestore_created:
                    await firestore.update_status(instance_id, "failed")
                    logger.info("rollback_firestore_marked_failed", instance_id=instance_id)
            except Exception as rollback_error:
                logger.error(
                    "rollback_firestore_update_failed",
                    instance_id=instance_id,
                    error=str(rollback_error),
                )

        # Return 503 error
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to provision VPN instance: {str(e)}",
        )
