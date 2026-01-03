"""
Firestore Service
Database operations for VPN instances
"""

from datetime import datetime, timedelta, timezone
from typing import Optional
import structlog
from google.cloud import firestore
from google.cloud.firestore_v1.base_query import FieldFilter
from google.api_core.exceptions import GoogleAPIError, NotFound

from app.config import get_settings

logger = structlog.get_logger()
settings = get_settings()


class FirestoreService:
    """Service for Firestore database operations"""

    def __init__(self):
        """Initialize Firestore client"""
        try:
            self.db = firestore.Client(
                project=settings.gcp_project_id,
                database=settings.firestore_database
            )
            self.collection = self.db.collection(settings.firestore_collection)
            logger.info("firestore_client_initialized", collection=settings.firestore_collection)
        except Exception as e:
            logger.error("firestore_client_initialization_failed", error=str(e))
            raise

    async def create_instance(
        self,
        instance_id: str,
        region: str,
        zone: str,
        server_public_key: str,
        client_public_key: str,
        client_ip: str,
        external_ip: Optional[str] = None,
    ) -> dict:
        """
        Create a new VPN instance record in Firestore.

        Args:
            instance_id: GCP Compute Engine instance ID
            region: GCP region (e.g., "us-east1")
            zone: GCP zone (e.g., "us-east1-b")
            server_public_key: WireGuard server public key
            client_public_key: WireGuard client public key
            client_ip: Client's VPN IP address
            external_ip: Optional external IP (can be added later)

        Returns:
            Created instance document data

        Raises:
            GoogleAPIError: If Firestore operation fails
        """
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(hours=settings.instance_ttl_hours)

        instance_data = {
            "instance_id": instance_id,
            "region": region,
            "zone": zone,
            "server_public_key": server_public_key,
            "client_public_key": client_public_key,
            "client_ip": client_ip,
            "external_ip": external_ip,
            "status": "provisioning",
            "created_at": now,
            "expires_at": expires_at,
            "updated_at": now,
        }

        try:
            doc_ref = self.collection.document(instance_id)
            doc_ref.set(instance_data)

            logger.info(
                "firestore_instance_created",
                instance_id=instance_id,
                region=region,
                expires_at=expires_at.isoformat(),
            )

            return instance_data

        except GoogleAPIError as e:
            logger.error(
                "firestore_instance_creation_failed",
                instance_id=instance_id,
                error=str(e),
            )
            raise

    async def get_instance(self, instance_id: str) -> Optional[dict]:
        """
        Get VPN instance by ID.

        Args:
            instance_id: Instance ID to retrieve

        Returns:
            Instance data dictionary or None if not found
        """
        try:
            doc_ref = self.collection.document(instance_id)
            doc = doc_ref.get()

            if doc.exists:
                logger.info("firestore_instance_retrieved", instance_id=instance_id)
                return doc.to_dict()
            else:
                logger.warning("firestore_instance_not_found", instance_id=instance_id)
                return None

        except GoogleAPIError as e:
            logger.error(
                "firestore_instance_retrieval_failed",
                instance_id=instance_id,
                error=str(e),
            )
            raise

    async def update_instance(
        self,
        instance_id: str,
        updates: dict,
    ) -> dict:
        """
        Update VPN instance fields.

        Args:
            instance_id: Instance ID to update
            updates: Dictionary of fields to update

        Returns:
            Updated instance data

        Raises:
            NotFound: If instance doesn't exist
            GoogleAPIError: If Firestore operation fails
        """
        try:
            doc_ref = self.collection.document(instance_id)

            # Add updated_at timestamp
            updates["updated_at"] = datetime.now(timezone.utc)

            doc_ref.update(updates)

            # Retrieve updated document
            updated_doc = doc_ref.get()

            logger.info(
                "firestore_instance_updated",
                instance_id=instance_id,
                fields=list(updates.keys()),
            )

            return updated_doc.to_dict()

        except NotFound:
            logger.error("firestore_instance_not_found_for_update", instance_id=instance_id)
            raise
        except GoogleAPIError as e:
            logger.error(
                "firestore_instance_update_failed",
                instance_id=instance_id,
                error=str(e),
            )
            raise

    async def update_status(
        self,
        instance_id: str,
        status: str,
        external_ip: Optional[str] = None,
    ) -> dict:
        """
        Update instance status and optionally external IP.

        Args:
            instance_id: Instance ID
            status: New status (provisioning, running, failed, deleted)
            external_ip: Optional external IP to update

        Returns:
            Updated instance data
        """
        updates = {"status": status}

        if external_ip:
            updates["external_ip"] = external_ip

        return await self.update_instance(instance_id, updates)

    async def delete_instance(self, instance_id: str) -> bool:
        """
        Delete VPN instance from Firestore.

        Args:
            instance_id: Instance ID to delete

        Returns:
            True if deleted, False if not found
        """
        try:
            doc_ref = self.collection.document(instance_id)
            doc_ref.delete()

            logger.info("firestore_instance_deleted", instance_id=instance_id)
            return True

        except NotFound:
            logger.warning("firestore_instance_not_found_for_deletion", instance_id=instance_id)
            return False
        except GoogleAPIError as e:
            logger.error(
                "firestore_instance_deletion_failed",
                instance_id=instance_id,
                error=str(e),
            )
            raise

    async def get_expired_instances(self) -> list[dict]:
        """
        Get all expired VPN instances.

        Returns:
            List of expired instance data
        """
        try:
            now = datetime.now(timezone.utc)

            query = self.collection.where(
                filter=FieldFilter("expires_at", "<=", now)
            ).where(
                filter=FieldFilter("status", "!=", "deleted")
            )

            instances = []
            for doc in query.stream():
                instances.append(doc.to_dict())

            logger.info("firestore_expired_instances_retrieved", count=len(instances))
            return instances

        except GoogleAPIError as e:
            logger.error("firestore_expired_instances_query_failed", error=str(e))
            raise

    async def get_active_instance_count(self, region: Optional[str] = None) -> int:
        """
        Get count of active (running) instances.

        Args:
            region: Optional region filter

        Returns:
            Count of active instances
        """
        try:
            query = self.collection.where(
                filter=FieldFilter("status", "==", "running")
            )

            if region:
                query = query.where(filter=FieldFilter("region", "==", region))

            count = len(list(query.stream()))

            logger.info(
                "firestore_active_instance_count_retrieved",
                count=count,
                region=region,
            )

            return count

        except GoogleAPIError as e:
            logger.error("firestore_active_instance_count_failed", error=str(e))
            raise

    async def get_instances_by_region(self, region: str) -> list[dict]:
        """
        Get all instances in a specific region.

        Args:
            region: GCP region

        Returns:
            List of instance data in the region
        """
        try:
            query = self.collection.where(
                filter=FieldFilter("region", "==", region)
            ).where(
                filter=FieldFilter("status", "!=", "deleted")
            )

            instances = []
            for doc in query.stream():
                instances.append(doc.to_dict())

            logger.info(
                "firestore_instances_by_region_retrieved",
                region=region,
                count=len(instances),
            )

            return instances

        except GoogleAPIError as e:
            logger.error(
                "firestore_instances_by_region_failed",
                region=region,
                error=str(e),
            )
            raise

    async def check_health(self) -> bool:
        """
        Check Firestore connection health.

        Returns:
            True if healthy, False otherwise
        """
        try:
            # Try to get the collection reference (light operation)
            _ = self.collection.limit(1).get()
            logger.info("firestore_health_check_passed")
            return True

        except Exception as e:
            logger.error("firestore_health_check_failed", error=str(e))
            return False


# Singleton instance
_firestore_service: Optional[FirestoreService] = None


def get_firestore_service() -> FirestoreService:
    """
    Get singleton Firestore service instance.

    Returns:
        FirestoreService instance
    """
    global _firestore_service

    if _firestore_service is None:
        _firestore_service = FirestoreService()

    return _firestore_service
