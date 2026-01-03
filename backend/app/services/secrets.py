"""
GCP Secret Manager Service
Secure storage for WireGuard server private keys
"""

from typing import Optional
import structlog
from google.cloud import secretmanager
from google.api_core.exceptions import GoogleAPIError, NotFound

from app.config import get_settings

logger = structlog.get_logger()
settings = get_settings()


class SecretManagerService:
    """Service for GCP Secret Manager operations"""

    def __init__(self):
        """Initialize Secret Manager client"""
        try:
            self.client = secretmanager.SecretManagerServiceClient()
            self.project_path = f"projects/{settings.gcp_project_id}"
            logger.info("secret_manager_client_initialized")
        except Exception as e:
            logger.error("secret_manager_client_initialization_failed", error=str(e))
            raise

    def _get_secret_name(self, instance_id: str) -> str:
        """
        Generate secret name for instance.

        Args:
            instance_id: VPN instance ID

        Returns:
            Secret name
        """
        return f"vpn-server-key-{instance_id}"

    async def store_server_private_key(
        self,
        instance_id: str,
        private_key: str,
    ) -> str:
        """
        Store server private key in Secret Manager.

        Args:
            instance_id: VPN instance ID
            private_key: WireGuard server private key

        Returns:
            Secret version name

        Raises:
            GoogleAPIError: If secret creation fails
        """
        try:
            secret_id = self._get_secret_name(instance_id)

            # Create secret
            parent = self.project_path
            secret = {
                "replication": {"automatic": {}},
                "labels": {
                    "instance_id": instance_id,
                    "type": "wireguard-server-key",
                },
            }

            try:
                created_secret = self.client.create_secret(
                    request={
                        "parent": parent,
                        "secret_id": secret_id,
                        "secret": secret,
                    }
                )
                logger.info("secret_created", secret_id=secret_id)
            except GoogleAPIError as e:
                if "already exists" in str(e).lower():
                    logger.warning("secret_already_exists", secret_id=secret_id)
                else:
                    raise

            # Add secret version with private key
            secret_path = self.client.secret_path(settings.gcp_project_id, secret_id)

            version = self.client.add_secret_version(
                request={
                    "parent": secret_path,
                    "payload": {"data": private_key.encode("utf-8")},
                }
            )

            logger.info(
                "secret_version_added",
                secret_id=secret_id,
                version=version.name,
            )

            return version.name

        except GoogleAPIError as e:
            logger.error(
                "secret_storage_failed",
                instance_id=instance_id,
                error=str(e),
            )
            raise

    async def get_server_private_key(
        self,
        instance_id: str,
        version: str = "latest",
    ) -> Optional[str]:
        """
        Retrieve server private key from Secret Manager.

        Args:
            instance_id: VPN instance ID
            version: Secret version (default: latest)

        Returns:
            Private key string or None if not found
        """
        try:
            secret_id = self._get_secret_name(instance_id)
            name = f"{self.project_path}/secrets/{secret_id}/versions/{version}"

            response = self.client.access_secret_version(request={"name": name})

            private_key = response.payload.data.decode("utf-8")

            logger.info(
                "secret_retrieved",
                secret_id=secret_id,
                version=version,
            )

            return private_key

        except NotFound:
            logger.warning("secret_not_found", instance_id=instance_id)
            return None
        except GoogleAPIError as e:
            logger.error(
                "secret_retrieval_failed",
                instance_id=instance_id,
                error=str(e),
            )
            raise

    async def delete_server_private_key(
        self,
        instance_id: str,
    ) -> bool:
        """
        Delete server private key from Secret Manager.

        Args:
            instance_id: VPN instance ID

        Returns:
            True if deleted successfully
        """
        try:
            secret_id = self._get_secret_name(instance_id)
            name = self.client.secret_path(settings.gcp_project_id, secret_id)

            self.client.delete_secret(request={"name": name})

            logger.info("secret_deleted", secret_id=secret_id)
            return True

        except NotFound:
            logger.warning("secret_not_found_for_deletion", instance_id=instance_id)
            return False
        except GoogleAPIError as e:
            logger.error(
                "secret_deletion_failed",
                instance_id=instance_id,
                error=str(e),
            )
            raise

    async def check_health(self) -> bool:
        """
        Check Secret Manager API health.

        Returns:
            True if healthy, False otherwise
        """
        try:
            # Try to list secrets (light operation)
            self.client.list_secrets(
                request={"parent": self.project_path, "page_size": 1}
            )

            logger.info("secret_manager_health_check_passed")
            return True

        except Exception as e:
            logger.error("secret_manager_health_check_failed", error=str(e))
            return False


# Singleton instance
_secrets_service: Optional[SecretManagerService] = None


def get_secrets_service() -> SecretManagerService:
    """
    Get singleton Secret Manager service instance.

    Returns:
        SecretManagerService instance
    """
    global _secrets_service

    if _secrets_service is None:
        _secrets_service = SecretManagerService()

    return _secrets_service
