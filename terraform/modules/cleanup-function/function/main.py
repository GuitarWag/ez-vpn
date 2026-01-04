"""
VPN Instance Cleanup Cloud Function

Scheduled function to delete expired VPN instances.
Runs hourly via Cloud Scheduler.

Cleanup operations:
1. Query Firestore for expired instances
2. Delete Compute Engine instances
3. Delete Secret Manager secrets
4. Update Firestore records to "deleted" status
"""

import os
import logging
from datetime import datetime, timezone
from typing import List, Dict
from google.cloud import firestore
from google.cloud import compute_v1
from google.cloud import secretmanager
from google.api_core.exceptions import NotFound, GoogleAPIError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Environment variables
PROJECT_ID = os.environ.get('GCP_PROJECT_ID')
FIRESTORE_DATABASE = os.environ.get('FIRESTORE_DATABASE', '(default)')
FIRESTORE_COLLECTION = os.environ.get('FIRESTORE_COLLECTION', 'vpn_instances')

# Initialize clients (reused across function invocations)
firestore_client = None
compute_client = None
secrets_client = None


def get_firestore_client():
    """Get or create Firestore client"""
    global firestore_client
    if firestore_client is None:
        firestore_client = firestore.Client(project=PROJECT_ID, database=FIRESTORE_DATABASE)
    return firestore_client


def get_compute_client():
    """Get or create Compute Engine client"""
    global compute_client
    if compute_client is None:
        compute_client = compute_v1.InstancesClient()
    return compute_client


def get_secrets_client():
    """Get or create Secret Manager client"""
    global secrets_client
    if secrets_client is None:
        secrets_client = secretmanager.SecretManagerServiceClient()
    return secrets_client


def get_expired_instances() -> List[Dict]:
    """
    Query Firestore for expired instances.

    Returns:
        List of expired instance documents
    """
    try:
        db = get_firestore_client()
        collection = db.collection(FIRESTORE_COLLECTION)

        now = datetime.now(timezone.utc)

        # Query for expired instances that aren't already deleted
        query = collection.where(
            filter=firestore.FieldFilter("expires_at", "<=", now)
        ).where(
            filter=firestore.FieldFilter("status", "!=", "deleted")
        )

        instances = []
        for doc in query.stream():
            data = doc.to_dict()
            data['_doc_id'] = doc.id
            instances.append(data)

        logger.info(f"Found {len(instances)} expired instances")
        return instances

    except Exception as e:
        logger.error(f"Failed to query expired instances: {e}")
        raise


def delete_compute_instance(instance_id: str, zone: str) -> bool:
    """
    Delete Compute Engine instance.

    Args:
        instance_id: Instance name
        zone: GCP zone

    Returns:
        True if deleted successfully, False otherwise
    """
    try:
        client = get_compute_client()

        operation = client.delete(
            project=PROJECT_ID,
            zone=zone,
            instance=instance_id,
        )

        # Wait for deletion to complete (with timeout)
        operation.result(timeout=300)

        logger.info(f"Deleted Compute instance: {instance_id}")
        return True

    except NotFound:
        logger.warning(f"Compute instance not found (already deleted?): {instance_id}")
        return True  # Consider this a success

    except Exception as e:
        logger.error(f"Failed to delete Compute instance {instance_id}: {e}")
        return False


def delete_secret(instance_id: str) -> bool:
    """
    Delete Secret Manager secret.

    Args:
        instance_id: Instance name (used to construct secret name)

    Returns:
        True if deleted successfully, False otherwise
    """
    try:
        client = get_secrets_client()
        secret_id = f"vpn-server-key-{instance_id}"
        name = f"projects/{PROJECT_ID}/secrets/{secret_id}"

        client.delete_secret(request={"name": name})

        logger.info(f"Deleted secret: {secret_id}")
        return True

    except NotFound:
        logger.warning(f"Secret not found (already deleted?): vpn-server-key-{instance_id}")
        return True  # Consider this a success

    except Exception as e:
        logger.error(f"Failed to delete secret for {instance_id}: {e}")
        return False


def update_instance_status(instance_id: str, status: str) -> bool:
    """
    Update instance status in Firestore.

    Args:
        instance_id: Instance ID
        status: New status

    Returns:
        True if updated successfully, False otherwise
    """
    try:
        db = get_firestore_client()
        doc_ref = db.collection(FIRESTORE_COLLECTION).document(instance_id)

        doc_ref.update({
            "status": status,
            "updated_at": datetime.now(timezone.utc),
        })

        logger.info(f"Updated Firestore status to '{status}': {instance_id}")
        return True

    except Exception as e:
        logger.error(f"Failed to update Firestore status for {instance_id}: {e}")
        return False


def cleanup_instance(instance: Dict) -> Dict:
    """
    Clean up a single VPN instance.

    Args:
        instance: Instance data from Firestore

    Returns:
        Dictionary with cleanup results
    """
    instance_id = instance.get('instance_id')
    zone = instance.get('zone')

    logger.info(f"Cleaning up instance: {instance_id}")

    results = {
        'instance_id': instance_id,
        'compute_deleted': False,
        'secret_deleted': False,
        'firestore_updated': False,
        'success': False,
    }

    # Delete Compute Engine instance
    results['compute_deleted'] = delete_compute_instance(instance_id, zone)

    # Delete Secret Manager secret
    results['secret_deleted'] = delete_secret(instance_id)

    # Update Firestore status
    results['firestore_updated'] = update_instance_status(instance_id, 'deleted')

    # Mark as success if all operations succeeded
    results['success'] = (
        results['compute_deleted'] and
        results['secret_deleted'] and
        results['firestore_updated']
    )

    if results['success']:
        logger.info(f"Successfully cleaned up instance: {instance_id}")
    else:
        logger.warning(f"Partial cleanup for instance {instance_id}: {results}")

    return results


def cleanup_expired_instances(request=None):
    """
    Cloud Function entry point.

    This function is triggered by Cloud Scheduler on an hourly schedule.
    It finds and deletes all expired VPN instances.

    Args:
        request: HTTP request object (not used for scheduled functions)

    Returns:
        Tuple of (message, status_code)
    """
    logger.info("Starting cleanup job")

    try:
        # Validate environment variables
        if not PROJECT_ID:
            raise ValueError("GCP_PROJECT_ID environment variable not set")

        # Get expired instances
        expired_instances = get_expired_instances()

        if not expired_instances:
            logger.info("No expired instances found")
            return ({"message": "No expired instances to clean up", "count": 0}, 200)

        # Clean up each instance
        results = []
        success_count = 0
        failure_count = 0

        for instance in expired_instances:
            result = cleanup_instance(instance)
            results.append(result)

            if result['success']:
                success_count += 1
            else:
                failure_count += 1

        # Log summary
        logger.info(
            f"Cleanup job completed: {success_count} successful, "
            f"{failure_count} failed out of {len(expired_instances)} total"
        )

        response = {
            "message": "Cleanup job completed",
            "total_instances": len(expired_instances),
            "successful": success_count,
            "failed": failure_count,
            "results": results,
        }

        # Return 200 even if some cleanups failed (partial success)
        # Return 500 only if ALL cleanups failed
        status_code = 200 if success_count > 0 else 500

        return (response, status_code)

    except Exception as e:
        logger.error(f"Cleanup job failed with error: {e}", exc_info=True)
        return ({"error": str(e), "message": "Cleanup job failed"}, 500)


# For local testing
if __name__ == "__main__":
    import sys

    # Set environment variables for local testing
    os.environ['GCP_PROJECT_ID'] = os.environ.get('GCP_PROJECT_ID', 'your-project-id')
    os.environ['FIRESTORE_COLLECTION'] = 'vpn_instances'

    print("Running cleanup function locally...")
    result, status = cleanup_expired_instances()
    print(f"Status: {status}")
    print(f"Result: {result}")
    sys.exit(0 if status == 200 else 1)
